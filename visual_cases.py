"""Curated visual case studies. Facts are dated to their cited reports, not a live vacancy census."""
from datetime import date
from hashlib import md5
from urllib.parse import quote, urlencode

REVIEWED='15 December 2026'

def photo(id,filename,caption,credit,year,license,license_url):
    return dict(id=id,filename=filename,caption=caption,credit=credit,year=year,license=license,license_url=license_url)
CC4='https://creativecommons.org/licenses/by-sa/4.0/'
CC2='https://creativecommons.org/licenses/by-sa/2.0/'
CC0='https://creativecommons.org/publicdomain/zero/1.0/'
PD='https://commons.wikimedia.org/wiki/Commons:Licensing#Public_domain'
PHOTOS={
 'gpo':photo('gpo',"GPO, O'Connell Street, Dublin (2022).jpg",'General Post Office, O’Connell Street','Darren J. Prior','2022','CC BY-SA 4.0',CC4),
 '44oconnell':photo('44oconnell',"44 O'Connell Street 01.jpg",'No. 44 O’Connell Street Upper — historic frontage','Smirkybec','September 2026','CC0',CC0),
 'cityarts':photo('cityarts','MANY YEARS AGO THIS BUILDING WAS NAMED THE CITY ARTS CENTER (CITY QUAY - MOSS STREET)-153944.jpg','Former City Arts Centre, City Quay / Moss Street','William Murphy','2019','CC BY-SA 2.0',CC2),
 'cork':photo('cork',"St Patrick's Street, Cork City Centre 2019.jpg",'St Patrick’s Street, Cork — street context','DylanGLC2017','2019','CC0',CC0),
 'limerick':photo('limerick',"O'Connell Street - Limerick (5770740229).jpg",'O’Connell Street, Limerick — historical street view','William Murphy','2011','CC BY-SA 2.0',CC2),
 'path':photo('path','PATH.jpg','Toronto PATH — international precedent, not Dublin','Raysonho','2009','Public domain',PD),
}
def file_page(p):return 'https://commons.wikimedia.org/wiki/File:'+quote(p['filename'].replace(' ','_'),safe='()')
def image_url(p):
    fn=p['filename'].replace(' ','_')
    h=md5(fn.encode('utf-8')).hexdigest()
    return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(fn,safe="()")}'
def article(date,publisher,title,summary,url):
    return dict(date=date,publisher=publisher,title=title,summary=summary,url=url)
CASES={
 'oconnell':{
  'city':'Dublin','name':'O’Connell Street','short':'O’Connell Street','location':'Upper O’Connell Street / Moore Street, Dublin 1','coords':(53.3506,-6.2603),'theme':'Regeneration','status':'Redevelopment and transport plans reported',
  'photos':['gpo','44oconnell'],
  'intro':'A major civic and shopping street where historic buildings, busy retail and long-running redevelopment projects sit side by side.',
  'buildings':[
   {'name':'Former Carlton Cinema and adjoining land','type':'Former cinema / redevelopment site','status':'Part of site acquired for MetroLink — July 2026','detail':'RTÉ reported that a portion of the former Carlton site was acquired by Transport Infrastructure Ireland for the planned metro. Other parts of the wider redevelopment have their own planning history.','source':'https://www.rte.ie/news/2026/0708/1582288-metrolink-committee/'},
   {'name':'General Post Office','type':'Civic / historic landmark','status':'Existing landmark; no vacancy claim','detail':'A prominent historic building and reference point for the surrounding streetscape. The photograph is from 2022.','source':file_page(PHOTOS['gpo'])},
   {'name':'Penneys, 39 O’Connell Street','type':'Retail','status':'Store listed by retailer','detail':'The retailer’s store locator lists this address, and it reported a refurbishment in 2025. This is a selected public business, not an exhaustive street inventory.','source':'https://www.primark.com/en-ie/stores/dublin/39-oconnell-street'},
   {'name':'44 O’Connell Street Upper','type':'Historic building','status':'Photographed September 2026; occupation not verified','detail':'The Commons photo describes its earlier use by the meteorological service and An Gúm. No present tenant or derelict classification is inferred.','source':file_page(PHOTOS['44oconnell'])}],
  'news':[
   article('2026-07-08','RTÉ','Former Carlton site: land acquired for MetroLink','Part of the larger O’Connell Street redevelopment land was acquired for the planned metro station.','https://www.rte.ie/news/2026/0708/1582288-metrolink-committee/'),
   article('2025-08-29','The Irish Times','Long-running dereliction concerns','Reporting identified the long-vacant plot beside the former Carlton Cinema and other nearby heritage concerns.','https://www.irishtimes.com/ireland/dublin/2025/08/29/dublin-city-council-accused-of-failing-to-register-derelict-sites/'),
   article('2024-09-18','The Irish Times','Mixed-use redevelopment approved at appeal stage','The planning board approved the wider O’Connell Street–Moore Street redevelopment, including retail, office and residential proposals. The subsequent metro acquisition means the current design and phasing must be checked.','https://www.irishtimes.com/ireland/dublin/2024/09/18/redevelopment-of-historic-dublin-site-from-oconnell-street-to-moore-street-finally-approved/'),
   article('2025-06-12','The Irish Times','Penneys store investment','A substantial refurbishment of the existing retailer was reported, an example of investment in active street uses.','https://www.irishtimes.com/business/2025/06/12/penneys-oconnell-st-revamped-in-5-million-commitment-to-bricks-and-mortar/')],
  'ideas':[
   ('Bring the missing street frontage back into use','Investigate a mix of shops, upper-floor homes and cultural space around the station, protecting historic façades and the significance of Moore Street.'),
   ('Create a better arrival into the city','Design a safe, accessible interchange with active shopfronts and clear walking routes between the GPO, Henry Street and the future metro station.'),
   ('Reuse before demolition','Survey building condition and upper-floor use; keep viable buildings in productive use rather than assuming every old building is vacant.')],
  'precedent':('Barcelona superblocks','Trials of traffic reallocation have been studied for changes in public-space use and wellbeing; apply the lessons cautiously and test deliveries, bus access and traffic displacement.','https://pubmed.ncbi.nlm.nih.gov/39962528/'),
  'checks':'Check the latest Carlton/MetroLink design, appeal conditions, heritage protections, owner agreements and actual occupancy.',
  'query':'Dublin O Connell Street Carlton Cinema Moore Street redevelopment planning derelict'},
 'cityarts':{
  'city':'Dublin','name':'City Quay / former City Arts Centre','short':'City Quay / City Arts','location':'1 City Quay / Moss Street, Dublin 2','coords':(53.3468,-6.2528),'theme':'Architecture & height','status':'Two office schemes reported refused in July 2026',
  'photos':['cityarts'],
  'intro':'A prominent waterfront site near the Talbot Memorial Bridge, with a history of arts use and unsuccessful redevelopment proposals.',
  'buildings':[
   {'name':'Former City Arts Centre','type':'Former cultural building','status':'Reported derelict, April 2026','detail':'The Irish Times included the former arts centre in its follow-up on previously reported derelict buildings. This is a dated observation, not a fresh site inspection.','source':'https://www.irishtimes.com/ireland/housing-planning/2026/04/06/all-20-derelict-properties-highlighted-by-the-irish-times-a-year-ago-remain-decrepit/'},
   {'name':'Church of the Immaculate Heart of Mary and presbytery','type':'Historic religious buildings nearby','status':'Protected structures cited in appeal reporting','detail':'The reported 24-storey refusal identified impacts on these neighbouring protected structures and public spaces.','source':'https://www.rte.ie/news/business/2026/0722/1584547-24-storey-dublin-office-block-refused-planning-permission/'}],
  'news':[
   article('2026-07-22','RTÉ','24-storey office proposal refused','The appeal decision was reported as refusing the scheme, including concerns about scale and effects on neighbouring protected structures and public spaces.','https://www.rte.ie/news/business/2026/0722/1584547-24-storey-dublin-office-block-refused-planning-permission/'),
   article('2026-07-18','RTÉ','14-storey office proposal also refused','A separate scheme was reported refused, with visual impacts on identified views of the Custom House among the concerns.','https://www.rte.ie/news/regional/2026/0718/1583979-dublin-planning-ventaway/'),
   article('2026-04-06','The Irish Times','Follow-up on Dublin’s derelict properties','The former City Arts Centre was reported still derelict in the follow-up.','https://www.irishtimes.com/ireland/housing-planning/2026/04/06/all-20-derelict-properties-highlighted-by-the-irish-times-a-year-ago-remain-decrepit/')],
  'ideas':[
   ('Try a distinctive mid-rise mixed-use building','Explore a contextual block with ground-floor cultural or community space and homes or workspace above.'),
   ('Compare a carefully stepped taller element','Only investigate greater height where verified views, daylight, wind and heritage studies support the design. Both previous refusals show why simply lowering a tower may not resolve the issues.'),
   ('Improve the riverside edge','Provide an active ground floor and better pedestrian space around the site and bridge, with a design that respects nearby protected structures.')],
  'precedent':('Dublin building-height and density policy','The city’s development plan requires assessment of location and design performance. A striking landmark is not by itself a reason to grant height.','https://www.dublincity.ie/dublin-city-development-plan-2022-2028/written-statement/chapter-4-shape-and-structure-city/45-policies-and-objectives'),
  'checks':'Read the full appeal orders, check later applications, protected views, structural condition, flood risk and design feasibility. These ideas are not approved projects.',
  'query':'Dublin City Quay former City Arts Centre planning tower derelict'},
 'cork':{
  'city':'Cork','name':'St Patrick’s Street','short':'Cork • Patrick Street','location':'St Patrick’s Street, Cork city centre','coords':(51.8985,-8.4756),'theme':'Retail reuse','status':'Former department store refurbishment reported',
  'photos':['cork'],
  'intro':'Cork’s principal shopping street offers a good example of how large former department stores and smaller vacant units can be brought back into use.',
  'buildings':[
   {'name':'Former Roches Stores / Debenhams','type':'Historic department store','status':'Refurbishment nearing completion — December 2026 report','detail':'The Irish Examiner reported plans for new retail units and a planned LEGO store. Do not equate an announced opening with a shop already trading.','source':'https://www.irishexaminer.com/business/companies/arid-41947555.html'},
   {'name':'101 St Patrick’s Street','type':'Retail','status':'Reoccupation reported during 2025','detail':'The Irish Examiner reported renovation for Urban Outfitters; the 2025 year-end review described new retail arrivals.','source':'https://www.irishexaminer.com/property/commercial/arid-41662685.html'},
   {'name':'Former Quills store near the Savoy','type':'Retail reuse','status':'Mango reuse reported in July 2025','detail':'The former long-vacant retail unit was identified as a reuse example in reporting on the street.','source':'https://www.irishexaminer.com/property/commercial/arid-41662685.html'}],
  'news':[
   article('2026-12-08','The Irish Examiner','New retail plans in the former Roches building','A LEGO store was announced as the historic department store refurbishment approached completion. The opening itself is not confirmed here.','https://www.irishexaminer.com/business/companies/arid-41947555.html'),
   article('2025-11-24','The Irish Examiner','Roches redevelopment plans','The plans proposed subdividing the building into retail units while retaining its protected façade and copper dome.','https://www.irishexaminer.com/property/developmentconstruction/arid-41748081.html'),
   article('2025-07-03','The Irish Examiner','Previously vacant shops return to use','The report described the former Quills unit and other retail arrivals, alongside renovation at 101 Patrick Street.','https://www.irishexaminer.com/property/commercial/arid-41662685.html')],
  'ideas':[
   ('Retain the landmark, adapt the interiors','Reuse large commercial floorplates for a combination of smaller shops and other viable uses, protecting distinctive architecture.'),
   ('Explore upper-floor activity','Survey whether space above retail could support housing, workspace or cultural uses where fire access, daylight and heritage permit.'),
   ('Link retail to public space','Test seating, weather protection, accessible crossings and better links to adjacent streets without obstructing deliveries.')],
  'precedent':('Global Street Design Guide','Street design should combine movement, public life and access. Use locally measured conditions rather than imposing a standard width.','https://globaldesigningcities.org/publication/global-street-design-guide/'),
  'checks':'Confirm current tenant openings, planning conditions, structural constraints and access before presenting reuse proposals as deliverable.',
  'query':'Cork Patrick Street Roches Debenhams vacant retail redevelopment planning'},
 'limerick':{
  'city':'Limerick','name':'O’Connell Street, Limerick','short':'Limerick • O’Connell St','location':'O’Connell Street / Sarsfield Street, Limerick','coords':(52.6638,-8.6267),'theme':'Adaptive reuse','status':'Reuse proposals and planning approvals reported',
  'photos':['limerick'],
  'intro':'A city-centre street with Georgian heritage, commercial landmarks and opportunities to restore activity to former retail premises.',
  'buildings':[
   {'name':'Former Debenhams, 134–135 O’Connell Street','type':'Former department store','status':'Permission history; works and retail plans reported','detail':'The official planning record shows a grant date in November 2023. Later reports describe refurbishment and aparthotel proposals. Verify completion and actual tenants.','source':'https://www.eplanning.ie/LimerickCCC/AppFileRefDetails/23204/0'},
   {'name':'Former Dunnes Stores, 129–130 O’Connell Street','type':'Former retail unit','status':'Restaurant proposal approved, reported September 2026','detail':'Limerick Leader reported council approval for restaurant reuse; this does not establish that the restaurant has opened.','source':'https://www.limerickleader.ie/news/planning/council-approves-plans-for-spicy-chicken-restaurant-at-vacant-limerick-store-9076918'}],
  'news':[
   article('2026-09-17','Limerick Leader','Restaurant plan approved for former Dunnes','The council was reported to have approved a change to restaurant use in the former retail premises.','https://www.limerickleader.ie/news/planning/council-approves-plans-for-spicy-chicken-restaurant-at-vacant-limerick-store-9076918'),
   article('2025-06-27','Limerick Post','Hotel plans for former Debenhams','The local paper reported approval of revised accommodation plans for the site.','https://www.limerickpost.ie/2025/06/27/new-hotel-plan-for-former-debenhams-site-gets-green-light/'),
   article('2025-04-15','Limerick Leader','Building works reported at former Debenhams','Construction activity was reported at the junction of O’Connell Street and Sarsfield Street.','https://www.limerickleader.ie/news/politics/builders-move-on-site-at-former-debenhams-building-in-limerick-6864266')],
  'ideas':[
   ('Bring empty commercial space back to life','Investigate retail, food and drink or cultural uses on ground floors and appropriate housing or accommodation above.'),
   ('Retain and repair historic streetscapes','Prioritise viable existing buildings and traditional frontages rather than blanket redevelopment.'),
   ('Encourage activity beyond shopping hours','Connect hospitality, residential streets and public spaces with lighting, seating and accessible pedestrian routes.')],
  'precedent':('Iveagh Markets, Dublin — conservation-led reuse','Dublin City Council’s stabilisation work demonstrates why securing and repairing historic fabric may need to precede a final use decision.','https://www.dublincity.ie/news/iveagh-markets-building-stabilisation-works-update'),
  'checks':'Verify latest permission, building condition, actual occupants, accessibility and heritage requirements.',
  'query':'Limerick O Connell Street former Debenhams Dunnes vacant redevelopment planning'},
 'transport':{
  'city':'Dublin','name':'Underground Dublin','short':'Underground Dublin','location':'Dublin city centre — concept study','coords':(53.3478,-6.2570),'theme':'Transport & city design','status':'Research ideas only — not approved alignments',
  'photos':['path'],
  'intro':'Could Dublin connect major stations, shopping streets and workplaces with better rail links and short weather-protected pedestrian routes? Toronto PATH provides an international example, not a template that can be copied without study.',
  'buildings':[
   {'name':'City-centre station connections','type':'Potential pedestrian interchange concept','status':'Exploratory idea','detail':'Investigate whether short links between existing or planned stations and nearby destinations could improve access. No tunnel alignment or construction commitment is implied.','source':'https://www.metrolink.ie/en/about/route-stations/'},
   {'name':'DART+ Tunnel','type':'Longer-term rail strategy context','status':'Refer to current official transport strategy','detail':'Review cross-city rail proposals and compare them with upgrades to existing infrastructure. The dashboard does not invent an official route or forecast journey times.','source':'https://www.nationaltransport.ie/planning-and-investment/strategic-planning/greater-dublin-area-transport-strategy/'}],
  'news':[
   article('2026-07-08','RTÉ','O’Connell Street land acquisition for MetroLink','Land acquisition for the planned city-centre station illustrates the relationship between transport delivery and redevelopment.','https://www.rte.ie/news/2026/0708/1582288-metrolink-committee/')],
  'ideas':[
   ('Start with a short sheltered connection','Study a single accessible connection near a busy interchange before considering an extensive underground network. Compare covered at-grade alternatives.'),
   ('Plan station entrances with active frontages','Integrate station entrances, retail and public space so underground routes complement rather than drain street-level activity.'),
   ('Investigate cross-city rail connectivity','Consider the official long-term rail strategy alongside frequency, capacity and interchange improvements on the existing network.')],
  'precedent':('Toronto PATH','Toronto describes a mostly underground pedestrian network of over 30 kilometres connecting buildings, services and shops. Its scale is not a forecast of demand or value in Dublin.','https://www.toronto.ca/explore-enjoy/visitor-toronto/path-torontos-downtown-pedestrian-walkway/'),
  'checks':'Engineering, passenger demand, utility and archaeological surveys, flood risk, emergency access, ventilation, ownership and costs are essential before any underground proposal.',
  'query':'Dublin MetroLink DART underground tunnel city centre rail interchange'}
}
def news_search(query,today=None):
    today=today or date.today()
    try:earliest=today.replace(year=today.year-5)
    except ValueError:earliest=today.replace(year=today.year-5,day=28)
    return 'https://www.google.com/search?'+urlencode({'q':f'{query} after:{earliest.isoformat()} before:{today.isoformat()}','tbm':'nws'})
def map_link(case):
    lat,lon=case['coords']
    return f'https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=17/{lat}/{lon}'
