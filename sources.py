"""Bounded, explicit public-data requests. No synthetic fallback or applicant fields."""
import json, math, re, time
from datetime import datetime,timezone,timedelta
from urllib.parse import urlparse
import pandas as pd
import requests
from shapely.geometry import shape
from shapely.ops import nearest_points
from shapely.geometry import Point
from engine import distance_m

PLANNING='https://services.arcgis.com/NzlPQPKn5QF9v2US/arcgis/rest/services/IrishPlanningApplications/FeatureServer/0'
DERELICT='https://data.smartdublin.ie/api/3/action/package_show'
DERELICT_CATALOG='https://data.smartdublin.ie/dataset/derelict-site-register'
OSM='https://overpass-api.de/api/interpreter'
CROSSREF='https://api.crossref.org/works'
UA={'User-Agent':'UrbanIntelligenceResearch/1.0 (https://github.com/StevenAmet/urban-intelligence-ai-platform)'}
FIELDS=['PlanningAuthority','ApplicationNumber','DevelopmentDescription','DevelopmentAddress','ApplicationStatus','ApplicationType','Decision','ReceivedDate','DecisionDate','GrantDate','AppealStatus','AppealDecision','AppealDecisionDate','NumResidentialUnits','ETL_DATE','LinkAppDetails']
PLAN_COLS=['Authority','Reference','Address','Description','Status','Type','Decision','Received','Decision date','Grant date','Appeal status','Appeal decision','Appeal decision date','Reported units','Source updated','Record link','lat','lon','Distance m','Theme','Storeys mentioned']
def utc():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def fetch(url,params=None,limit=15_000_000,timeout=30):
    with requests.get(url,params=params,headers=UA,timeout=(8,timeout),stream=True) as r:
        r.raise_for_status()
        content=bytearray()
        for block in r.iter_content(65536):
            content.extend(block)
            if len(content)>limit:raise ValueError('Provider response exceeds bounded download limit.')
    payload=json.loads(content)
    if isinstance(payload,dict) and 'error' in payload:raise ValueError(str(payload['error'])[:500])
    return payload
def text(v):return '' if v is None else str(v)
def date_value(v):
    if v is None:return ''
    try:
        dt=pd.to_datetime(v,unit='ms',utc=True) if isinstance(v,(int,float)) else pd.to_datetime(v,utc=True)
        return dt.strftime('%Y-%m-%d') if not pd.isna(dt) else ''
    except Exception:return ''
def safe_link(v):
    s=text(v)
    try:return s if urlparse(s).scheme=='https' and urlparse(s).netloc else ''
    except ValueError:return ''
def classify(description):
    t=text(description).lower()
    if re.search(r'\b(railway|tram|cycleway|metro|transport hub|public realm|pedestrianisation)\b',t):return 'Infrastructure / public realm'
    if re.search(r'\b(derelict|regeneration|adaptive reuse|change of use|vacant|refurbishment)\b',t):return 'Reuse / regeneration'
    if re.search(r'\b(apartments?|dwellings?|residential|housing|houses?)\b',t):return 'Residential / mixed use'
    if re.search(r'\b(offices?|hotel|retail|commercial)\b',t):return 'Commercial'
    return 'Other / unclassified'
def storeys(t):
    # Mentions only; text may describe existing/adjacent/demolished structures.
    values=[int(x) for x in re.findall(r'\b(\d{1,2})\s*[-– ]?\s*(?:storeys?|stories|story|storey)\b',text(t),re.I)]
    return max(values) if values else None
def planning(lat,lon,radius,days=365,max_rows=1000,date_mode='Received'):
    if not (51<=lat<=56 and -11<=lon<=-5 and 100<=radius<=10000 and 1<=days<=3650 and 1<=max_rows<=2000):raise ValueError('Use Ireland coordinates and supported radius/date limits.')
    meta=fetch(PLANNING,{'f':'json'})
    allowed={x['name'] for x in meta.get('fields',[])}
    date_field='DecisionDate' if date_mode=='Decision' else 'ReceivedDate'
    if not {'ApplicationNumber',date_field}.issubset(allowed):raise ValueError('Planning source schema changed; required fields missing.')
    fields=[f for f in FIELDS if f in allowed]
    dy=radius/111000;dx=radius/(111000*math.cos(math.radians(lat)))
    cutoff=(datetime.now(timezone.utc)-timedelta(days=days)).strftime('%Y-%m-%d')
    # Bounding box candidate query; exact radial filter applied below.
    query={'f':'json','where':f"{date_field} >= DATE '{cutoff}'",'geometry':f'{lon-dx},{lat-dy},{lon+dx},{lat+dy}','geometryType':'esriGeometryEnvelope','inSR':4326,'outSR':4326,'spatialRel':'esriSpatialRelIntersects','outFields':','.join(fields),'returnGeometry':'true','orderByFields':date_field+' DESC, OBJECTID DESC','resultRecordCount':min(max_rows,int(meta.get('maxRecordCount',2000)))}
    result=fetch(PLANNING+'/query',query)
    return parse_planning(result,lat,lon,radius),{'source':PLANNING,'retrieved':utc(),'candidate_rows':len(result.get('features',[])),'limit':query['resultRecordCount'],'possibly_truncated':bool(result.get('exceededTransferLimit')) or len(result.get('features',[]))>=query['resultRecordCount'],'source_last_edit':date_value(meta.get('editingInfo',{}).get('lastEditDate')),'date_field':date_field,'cutoff':cutoff}
def parse_planning(result,lat,lon,radius):
    rows=[]
    for f in result.get('features',[]):
        a=f.get('attributes',{});g=f.get('geometry') or {}
        try:
            y,x=float(g['y']),float(g['x'])
            if not (-90<=y<=90 and -180<=x<=180):continue
            dist=distance_m(lat,lon,y,x)
            if dist>radius:continue
        except (KeyError,TypeError,ValueError):continue
        desc=text(a.get('DevelopmentDescription'))
        rows.append([text(a.get(k)) for k in ['PlanningAuthority','ApplicationNumber','DevelopmentAddress','DevelopmentDescription','ApplicationStatus','ApplicationType','Decision']]+[date_value(a.get(k)) for k in ['ReceivedDate','DecisionDate','GrantDate']]+[text(a.get('AppealStatus')),text(a.get('AppealDecision')),date_value(a.get('AppealDecisionDate')),a.get('NumResidentialUnits'),date_value(a.get('ETL_DATE')),safe_link(a.get('LinkAppDetails')),y,x,round(dist),classify(desc),storeys(desc)])
    df=pd.DataFrame(rows,columns=PLAN_COLS)
    if not df.empty:
        identified=df.Reference.ne('')
        df=pd.concat([df[identified].drop_duplicates(subset=['Authority','Reference']),df[~identified]]).sort_index().reset_index(drop=True)
    return df
def derelict(lat,lon,radius):
    package=fetch(DERELICT,{'id':'derelict-site-register'})
    if not package.get('success'):raise ValueError('Derelict data catalogue unavailable.')
    resources=[r for r in package['result'].get('resources',[]) if 'geojson' in (text(r.get('format'))+' '+text(r.get('url'))).lower()]
    if not resources:raise ValueError('No GeoJSON resource in current Dublin register.')
    r=sorted(resources,key=lambda x:text(x.get('last_modified') or x.get('created')),reverse=True)[0]
    url=r['url'];parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.hostname not in ['data.smartdublin.ie','data.gov.ie']:raise ValueError('Register resource host changed; consult catalogue.')
    geo=fetch(url)
    return parse_derelict(geo,lat,lon,radius),{'source':url,'catalogue':DERELICT_CATALOG,'retrieved':utc(),'resource_modified':r.get('last_modified') or r.get('created'),'license':package['result'].get('license_title','See catalogue')}
def parse_derelict(geo,lat,lon,radius):
    rows=[];centre=Point(lon,lat)
    for f in geo.get('features',[]):
        try:
            geom=shape(f['geometry'])
            if geom.is_empty:continue
            p=nearest_points(geom,centre)[0]
            if not (-11<=p.x<=-5 and 51<=p.y<=56):continue
            dist=distance_m(lat,lon,p.y,p.x)
            if dist>radius:continue
        except Exception:continue
        props={str(k).lower().replace('_','').replace(' ',''):v for k,v in (f.get('properties') or {}).items()}
        def pick(*keys):
            return next((text(props[k]) for k in keys if k in props and props[k] is not None),'')
        # Whitelist public site metadata only; do not retain owner names.
        ref=pick('siteref','sitereference','dsref','ref','reference','registerref','siteid','objectid')
        address=pick('address','siteaddress','location','propertyaddress','sitename','address1')
        status=pick('status','registrationstatus','sitestatus','derelictstatus')
        protected=pick('protectedstructure','protected','rps','isprotectedstructure')
        added=pick('dateadded','registrationdate','dateentered','dateofregistration')
        rows.append({'Site reference':ref or text(f.get('id')),'Address':address,'Register status':status or 'Not supplied','Protected structure':protected or 'Not supplied','Date added':added,'lat':p.y,'lon':p.x,'Distance m':round(dist)})
    return pd.DataFrame(rows,columns=['Site reference','Address','Register status','Protected structure','Date added','lat','lon','Distance m'])
def osm_context(lat,lon,radius):
    r=int(min(2000,radius))
    q=f'''[out:json][timeout:25];(
    nwr["railway"~"^(station|halt|tram_stop)$"](around:{r},{lat},{lon});
    nwr["highway"="bus_stop"](around:{r},{lat},{lon});
    nwr["amenity"~"^(school|library|clinic|hospital|pharmacy|community_centre|marketplace)$"](around:{r},{lat},{lon});
    nwr["shop"~"^(supermarket|convenience)$"](around:{r},{lat},{lon});
    nwr["leisure"="park"](around:{r},{lat},{lon});
    nwr["building:levels"](around:{r},{lat},{lon});
    );out tags center 2500;'''
    obj=fetch(OSM,{'data':q},timeout=35)
    rows=[]
    for e in obj.get('elements',[]):
        t=e.get('tags',{});p=e.get('center',e)
        try:
            y,x=float(p['lat']),float(p['lon']);d=distance_m(lat,lon,y,x)
            if d>r:continue
        except (TypeError,KeyError,ValueError):continue
        typ='Building levels' if 'building:levels' in t else ''
        if t.get('railway') in ('station','halt','tram_stop'):typ='Rail / tram'
        elif t.get('highway')=='bus_stop':typ='Bus stop'
        elif t.get('amenity'):typ=t['amenity'].replace('_',' ').title()
        elif t.get('shop'):typ='Food shop'
        elif t.get('leisure')=='park':typ='Park'
        rows.append({'Type':typ,'Name':text(t.get('name')),'Levels tag':text(t.get('building:levels')),'lat':y,'lon':x,'Distance m':round(d),'OSM ID':f"{e['type']}/{e['id']}"})
    df=pd.DataFrame(rows,columns=['Type','Name','Levels tag','lat','lon','Distance m','OSM ID'])
    return df,{'source':'https://www.openstreetmap.org/copyright','retrieved':utc(),'radius':r,'possibly_truncated':len(obj.get('elements',[]))>=2500 or bool(obj.get('remark')),'note':'Volunteered mapping; missing tags are not absence; counts can duplicate facilities.'}
def academic(query):
    if not query.strip():return pd.DataFrame()
    obj=fetch(CROSSREF,{'query.bibliographic':query[:200],'filter':'type:journal-article','rows':12,'select':'DOI,title,published,container-title,URL'})
    rows=[]
    for r in obj.get('message',{}).get('items',[]):
        parts=r.get('published',{}).get('date-parts',[[]])[0]
        rows.append({'Title':(r.get('title') or [''])[0],'Year':parts[0] if parts else None,'Journal':(r.get('container-title') or [''])[0],'DOI':r.get('DOI',''),'Link':safe_link(r.get('URL'))})
    return pd.DataFrame(rows)
