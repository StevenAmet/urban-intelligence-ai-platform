"""Daily public news discovery. Bounded RSS requests; no paywall bypass or full-text copying."""
import json,re,time
from pathlib import Path
from datetime import datetime,timezone,timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode,urlparse
from xml.etree import ElementTree as ET
import requests
from urban_news import locations,classify,valid_url,article_id,read_index

ROOT=Path(__file__).resolve().parent
INDEX=ROOT/'data'/'urban_news.json'
SEED=ROOT/'data'/'reviewed_news.json'
FEEDS={
 'National vacancy & reuse':'(Ireland OR Irish) (derelict OR vacant OR regeneration) (building OR homes OR property)',
 'National planning':'(Ireland OR Irish) ("planning permission" OR "planning approval" OR redevelopment OR "planning refusal")',
 'National housing & commercial':'(Ireland OR Irish) (apartments OR "mixed use" OR "commercial property" OR "property development")',
 'National transport & streets':'(Ireland OR Irish) (MetroLink OR DART OR Luas OR "public realm" OR pedestrianisation OR "rail station")',
 'Dublin & eastern counties':'(Dublin OR Kildare OR Meath OR Wicklow OR Louth OR Wexford) (derelict OR regeneration OR "planning permission" OR redevelopment)',
 'Southern counties':'(Cork OR Kerry OR Limerick OR Clare OR Tipperary OR Waterford OR Kilkenny OR Carlow) (derelict OR regeneration OR "planning permission" OR redevelopment)',
 'Western & midland counties':'(Galway OR Mayo OR Sligo OR Roscommon OR Leitrim OR Longford OR Westmeath OR Offaly OR Laois) (derelict OR regeneration OR "planning permission" OR redevelopment)',
 'Northern counties':'(Donegal OR Cavan OR Monaghan OR Belfast OR Antrim OR Derry OR Armagh OR Fermanagh OR Tyrone OR Downpatrick OR Newry) (derelict OR regeneration OR "planning permission" OR redevelopment)'
}
DIRECT={'Irish Examiner Ireland':'https://feeds.feedburner.com/ieireland','Irish Examiner Business':'https://feeds.feedburner.com/iebusiness'}
UA={'User-Agent':'UrbanCityExplorer/2.1 (https://github.com/StevenAmet/urban-intelligence-ai-platform)'}
def fetch(url):
    with requests.get(url,headers=UA,timeout=(8,20),stream=True) as r:
        r.raise_for_status()
        data=bytearray()
        for b in r.iter_content(16384):
            data.extend(b)
            if len(data)>3_000_000:raise ValueError('Feed exceeds 3 MB')
        return bytes(data)
def rss_url(q):
    return 'https://news.google.com/rss/search?'+urlencode({'q':q+' when:14d','hl':'en-IE','gl':'IE','ceid':'IE:en'})
def parse_feed(raw,feed_name,now):
    if re.search(br'<!\s*(DOCTYPE|ENTITY)',raw,re.I):raise ValueError('Unsafe XML declaration')
    root=ET.fromstring(raw)
    if root.tag!='rss' or root.find('channel') is None:raise ValueError('Unexpected RSS format')
    rows=[]
    for node in root.findall('./channel/item')[:100]:
        title=' '.join((node.findtext('title') or '').split())
        link=(node.findtext('link') or '').strip()
        source=node.find('source')
        publisher=' '.join(((source.text or '') if source is not None else 'Irish Examiner' if feed_name.startswith('Irish Examiner') else '').split())
        if publisher and title.endswith(' - '+publisher):title=title[:-len(publisher)-3]
        if not title or len(title)>400 or not valid_url(link) or not publisher:continue
        topics=classify(title)
        if not topics:continue
        loc=locations(title)
        source_url=source.attrib.get('url','') if source is not None else 'https://www.irishexaminer.com/'
        domain=(urlparse(source_url).hostname or '').lower()
        # Search edition alone does not prove a story is about Ireland. Use a location or Irish
        # publisher domain, and flag unlocated reports instead of inventing a county.
        if not loc and not (domain.endswith('.ie') or domain in ('irishtimes.com','www.irishtimes.com','independent.ie','www.independent.ie') or re.search(r'\b(?:Ireland|Irish|Northern Ireland)\b',title,re.I)):continue
        try:
            published=parsedate_to_datetime(node.findtext('pubDate') or '').astimezone(timezone.utc)
        except (ValueError,TypeError,OverflowError):continue
        if published>now+timedelta(hours=1) or published<now-timedelta(days=30):continue
        rows.append({'id':article_id(title,publisher),'title':title,'publisher':publisher[:120],'published':published.date().isoformat(),'url':link,'locations':loc,'topics':topics,'kind':'Headline research lead'})
    return rows
def build(now=None,loader=fetch):
    now=now or datetime.now(timezone.utc)
    old=read_index(INDEX);seed=read_index(SEED)
    by_id={i['id']:i for i in old.get('items',[]) if i.get('id')}
    by_id.update({i['id']:i for i in seed.get('items',[])})
    statuses=[]
    for name,url in [(n,rss_url(q)) for n,q in FEEDS.items()]+list(DIRECT.items()):
        try:
            rows=parse_feed(loader(url),name,now)
            for i in rows:by_id[i['id']]=i
            statuses.append({'source':name,'status':'Retrieved','matches':len(rows)})
        except Exception as e:statuses.append({'source':name,'status':'Unavailable','detail':type(e).__name__+': '+str(e)[:160],'matches':0})
        if loader is fetch:time.sleep(1)
    cutoff=(now.date()-timedelta(days=89)).isoformat()
    items=sorted([i for i in by_id.values() if cutoff<=i.get('published','')<=now.date().isoformat()],key=lambda i:(i['published'],i['id']),reverse=True)
    # Keep reviewed records and cap the rolling archive.
    reviewed=[i for i in items if i['kind']=='Reviewed source']
    automatic=[i for i in items if i['kind']!='Reviewed source'][:600]
    # Remove headline duplicates of manually reviewed original URL; do not merge unrelated stories.
    direct_urls={i['url'] for i in reviewed}
    items=sorted(reviewed+[i for i in automatic if i['url'] not in direct_urls],key=lambda i:(i['published'],i['id']),reverse=True)
    success=sum(x['status']=='Retrieved' for x in statuses)
    return {'version':1,'last_attempt':now.isoformat(timespec='seconds'),'last_success':now.isoformat(timespec='seconds') if success else old.get('last_success'),'sources':statuses,'items':items}
if __name__=='__main__':
    data=build()
    INDEX.parent.mkdir(exist_ok=True)
    tmp=INDEX.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(INDEX)
    print(json.dumps({'last_attempt':data['last_attempt'],'sources':data['sources'],'stored':len(data['items'])},ensure_ascii=False,indent=2))
