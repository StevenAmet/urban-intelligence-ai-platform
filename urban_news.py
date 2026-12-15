"""Small, transparent urban news index. No article scraping or LLM calls."""
import re, json, unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlparse, urlencode
from hashlib import sha256

COUNTIES="Antrim Armagh Carlow Cavan Clare Cork Derry Donegal Down Dublin Fermanagh Galway Kerry Kildare Kilkenny Laois Leitrim Limerick Longford Louth Mayo Meath Monaghan Offaly Roscommon Sligo Tipperary Tyrone Waterford Westmeath Wexford Wicklow".split()
ALIASES={
'Dublin':['Dublin','Dún Laoghaire','Dun Laoghaire','Tallaght','Fingal','Swords','Balbriggan','Clondalkin','Lucan','Rathmines','Donnybrook','Blackrock Dublin','City Quay','MetroLink','DART Underground','Ballymun','Clontarf','Phibsborough','Liberties','Ballyfermot','Dundrum','Dalkey'],
'Cork':['Cork','Cobh','Midleton','Mallow','Bandon','Kinsale','Skibbereen','Clonakilty','Fermoy','Youghal','Macroom','Bantry'],
'Limerick':['Limerick','Cleeves Riverside','Adare','Newcastle West','Abbeyfeale'],
'Galway':['Galway','Dunmore','Tuam','Ballinasloe','Oranmore','Loughrea','Clifden','Athenry'],
'Kerry':['Kerry','Tralee','Killarney','Listowel','Kenmare','Dingle'],
'Kildare':['Kildare','Naas','Maynooth','Celbridge','Leixlip','Athy','Newbridge','Kilcock'],
'Meath':['Meath','Navan','Trim','Dunshaughlin','Ashbourne','Kells','Dunboyne'],
'Wicklow':['Wicklow','Bray','Greystones','Arklow','Blessington','Baltinglass'],
'Louth':['Louth','Drogheda','Dundalk','Ardee'],
'Clare':['Clare','Ennis','Shannon','Kilrush','Ennistymon'],
'Waterford':['Waterford','Dungarvan','Tramore','Lismore'],
'Westmeath':['Westmeath','Mullingar','Athlone'],
'Roscommon':['Roscommon','Boyle','Castlerea'],
'Offaly':['Offaly','Tullamore','Birr','Edenderry'],
'Laois':['Laois','Portlaoise','Portarlington','Mountmellick'],
'Mayo':['Mayo','Castlebar','Westport','Ballina','Claremorris'],
'Donegal':['Donegal','Letterkenny','Buncrana','Ballyshannon'],
'Tipperary':['Tipperary','Clonmel','Nenagh','Thurles','Cashel','Carrick-on-Suir'],
'Wexford':['Wexford','Gorey','Enniscorthy','New Ross'],
'Carlow':['Carlow','Tullow','Bagenalstown'],
'Kilkenny':['Kilkenny','Castlecomer','Thomastown'],
'Leitrim':['Leitrim','Carrick-on-Shannon','Manorhamilton'],
'Longford':['Longford','Granard'],
'Cavan':['Cavan','Bailieborough','Virginia'],
'Monaghan':['Monaghan','Clones','Carrickmacross'],
'Antrim':['Antrim','Belfast','Ballymena','Lisburn','Carrickfergus'],
'Down':['Down','Newry','Bangor','Newtownards','Banbridge','Downpatrick'],
'Armagh':['Armagh','Portadown','Lurgan','Craigavon'],
'Derry':['Derry','Londonderry','Coleraine','Limavady','Magherafelt'],
'Fermanagh':['Fermanagh','Enniskillen'],
'Tyrone':['Tyrone','Omagh','Dungannon','Cookstown','Strabane']
}
# Ambiguous everyday terms need explicit county wording. Border towns can match more than one county.
AMBIGUOUS={'down','trim','claire','shannon','virginia','boyle','bangor','ballina','dunmore','newbridge','blackrock','dingle','kells','rush','dunmore'}
TOPICS={
 'Dereliction & reuse':r'derelict\w*|vacan(?:t|cy)|empty (?:building|shop|home|property|unit)|adaptive reuse|conversion|former (?:cinema|store|factory|hotel|hospital|mill|pub|bank)|refurbish\w*',
 'Planning & development':r'planning (?:permission|approval|application|refusal|decision|appeal)|(?:planning|permission) (?:granted|refused|secured)|rezon\w*|development plan|redevelopment|planning board|coimisi[uú]n plean[aá]la|high-rise|tower block|storeys?',
 'Housing & mixed use':r'\b(?:apartments?|housing|homes|residential development|mixed[- ]use|student accommodation)\b',
 'Transport & public spaces':r'metrolink|dart\+?|luas|rail(?:way)? (?:line|station|link|extension)|pedestrianis\w*|public realm|cycleway|greenway|transport hub|station quarter|urban park',
 'Property & regeneration':r'regeneration|brownfield|town cent(?:re|er)|city cent(?:re|er) (?:renewal|development)|commercial property|real estate|retail (?:unit|park|development)|office (?:block|building|development)|hotel (?:development|plans)|property (?:development|investment|market)|construction'
}
GUIDANCE={
'Dereliction & reuse':('Investigate repair and reuse before demolition. Test homes above shops, workspace or community uses, keeping historic fabric where viable.','Confirm current occupancy and legal status, condition, ownership, fire access, daylight, renovation costs and grant eligibility.','SCSI: renovation costs and feasibility','https://scsi.ie/press-release-real-cost-of-renovation-report/'),
'Planning & development':('Compare the reported scheme with a context-sensitive alternative: active ground floors, appropriate density, public space and a useful mix of uses. If refused, start with the actual refusal reasons.','Read the original application, drawings, decision, conditions and any appeal. Permission is not proof of construction.','Official planning appeals and decisions','https://www.pleanala.ie/'),
'Housing & mixed use':('Investigate how homes, local shops and services could support each other; compare reuse and compact infill with new development.','Verify the site, unit mix, infrastructure, daylight, affordability, access and statutory policy.','Government compact settlements guidance','https://www.gov.ie/en/department-of-housing-local-government-and-heritage/publications/sustainable-residential-development-and-compact-settlements-guidelines-for-planning-authorities/'),
'Transport & public spaces':('Prioritise accessible walking links, safer crossings, greenery and active street edges; compare modest improvements with larger infrastructure options.','Check official route status, demand, accessibility, servicing, funding and effects on surrounding streets.','Global Street Design Guide','https://globaldesigningcities.org/publication/global-street-design-guide/'),
'Property & regeneration':('Explore whether an existing building or underused site could support a better mix of activities and improve its relationship with the street.','Confirm whether a specific site is involved, verify its use and planning history, and assess heritage, local demand and delivery constraints.','Global Street Design Guide','https://globaldesigningcities.org/publication/global-street-design-guide/')
}
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if not unicodedata.combining(c))
def has(text,term):
    return bool(re.search(r'(?<!\w)'+re.escape(norm(term))+r'(?!\w)',norm(text)))
def locations(title):
    result=[]
    for county in COUNTIES:
        names=ALIASES.get(county,[county])
        for name in names:
            if norm(name) in AMBIGUOUS:
                if has(title,'county '+county) or has(title,'co '+county) or has(title,'co. '+county):result.append(county);break
            elif has(title,name):result.append(county);break
    return result
def classify(title):
    return [k for k,p in TOPICS.items() if re.search(p,title,re.I)]
def valid_url(url):
    try:
        p=urlparse(url)
        return p.scheme=='https' and bool(p.hostname) and not p.username and not p.password
    except (ValueError,TypeError):return False
def article_id(title,publisher):
    return sha256((re.sub(r'[^a-z0-9]+',' ',norm(title)).strip()+'|'+norm(publisher)).encode()).hexdigest()[:20]
def analysis_for(item):
    return GUIDANCE[item['topics'][0]]
def query_link(location='',topic=''):
    q=' '.join(x for x in ('Ireland',location if location not in ('All Ireland','Location not identified') else '',topic if topic!='All topics' else '', 'planning property regeneration') if x)
    return 'https://news.google.com/search?'+urlencode({'q':q+' when:30d','hl':'en-IE','gl':'IE','ceid':'IE:en'})
def read_index(path):
    try:
        data=json.loads(Path(path).read_text(encoding='utf-8'))
        return data if isinstance(data,dict) and isinstance(data.get('items'),list) else {'items':[]}
    except (OSError,ValueError):return {'items':[]}
def select_items(items,county='All Ireland',topic='All topics',search='',days=30,today=None):
    today=today or datetime.now(timezone.utc).date()
    cutoff=today-timedelta(days=days-1)
    results=[]
    for i in items:
        try:published=datetime.fromisoformat(i['published']).date()
        except (ValueError,TypeError,KeyError):continue
        if not cutoff<=published<=today:continue
        if county=='Location not identified' and i.get('locations'):continue
        if county not in ('All Ireland','Location not identified') and county not in i.get('locations',[]):continue
        if topic!='All topics' and topic not in i.get('topics',[]):continue
        if search and not all(norm(x) in norm(' '.join([i['title'],i.get('publisher',''),i.get('summary',''),' '.join(i.get('locations',[]))])) for x in search.split()):continue
        if i.get('topics') and valid_url(i.get('url','')):results.append(i)
    return sorted(results,key=lambda i:(i['published'],i['id']),reverse=True)
