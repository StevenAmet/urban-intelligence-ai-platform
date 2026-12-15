import math
import pandas as pd
from engine import street,massing,transport,distance_m,catchment
from sources import parse_planning,parse_derelict,storeys,classify
from cases import TRANSPORT
from research import select_evidence

def test_width():
    m,_=street(20,2.5,1.75,1,0,0)
    assert m['Fits width'] and math.isclose(m['Remaining roadway m'],9.5)
    assert math.isclose(m['Walking cycling greening share'],.525)
    assert not street(8,3,2,1,0,0)[0]['Fits width']
def test_massing():
    m=massing(2500,.55,8,.7,.75,75,3.2,.2,25)
    assert m['Illustrative homes']==77
    assert math.isclose(m['Floor area ratio'],4.4)
    assert math.isclose(m['Height m'],25.6)
def test_transport():
    nodes=TRANSPORT['Dublin']['Cross-city rail / DART tunnel concept']['nodes']
    m,e=transport(nodes,45,6,.75,1.25,8,45,'Rail')
    assert math.isclose(m['Concept journey minutes'],m['Moving minutes']+1.5+3+8)
    assert math.isclose(m['Illustrative saving minutes'],45-m['Concept journey minutes'])
    assert math.isclose(catchment(800),math.pi*.64)
def test_parser_and_privacy():
    a={'PlanningAuthority':'Dublin City Council','ApplicationNumber':'TEST','DevelopmentDescription':'8-storey apartments','ApplicantSurname':'DO NOT RETAIN','NumResidentialUnits':10,'Decision':'GRANT','AppealDecision':'REFUSE','ReceivedDate':1767225600000}
    p={'features':[{'attributes':a,'geometry':{'x':-6.26,'y':53.35}},{'attributes':a,'geometry':{'x':-6.26,'y':53.35}},{'attributes':a,'geometry':{'x':-8.47,'y':51.9}}]}
    x=parse_planning(p,53.35,-6.26,1000)
    assert len(x)==1 and x.iloc[0]['Storeys mentioned']==8 and x.iloc[0]['Appeal decision']=='REFUSE'
    assert 'DO NOT RETAIN' not in x.to_string()
    assert storeys('No numeric mention') is None
    assert classify('public realm and cycleway')=='Infrastructure / public realm'
def test_register():
    geo={'features':[{'type':'Feature','properties':{'SiteRef':'DS1','Address':'Test site','Owner':'do not retain'},'geometry':{'type':'Point','coordinates':[-6.26,53.35]}}]}
    d=parse_derelict(geo,53.35,-6.26,1000)
    assert len(d)==1 and d.iloc[0]['Site reference']=='DS1'
    assert 'do not retain' not in d.to_string()
def test_evidence():
    e=select_evidence('Dublin','height',case='City Quay / former City Arts Centre')
    assert {'ART14','ART24','DUB'}<={x['id'] for x in e}
    assert all(x['place']!='Dublin' for x in select_evidence('Cork','height'))

def test_opportunity_watch():
    from opportunities import scan
    fixture={'features':[{'attributes':{'PlanningAuthority':'Dublin City Council','ApplicationNumber':'T1','DevelopmentAddress':'Test Quay','DevelopmentDescription':'24-storey development','Decision':'GRANT','AppealDecision':'REFUSE'},'geometry':{'x':-6.26,'y':53.35}}]}
    rows=scan(parse_planning(fixture,53.35,-6.26,1000),None,None)
    assert rows.iloc[0]['Research lead']=='Height / massing review'
    assert 'REFUSE' in rows.iloc[0]['Observed evidence']
    assert scan(None,None,None).empty

def test_inventory_mapping_and_scope():
    from inventory import parse_inventory,business_count,residential_count,mix
    lat,lon=53.3506,-6.2603
    data={'elements':[
      {'type':'node','id':1,'lat':lat,'lon':lon,'tags':{'name':'Example Cafe','amenity':'cafe','addr:street':"O'Connell Street Upper"}},
      {'type':'way','id':2,'center':{'lat':lat,'lon':lon},'tags':{'name':'Example Cafe','amenity':'cafe','addr:street':"O'Connell Street Upper"}},
      {'type':'way','id':3,'center':{'lat':lat,'lon':lon},'tags':{'building':'apartments','name':'Private label','addr:street':'O’Connell Street Lower'}},
      {'type':'way','id':4,'center':{'lat':lat,'lon':lon},'tags':{'building':'apartments','building:use':'residential;retail','addr:street':'Other Street'}},
      {'type':'node','id':5,'lat':lat,'lon':lon,'tags':{'shop':'vacant','addr:street':'O’Connell Street'}},
      {'type':'node','id':6,'lat':51.9,'lon':-8.47,'tags':{'shop':'clothes','name':'Outside study'}},
      {'type':'way','id':7,'geometry':[{'lat':lat-.001,'lon':lon},{'lat':lat+.001,'lon':lon}],'tags':{'highway':'primary','name':'O’Connell Street Lower'}},
      {'type':'node','id':8,'lat':lat,'lon':lon,'tags':{'shop':'clothes','name':'Nearby shop'}}
    ]}
    x=parse_inventory(data,lat,lon,750,('O’Connell Street',))
    p,b=x['places'],x['buildings']
    assert business_count(p)==2 and len(p)==3
    assert residential_count(b)==1 and len(b)==2
    assert 'Private label' not in b.to_string()
    assert 'Mixed use (explicit tags)' in b['Building category'].values
    assert p.loc[p['Mapped name']=='Example Cafe','Street match'].iloc[0]=='Address on street'
    assert p.loc[p['Mapped name']=='Nearby shop','Street match'].iloc[0]=='Near street — address unknown'
    assert math.isclose(mix(p,'Category')['Share of mapped records'].sum(),1)
def test_empty_inventory():
    from inventory import parse_inventory,business_count,residential_count
    x=parse_inventory({'elements':[]},53.35,-6.26,750)
    assert business_count(x['places'])==0 and residential_count(x['buildings'])==0
