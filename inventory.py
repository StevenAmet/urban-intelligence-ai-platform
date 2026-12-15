"""Public OSM place and building inventory, not a tenancy or vacancy survey."""
import json, math, re, unicodedata
import pandas as pd
from shapely.geometry import LineString, Point
from engine import distance_m
from sources import fetch, OSM, utc

STREETS={
 'City Quay / former City Arts Centre':('City Quay',),
 'O’Connell Street':('O’Connell Street',),
 'Parnell Street':('Parnell Street',),
 'Thomas Street':('Thomas Street',),
 'College Green':('College Green',),
 'Patrick Street / Grand Parade':('Patrick Street','Saint Patrick’s Street','St Patrick’s Street','Grand Parade'),
 'Limerick O’Connell Street':('O’Connell Street',)
}
PLACE_COLS=['Mapped name','Category','Type','Street','Public address','Street match','Distance m','lat','lon','OSM ID','Map link','Mapped status']
BUILDING_COLS=['Building name','Building category','Building tag','Use tag','Levels','Street','Street match','Distance m','lat','lon','OSM ID','Map link','Mapped status']
def txt(v):return str(v) if v is not None else ''
def norm(v):
    s=unicodedata.normalize('NFKD',txt(v)).lower().replace('’',"'").replace('‘',"'")
    s=re.sub(r"[^a-z0-9 ]",'',s)
    s=re.sub(r'\b(upper|lower)\b','',s)
    s=re.sub(r'\bst\b','saint',s)
    return ' '.join(s.split())
def matches(name,streets):
    return bool(name) and norm(name) in {norm(s) for s in streets}
def label(v):return txt(v).replace('_',' ').replace(';',' / ').strip().capitalize()
def mapped_status(t):
    if t.get('shop') in ('vacant','empty') or t.get('vacant')=='yes':return 'Tagged vacant — verify'
    for k in ('abandoned','disused','demolished','construction'):
        if t.get(k)=='yes' or t.get('building')==k or any(str(x).startswith(k+':') and str(v) not in ('no','false','') for x,v in t.items()):
            return label(k)+' tag — verify'
    return 'Mapped use — verify current status'
def place_category(t):
    shop=t.get('shop','');amenity=t.get('amenity','');tourism=t.get('tourism','')
    if shop in ('vacant','empty'):return ('Vacant unit tag','Vacant shop tag')
    if mapped_status(t)!='Mapped use — verify current status':
        return None
    if amenity in ('restaurant','cafe','fast_food','pub','bar','biergarten','food_court','ice_cream'):return ('Food & drink',label(amenity))
    if tourism in ('hotel','hostel','guest_house','motel','apartment','bed_and_breakfast'):return ('Hotels & accommodation',label(tourism))
    if amenity in ('bank','bureau_de_change','credit_union'):return ('Financial services',label(amenity))
    if amenity in ('clinic','doctors','dentist','hospital','pharmacy','veterinary') or t.get('healthcare'):return ('Health services',label(t.get('healthcare') or amenity))
    if amenity in ('school','college','university','kindergarten','library','community_centre','townhall','place_of_worship','police','courthouse','post_office','social_facility'):return ('Public & community',label(amenity))
    if tourism in ('museum','gallery','attraction','artwork') or amenity in ('cinema','theatre','arts_centre') or t.get('leisure') in ('fitness_centre','sports_centre','park'):return ('Culture & leisure',label(tourism or amenity or t.get('leisure')))
    if shop and shop not in ('no','yes','disused','abandoned'):
        group='Retail & shops'
        if shop in ('hairdresser','beauty','tattoo','laundry','dry_cleaning','optician','travel_agency','estate_agent','massage','tailor','repair'):group='Personal & local services'
        return (group,label(shop))
    if t.get('office') not in (None,'','no'):return ('Offices & professional services',label(t['office']))
    if t.get('craft') not in (None,'','no'):return ('Personal & local services',label(t['craft']))
    return None
def building_category(t):
    b=txt(t.get('building')).lower();use=txt(t.get('building:use')).lower()
    if not b or b in ('no','roof','shed','garage','garages','carport','hut','transformer_tower','service'):return None
    if mapped_status(t)!='Mapped use — verify current status':return 'Other / inactive tag'
    residential={'apartments','residential','house','detached','semidetached_house','terrace','bungalow','dormitory'}
    commercial={'retail','commercial','office','hotel','shop','restaurant','mixed_use','mixed'}
    uses={x.strip() for x in use.split(';') if x.strip()}
    if b in ('mixed_use','mixed') or uses & {'mixed_use','mixed'} or ((uses|{b}) & residential and (uses|{b}) & commercial):
        return 'Mixed use (explicit tags)'
    effective=use if use in residential|commercial else b
    if effective=='apartments':return 'Apartment buildings'
    if effective in ('house','detached','semidetached_house','terrace','bungalow'):return 'Houses / terraces'
    if effective in ('residential','dormitory'):return 'Other residential'
    if effective in ('retail','commercial','shop','restaurant'):return 'Commercial / retail buildings'
    if effective=='office':return 'Office buildings'
    if effective=='hotel':return 'Hotel buildings'
    if b in ('school','university','hospital','church','cathedral','civic','public','government','college','kindergarten','religious','mosque','synagogue'):return 'Public / community buildings'
    if b in ('industrial','warehouse','manufacture'):return 'Industrial / warehouse'
    return 'Use unspecified / other'
def parse_inventory(obj,lat,lon,radius,streets=()):
    places=[];buildings=[];seen=set();lines=[]
    # Project small local distances into metres. Geometry is a centreline, not a frontage survey.
    scale=111195*math.cos(math.radians(lat))
    def xy(x,y):return ((float(x)-lon)*scale,(float(y)-lat)*111195)
    for e in obj.get('elements',[]):
        t=e.get('tags',{})
        if streets and t.get('highway') and matches(t.get('name'),streets):
            try:
                pts=[xy(p['lon'],p['lat']) for p in e['geometry']]
                if len(pts)>1:lines.append(LineString(pts))
            except (KeyError,ValueError,TypeError):pass
    for e in obj.get('elements',[]):
        t=e.get('tags',{});p=e.get('center',e);eid=f"{e.get('type')}/{e.get('id')}"
        if eid in seen:continue
        try:
            y,x=float(p['lat']),float(p['lon']);dist=distance_m(lat,lon,y,x)
            if not math.isfinite(dist) or dist>radius:continue
        except (KeyError,TypeError,ValueError):continue
        seen.add(eid)
        street=txt(t.get('addr:street') or t.get('addr:place'))
        if streets:
            if matches(street,streets):match='Address on street'
            elif street:match='Other street'
            elif lines and min(line.distance(Point(xy(x,y))) for line in lines)<=35:match='Near street — address unknown'
            else:match='Nearby area — address unknown'
        else:match='Within study area'
        status=mapped_status(t);url='https://www.openstreetmap.org/'+eid
        category=place_category(t)
        if category:
            # Exclude unlabelled non-public detail and retain only public establishment names.
            n=txt(t.get('name') or t.get('brand')) or 'Unnamed mapped place'
            address=' '.join(v for v in (txt(t.get('addr:housenumber')),street) if v)
            places.append([n,*category,street,address,match,round(dist),y,x,eid,url,status])
        b=building_category(t)
        if b:
            # No resident names, household details or private residential addresses.
            name=txt(t.get('name')) if b not in ('Houses / terraces','Other residential','Apartment buildings') else ''
            buildings.append([name or 'Unnamed building',b,txt(t.get('building')),txt(t.get('building:use')),txt(t.get('building:levels')),street,match,round(dist),y,x,eid,url,status])
    p=pd.DataFrame(places,columns=PLACE_COLS);b=pd.DataFrame(buildings,columns=BUILDING_COLS)
    # OSM often contains both a POI node and area for the same business. Collapse identical
    # name/category/address within 25m, but do not merge unnamed or geographically separate branches.
    if not p.empty:
        kept=[];groups={}
        for i,r in p.sort_values('Distance m').iterrows():
            key=(norm(r['Mapped name']),r.Category,norm(r['Street']),norm(r['Public address']))
            previous=groups.setdefault(key,[])
            if r['Mapped name']!='Unnamed mapped place' and any(distance_m(r.lat,r.lon,y,x)<=25 for y,x in previous):continue
            previous.append((r.lat,r.lon));kept.append(i)
        p=p.loc[kept].reset_index(drop=True)
    return {'places':p.sort_values('Distance m').reset_index(drop=True),'buildings':b.sort_values('Distance m').reset_index(drop=True),'street_geometry_found':bool(lines)}
def inventory(lat,lon,radius,streets=()):
    if not (51<=lat<=56 and -11<=lon<=-5 and 100<=radius<=5000):raise ValueError('Invalid study area.')
    r=int(min(1000,radius));around=f'(around:{r},{lat},{lon})'
    roads=''
    if streets:
        # Match named street segments, including O'Connell Street Upper/Lower. Inputs are
        # curated public street names only. Regex is quoted as a JSON string.
        pattern='^('+ '|'.join(re.escape(s).replace('’', "['’]").replace(r'\ ', ' ') for s in streets) +')( Upper| Lower)?$'
        roads=f'way["highway"]["name"~{json.dumps(pattern)},i]{around};out geom 100;'
    q=f'''[out:json][timeout:25];(
    nwr["shop"]{around};
    nwr["office"]{around};
    nwr["craft"]{around};
    nwr["amenity"~"^(restaurant|cafe|fast_food|pub|bar|biergarten|food_court|ice_cream|bank|bureau_de_change|credit_union|clinic|doctors|dentist|hospital|pharmacy|veterinary|school|college|university|kindergarten|library|community_centre|townhall|place_of_worship|police|courthouse|post_office|social_facility|cinema|theatre|arts_centre)$"]{around};
    nwr["healthcare"]{around};
    nwr["tourism"~"^(hotel|hostel|guest_house|motel|apartment|bed_and_breakfast|museum|gallery|attraction|artwork)$"]{around};
    nwr["leisure"~"^(fitness_centre|sports_centre|park)$"]{around};
    );out tags center 1800;
    (way["building"]{around};relation["building"]{around};);out tags center 2200;
    {roads}'''
    obj=fetch(OSM,{'data':q},limit=15_000_000,timeout=35)
    if obj.get('remark') and not obj.get('elements'):raise ValueError('OpenStreetMap provider returned an incomplete response.')
    result=parse_inventory(obj,lat,lon,r,streets)
    meta={'source':'https://www.openstreetmap.org/copyright','retrieved':utc(),'map_data_timestamp':obj.get('osm3s',{}).get('timestamp_osm_base','Unknown'),'radius':r,'possibly_truncated':bool(obj.get('remark')) or len(obj.get('elements',[]))>=1800 or len(result['buildings'])>=2200,'street_geometry_found':result.pop('street_geometry_found'),'note':'OpenStreetMap mapped uses, not a verified occupancy census; approximate centre points, incomplete tags, possible duplicate buildings; records may be outdated.'}
    return result,meta
def mix(frame,field):
    if frame is None or frame.empty:return pd.DataFrame(columns=[field,'Mapped records','Share of mapped records'])
    c=frame[field].value_counts().rename_axis(field).reset_index(name='Mapped records')
    c['Share of mapped records']=c['Mapped records']/len(frame)
    return c
def residential_count(b):
    return int(b['Building category'].isin(['Apartment buildings','Houses / terraces','Other residential']).sum()) if b is not None else None
def business_count(p):
    return int(p.Category.isin(['Retail & shops','Food & drink','Hotels & accommodation','Financial services','Health services','Offices & professional services','Personal & local services']).sum()) if p is not None else None
