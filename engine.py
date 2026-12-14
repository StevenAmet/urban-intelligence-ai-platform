"""Transparent geometry and scenario models. Not engineering or statutory assessments."""
import math
from decimal import Decimal, ROUND_FLOOR
import pandas as pd
import networkx as nx

def distance_m(a,b,c,d):
    p,q=math.radians(a),math.radians(c)
    h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(d-b)/2)**2
    return 6371008.8*2*math.asin(math.sqrt(min(1,max(0,h))))
def street(width,foot,cycle,green,loading,bus):
    vals=[foot,cycle,green,loading,bus]
    if width<=0 or any(v<0 for v in vals):raise ValueError('Positive width and nonnegative allocations required.')
    allocated=2*(foot+cycle+green)+loading+bus
    remain=width-allocated
    rows=[('Footway — both sides',2*foot),('Cycle lanes — both sides',2*cycle),('Planting — both sides',2*green),('Loading / parking',loading),('Reserved transit space',bus),('Remaining general roadway',max(0,remain))]
    return {'Remaining roadway m':remain,'Allocated non-general-road m':allocated,'Fits width':remain>=-1e-8,'Footway share':2*foot/width,'Walking cycling greening share':2*(foot+cycle+green)/width},pd.DataFrame(rows,columns=['Use','Width m'])
def massing(site,coverage,floors,residential,efficiency,unit_size,floor_height,open_space,sun_angle):
    if min(site,unit_size,floor_height,sun_angle)<=0 or not 0<=coverage<=1 or not 0<=residential<=1 or not 0<=efficiency<=1 or not 0<=open_space<=1 or floors<1 or sun_angle>=90:raise ValueError('Invalid massing assumptions.')
    # Decimal inputs avoid rounding an exact whole dwelling (e.g. 77) down to 76.
    D=lambda x:Decimal(str(x))
    footprint_d=D(site)*D(coverage);gfa_d=footprint_d*D(floors);net_d=gfa_d*D(residential)*D(efficiency)
    homes=int((net_d/D(unit_size)).to_integral_value(rounding=ROUND_FLOOR))
    footprint=float(footprint_d);gfa=float(gfa_d);net=float(net_d);height=float(D(floors)*D(floor_height))
    return {'Footprint m²':footprint,'Gross floor area m²':gfa,'Floor area ratio':gfa/site,'Residential net m²':net,'Illustrative homes':homes,'Homes per ha':homes/(site/10000),'Height m':height,'Unbuilt ground m²':site-footprint,'Target open space m²':site*open_space,'Ground area screen':site-footprint>=site*open_space,'Illustrative shadow m':height/math.tan(math.radians(sun_angle))}
def compare_massing(site,coverage,residential,efficiency,unit_size,floor_height,open_space,sun_angle,floors):
    return pd.DataFrame([{'Option':f'{n} storeys',**massing(site,coverage,n,residential,efficiency,unit_size,floor_height,open_space,sun_angle)} for n in sorted(set(floors))])
def transport(nodes,speed,headway,dwell,detour,access,baseline,kind):
    if len(nodes)<2 or speed<=0 or headway<0 or dwell<0 or detour<1 or access<0 or baseline<0:raise ValueError('Invalid route assumptions.')
    edges=[];g=nx.Graph()
    for a,b in zip(nodes,nodes[1:]):
        km=distance_m(a[1],a[2],b[1],b[2])/1000
        length=km*detour;travel=60*length/speed
        edges.append({'From':a[0],'To':b[0],'Straight line km':km,'Assumed route km':length,'Moving minutes':travel})
        g.add_edge(a[0],b[0],minutes=travel+dwell)
    path=nx.shortest_path(g,nodes[0][0],nodes[-1][0],weight='minutes')
    moving=sum(x['Moving minutes'] for x in edges);stops=max(0,len(path)-2)
    total=moving+stops*dwell+headway/2+access
    return {'Concept length km':sum(x['Assumed route km'] for x in edges),'Moving minutes':moving,'Intermediate dwell minutes':stops*dwell,'Average wait minutes':headway/2,'Access / egress minutes':access,'Concept journey minutes':total,'Assumed baseline minutes':baseline,'Illustrative saving minutes':baseline-total,'Path':' → '.join(path)},pd.DataFrame(edges)
def catchment(radius,locations=1):
    if radius<0 or locations<1:raise ValueError('Invalid catchment.')
    # Deliberately not a summed overlap-free network catchment.
    return math.pi*(radius/1000)**2
def indicators(plan,derelict,osm,meta):
    rows=[]
    def add(name,value,meaning):rows.append({'Indicator':name,'Value':value,'Interpretation':meaning})
    add('Planning applications',len(plan) if plan is not None else 'Not retrieved','Returned distinct reference/authority records within circle and selected date window; source coverage may be incomplete.')
    add('Registered site records',len(derelict) if derelict is not None else 'Not retrieved','Dublin register extract only; may include historic/removed records. Confirm current status, exact boundary and restrictions.')
    if osm is None:
        add('Nearest mapped rail/tram','Not retrieved','No spatial transit result. Do not infer absence.')
        add('Mapped buildings with level tags','Not retrieved','No building-height data acquired.')
    else:
        rail=osm[osm.Type=='Rail / tram']
        add('Nearest mapped rail/tram',f'{rail["Distance m"].min():,.0f} m' if len(rail) else 'None returned','Straight-line distance to a returned map feature, not walking distance or proof of service.')
        levels=pd.to_numeric(osm.loc[osm.Type=='Building levels','Levels tag'],errors='coerce').dropna()
        add('Mapped buildings with numeric level tags',len(levels),'Incomplete volunteered coverage; not a building survey.')
        add('Median tagged levels',f'{levels.median():.1f}' if len(levels) else 'Unknown','Median among numeric building:levels tags only; not all buildings.')
    return pd.DataFrame(rows)
OPTIONS={
 'height':[
 ('Adaptive reuse / context-led infill','Retain useful fabric and test upper-floor conversion or limited infill.','Measure structural condition, net usable area, daylight, access, fire safety and heritage value.','Potentially fewer new homes/floors and difficult retrofit layouts.'),
 ('Compact mid-rise mixed-use','Test perimeter blocks, active frontage and public space before increasing height.','Compare gross/net floor area, housing mix, daylight, wind and open space.','Bulk, ground-level servicing and overlooking can still be problematic.'),
 ('Slender landmark concept','Test a taller element only where urban context, transit and public benefit justify investigation.','Commission verified visual impact, heritage, shadow, wind, structural/fire and infrastructure studies; compare lower alternatives.','Refusal risk, skyline impact, higher complexity, embodied carbon and cost; no entitlement assumed.')],
 'regeneration':[
 ('Reuse first','Survey vacant upper floors and repairable historic buildings; test affordable homes, workspaces and cultural uses.','Confirm current occupancy, ownership, structure, access and housing/fire standards.','Refurbishment constraints, displacement, delivery funding.'),
 ('Infill and active frontages','Investigate verified derelict or underused sites for mixed-use infill and active street edges.','Verify legal register status, parcel boundary, zoning, protected structures and viability.','Fragmented ownership, archaeology and servicing.'),
 ('Public realm pilot','Test accessible crossings, seating, trees and small civic spaces with traders and residents.','Before/after footfall, noise, traffic diversion, access and maintenance.','Temporary disruption, displaced traffic and maintenance obligations.')],
 'street':[
 ('Small reversible pilot','Try crossing, seating, planting and loading-window changes before permanent construction.','Measure baseline and follow-up footfall, accessibility, traffic, collisions and business impacts.','Displacement of traffic/loading and upkeep.'),
 ('Walking and cycling priority','Reallocate measured street width to footways, protected cycling and greenery.','Survey width and junctions; test emergency access, transit and universal access.','Network impacts, parking and delivery conflicts.'),
 ('Transit and civic space','Test transit priority alongside high-quality public realm, not a blanket vehicle ban.','Model bus/tram movement, transfers, service capacity and crossings.','Reduced road flexibility and construction disruption.')],
 'path':[
 ('At-grade sheltered route','Test canopies, accessible crossings, lighting and wayfinding first.','Measure walking demand, weather exposure and frontage continuity.','Weather protection may be incomplete; street space constraints.'),
 ('Short station concourse link','Assess a single underground connection at a verified high-demand interchange.','Demand, lift/stair capacity, flood egress, utility and archaeology surveys, ownership.','Cost, ventilation, accessibility, security, maintenance.'),
 ('Phased underground network','Study linked concourses only where short segments prove useful.','Compare network use, lifecycle costs, surface retail effects and resilience.','Major geological, flood and construction risk; risk to street vitality.')],
 'rail':[
 ('Improve existing network','Test better transfers, frequencies, bus priority, walking links and capacity upgrades.','Compare real timetables, capacity, reliability and interchange demand.','Network constraints may limit potential.'),
 ('New cross-city connection','Model a hypothetical new rail or protected walking corridor as applicable.','Demand and origin-destination survey, service planning, access, geotechnical and flood assessment.','High capital/operating complexity, disruption and uncertain delivery.'),
 ('Phased interchange and compact growth','Co-ordinate development and access improvements with funded transport milestones.','Verify project status, catchment, walking network, infrastructure and policy.','Phasing risk, land constraints and potential displacement.')]}
def proposals(topic):
    return pd.DataFrame(OPTIONS.get(topic,OPTIONS['regeneration']),columns=['Concept','Rationale','Evidence needed / next step','Trade-offs'])
