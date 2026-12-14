"""Urban Intelligence & City Development — evidence-led research workbench."""
from pathlib import Path
from datetime import datetime,timezone
import io,html,json,math,re
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import folium
from folium.plugins import MarkerCluster
from cases import CITIES,CASES,TRANSPORT
from research import EVIDENCE,select_evidence
from engine import distance_m,street,compare_massing,transport,catchment,indicators,proposals
from sources import planning,derelict,osm_context,academic
from explanations import HELP,explain
from opportunities import scan

st.set_page_config(page_title='Urban Intelligence & City Development',layout='wide')
ROOT=Path(__file__).resolve().parent
st.markdown('<style>'+ (ROOT/'.streamlit'/'report.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
st.markdown('''<style>.hero{border:1px solid #263549;border-left:4px solid #4bd8ca;background:#10151e;border-radius:8px}.kicker{color:#4bd8ca;letter-spacing:2px}.stApp [data-testid="stMetric"]{background:#101923;border:1px solid #263549}</style><div class="hero"><div class="kicker">URBAN INTELLIGENCE / CITY DEVELOPMENT / V1.0</div><h1>Urban Intelligence &amp; City Development</h1><p>Spatial research · Planning pipeline · Street design · Infrastructure · Steven Amet</p></div>''',unsafe_allow_html=True)
st.caption('Evidence-led concept research • Ireland • no paid APIs • rule-based agent with traceable sources • not a statutory planning or engineering assessment')
st.caption('Hover over ? beside metrics and inputs, or table headings, for definitions and assumptions. On touchscreens tap the help icon.')
def guide_open():st.session_state['guide']=True
def guide_close():st.session_state['guide']=False
def load_case(name):
    city,lat,lon,topic,_=CASES[name]
    st.session_state.update(case=name,city=city,lat=float(lat),lon=float(lon),topic=topic,radius=750,guide=False,live=None,lookup_version=st.session_state.get('lookup_version',0)+1)
def reset_live():
    st.session_state['live']=None
if 'case' not in st.session_state:load_case(next(iter(CASES)))
if st.session_state.get('guide'):
    c1,c2=st.columns(2)
    c1.button('Return to urban platform',on_click=guide_close,use_container_width=True)
    c2.button('Load City Quay example',on_click=load_case,args=(next(iter(CASES)),),use_container_width=True)
    st.markdown('<span class="report-guide-marker" aria-hidden="true"></span>',unsafe_allow_html=True)
    st.markdown((ROOT/'docs'/'HOW_TO_USE.md').read_text(encoding='utf-8'))
    st.stop()
st.button('How to use me',key='open_guide',on_click=guide_open,use_container_width=True)
names=list(CASES)
for col,name in zip(st.columns(4),[names[0],names[1],names[6],names[7]]):
    col.button(name,key='case_'+name,on_click=load_case,args=(name,),use_container_width=True)
with st.sidebar:
    st.header('Research area')
    selected=st.selectbox('Research location',names,index=names.index(st.session_state['case']),key=f"case_select_{st.session_state['lookup_version']}",help=explain('Research location'))
    st.button('Load selected case',on_click=load_case,args=(selected,),use_container_width=True)
    with st.form('location'):
        city=st.selectbox('City',list(CITIES),index=list(CITIES).index(st.session_state.city),help=explain('City'))
        lat=st.number_input('Latitude',min_value=51.0,max_value=56.0,value=float(st.session_state.lat),step=.0001,format='%.5f',help=explain('Latitude'))
        lon=st.number_input('Longitude',min_value=-11.0,max_value=-5.0,value=float(st.session_state.lon),step=.0001,format='%.5f',help=explain('Longitude'))
        radius=st.slider('Study radius (m)',100,5000,int(st.session_state.radius),50,help=explain('Study radius (m)'))
        topic=st.selectbox('Research theme',['height','regeneration','street','path','rail'],index=['height','regeneration','street','path','rail'].index(st.session_state.topic),format_func=lambda x:{'height':'Height & density','regeneration':'Regeneration & reuse','street':'Street redesign','path':'Underground pedestrian links','rail':'Transport connectivity'}[x],help=explain('Research theme'))
        apply=st.form_submit_button('Apply study area',use_container_width=True)
    if apply:
        st.session_state.update(city=city,lat=lat,lon=lon,radius=radius,topic=topic,live=None)
        st.rerun()
    st.caption('For another street: choose the city policy, copy public-place coordinates from OpenStreetMap, apply. The planning table also supports street-name search within the returned area.')
    st.markdown('[OpenStreetMap coordinate lookup](https://www.openstreetmap.org/)')
    st.divider()
    st.header('Public data retrieval')
    days=st.selectbox('Planning lookback (days)',[30,90,180,365,730,1825,3650],index=3,help=explain('Planning lookback (days)'))
    date_mode=st.radio('Planning date basis',['Received','Decision'],horizontal=True,help=explain('Planning date basis'))
    cap=st.selectbox('Maximum planning records',[250,500,1000,2000],index=2,help=explain('Maximum planning records'))
    get_plan=st.checkbox('Retrieve planning register',True,help=explain('Retrieve planning register'))
    get_der=st.checkbox('Retrieve Dublin derelict register',st.session_state.city=='Dublin',disabled=st.session_state.city!='Dublin',help=explain('Retrieve Dublin derelict register'))
    get_osm=st.checkbox('Retrieve mapped context (OSM)',False,help=explain('Retrieve mapped context (OSM)'))
    run=st.button('Run live research',type='primary',use_container_width=True,help=explain('Run live research'))
    st.button('Clear retrieved data',on_click=reset_live,use_container_width=True)
    st.caption('No server-side research API calls until requested. Cached responses up to 30 minutes. Provider availability and data currency vary.')
city,lat,lon,radius,topic=(st.session_state[k] for k in ('city','lat','lon','radius','topic'))
case=st.session_state.case
case_exact=(city,lat,lon)==(CASES[case][0],CASES[case][1],CASES[case][2])
name=case if case_exact else f'{city} — custom study area'
brief=CASES[case][4] if case_exact else 'Explore the selected public study area using retrieved evidence and the chosen research theme.'
@st.cache_data(ttl=1800,show_spinner=False,max_entries=24)
def get_data(kind,lat,lon,radius,days,cap,date_mode):
    if kind=='Planning':return planning(lat,lon,radius,days,cap,date_mode)
    if kind=='Derelict':return derelict(lat,lon,radius)
    return osm_context(lat,lon,radius)
@st.cache_data(ttl=3600,show_spinner=False,max_entries=24)
def papers(query):return academic(query)
if run:
    pack={'frames':{},'meta':{},'errors':{},'requested':[],'query':{'city':city,'lat':lat,'lon':lon,'radius':radius,'days':days,'date_mode':date_mode,'limit':cap},'run_at':datetime.now(timezone.utc).isoformat(timespec='seconds')}
    jobs=[('Planning',get_plan),('Derelict',get_der and city=='Dublin'),('OSM',get_osm)]
    for kind,yes in jobs:
        if not yes:continue
        pack['requested'].append(kind)
        with st.spinner('Retrieving '+kind+' data from public provider…'):
            try:
                frame,meta=get_data(kind,lat,lon,radius,days,cap,date_mode)
                pack['frames'][kind]=frame;pack['meta'][kind]=meta
            except Exception as exc:
                pack['errors'][kind]=f'{type(exc).__name__}: {str(exc)[:240]}'
    st.session_state['live']=pack
live=st.session_state.get('live') or {'frames':{},'meta':{},'errors':{},'requested':[],'query':{}}
plan=live['frames'].get('Planning');der=live['frames'].get('Derelict');osm=live['frames'].get('OSM')
def metric(col,k,v):col.metric(k,v,help=explain(k))
def show(df,money=(),pct=(),height=None):
    if df is None:return
    cfg={str(k):st.column_config.Column(help=explain(str(k))) for k in df.columns}
    for k in ('Record link','Link','URL','Source URL'):
        if k in df.columns:cfg[k]=st.column_config.LinkColumn(help=explain(k))
    display=df.copy()
    for k in display.columns:
        if k in money:display[k]=pd.to_numeric(display[k],errors='coerce').map(lambda x:f'{x:,.1f}' if pd.notna(x) else '—')
        if k in pct:display[k]=pd.to_numeric(display[k],errors='coerce').map(lambda x:f'{x:.1%}' if pd.notna(x) else '—')
    kwargs={'height':height} if height is not None else {}
    st.dataframe(display,column_config=cfg,hide_index=True,use_container_width=True,**kwargs)
def esc(x):return html.escape(str(x),quote=True).replace(chr(96),'&#96;').replace(chr(36),'&#36;').replace(chr(92),'&#92;')
def render_map(center,radius,plan=None,der=None,osm=None,nodes=None,catch=None):
    m=folium.Map(location=center,zoom_start=14,tiles='OpenStreetMap',control_scale=True)
    folium.Circle(center,radius=radius,color='#16a79a',fill=False,tooltip='Study circle (straight-line)').add_to(m)
    folium.Marker(center,tooltip='Approximate research centre',icon=folium.Icon(color='blue',icon='info-sign')).add_to(m)
    if plan is not None and not plan.empty:
        group=MarkerCluster(name='Planning records').add_to(m)
        for r in plan.head(1000).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=4,color='#3468a8',fill=True,tooltip=esc(r['Reference']+' — '+r['Address'][:100]),popup=esc(r['Decision'][:180]+' | '+r['Description'][:350])).add_to(group)
    if der is not None and not der.empty:
        group=folium.FeatureGroup(name='Dublin register records').add_to(m)
        for r in der.head(500).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=6,color='#ad5732',fill=True,tooltip=esc(r['Address'] or r['Site reference'] or 'Register feature'),popup=esc(r['Register status'])).add_to(group)
    if osm is not None and not osm.empty:
        group=folium.FeatureGroup(name='Mapped amenities / transport').add_to(m)
        for r in osm[osm.Type!='Building levels'].head(700).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=4,color='#39845b',fill=True,tooltip=esc(r['Type']+' — '+r['Name'])).add_to(group)
    if nodes:
        group=folium.FeatureGroup(name='Hypothetical concept — not official route').add_to(m)
        folium.PolyLine([(x[1],x[2]) for x in nodes],color='#b95bcb',weight=4,dash_array='8 6',tooltip='Schematic only').add_to(group)
        for n,y,x in nodes:
            folium.Marker([y,x],tooltip=esc(n),icon=folium.Icon(color='purple')).add_to(group)
            if catch:folium.Circle([y,x],radius=catch,color='#b95bcb',fill=True,fill_opacity=.07,weight=1).add_to(group)
        m.fit_bounds([(x[1],x[2]) for x in nodes],padding=(20,20))
    else:
        dy=radius/111000;dx=radius/(111000*math.cos(math.radians(center[0])))
        m.fit_bounds([(center[0]-dy,center[1]-dx),(center[0]+dy,center[1]+dx)])
    folium.LayerControl(collapsed=False).add_to(m)
    components.html(m.get_root().render(),height=470,scrolling=False)
def evidence_card(e):
    with st.expander(f"[{e['id']}] {e['title']} — {e['type']}"):
        st.write(e['finding']);st.markdown('**Possible local application:** '+e['transfer']);st.markdown('**Limitations:** '+e['limit']);st.markdown(f"[Read source]({e['url']})")
st.subheader(name)
st.write(brief)
if not case_exact:st.caption('Custom study area; case-specific claims are not carried over.')
st.caption(f'{city} · {lat:.5f}, {lon:.5f} · radius {radius:,} m · theme {topic} · approximate study centre')
if live.get('query'):
    q=live['query'];st.caption(f"Last research request: {live['run_at']} UTC · {q['days']} days by {q['date_mode']} · candidate cap {q['limit']:,}. Changing sidebar query settings does not replace results until Run live research.")
else:st.info('Concept mode: curated evidence and adjustable scenarios are available immediately. Run live research to retrieve actual planning and mapped records. No synthetic planning data are shown.')
cols=st.columns(4)
metric(cols[0],'Planning applications',f'{len(plan):,}' if plan is not None else 'Not retrieved')
metric(cols[1],'Registered site records',f'{len(der):,}' if der is not None else 'Not retrieved')
metric(cols[2],'Study area km²',f'{catchment(radius):.2f}')
rail=osm[osm.Type=='Rail / tram'] if osm is not None else None
metric(cols[3],'Nearest mapped rail/tram',f'{rail["Distance m"].min():,.0f} m' if rail is not None and len(rail) else 'None returned' if rail is not None else 'Not retrieved')
tabs=st.tabs(['Opportunity report','Planning intelligence','Spatial map & dereliction','Street redesign','Height & housing','Transport & underground','International research','Export & methodology'])
query=''
evidence=select_evidence(city,topic,case=case if case_exact else '')
options=proposals(topic)
ind=indicators(plan,der,osm,live['meta'])
leads=scan(plan,der,osm)
status=[]
for kind in ['Planning','Derelict','OSM']:
    state='Retrieved' if kind in live['frames'] else 'Failed' if kind in live['errors'] else 'Not requested / unsupported'
    meta=live['meta'].get(kind,{})
    status.append({'Source':kind,'Status':state,'Returned records':len(live['frames'][kind]) if kind in live['frames'] else None,'Retrieved UTC':meta.get('retrieved',''),'Provider last edit / resource modified':meta.get('source_last_edit') or meta.get('resource_modified',''),'Possibly truncated':meta.get('possibly_truncated','Unknown'),'Detail':live['errors'].get(kind,meta.get('note','')),'Source URL':meta.get('source','')})
status=pd.DataFrame(status)
with tabs[0]:
    st.markdown('### Evidence → opportunities → alternatives → verification')
    st.write('The research agent combines the selected theme, local policy references, returned spatial indicators and relevant international precedents. The concepts below are hypotheses to investigate, not findings of dereliction or recommendations to grant planning permission.')
    show(ind)
    st.markdown('### Record-linked opportunity watch')
    if leads.empty:st.info('No record-linked leads available from the retrieved sources. The conceptual options remain available; this is not evidence of no opportunities.')
    else:
        show(leads,height=350)
        idx=st.selectbox('Inspect a research lead',list(leads.index),format_func=lambda i:f"{leads.loc[i,'Research lead']} | {leads.loc[i,'Location / reference'][:90]}",help=explain('Research lead'))
        lead=leads.loc[idx]
        st.markdown('**Observed evidence:** '+lead['Observed evidence'])
        st.markdown('**Possible intervention:** '+lead['Possible intervention'])
        st.markdown('**Verification:** '+lead['Checks before proceeding'])
        st.markdown(f"[Source]({lead['Source']})")
    st.caption('Rule-based screening of up to 25 register and 25 planning leads plus nearest mapped transit. Not an exhaustive inventory, ranking or verified feasibility finding.')
    st.markdown('### Three development pathways')
    for i,r in options.iterrows():
        with st.expander(f"{i+1:02d} | {r['Concept']}",expanded=True):
            st.markdown('**What could be done:** '+r['Rationale'])
            st.markdown('**Research and next steps:** '+r['Evidence needed / next step'])
            st.markdown('**Trade-offs:** '+r['Trade-offs'])
            st.markdown('**Relevant evidence:** '+', '.join(f"[{e['id']}]({e['url']})" for e in evidence))
    st.markdown('### Evidence gaps and safeguards')
    for msg in ['Verify exact parcels, current ownership/occupancy and legal register status before labelling a property derelict or vacant.','Check adopted zoning, statutory designations, protected structures, conservation areas and relevant variations with the planning authority.','Survey existing widths/heights, utilities, flood risk, archaeological sensitivity, access and emergency servicing; none is inferred from proximity alone.','Compare baseline and alternative options using measured footfall, traffic, housing mix, viability, environmental effects and stakeholder feedback.','Do not count applications as completed homes or official projects as funded/operating services.']:
        st.markdown('- '+msg)
    st.markdown('### Evidence behind this report')
    for e in evidence:evidence_card(e)
    st.markdown('### Data coverage')
    show(status)
with tabs[1]:
    st.markdown('### Planning application and decision watch')
    st.markdown(f"[National planning data catalogue](https://data.gov.ie/dataset/national-planning-applications) · [Local planning register]({CITIES[city]['register']})")
    if plan is None:
        st.info('No planning records retrieved. Select planning in the sidebar and run research. A source failure is not a zero-record result.')
    else:
        if live['meta']['Planning'].get('possibly_truncated'):st.warning('Candidate query reached its record cap or provider transfer limit. Narrow the date window or area before interpreting counts.')
        if plan.empty:st.info('The provider returned no mapped records inside this query circle and date window. This does not establish that no planning applications exist.')
        search=st.text_input('Address / description filter',help=explain('Address / description filter'),placeholder='e.g. City Quay, Parnell Street')
        themes=st.multiselect('Planning theme',sorted(plan.Theme.unique()),help=explain('Planning theme'))
        minstorey=st.slider('Minimum storeys mentioned',0,30,0,help=explain('Minimum storeys mentioned'))
        visible=plan.copy()
        if search:visible=visible[visible.Address.str.contains(search,case=False,regex=False,na=False)|visible.Description.str.contains(search,case=False,regex=False,na=False)]
        if themes:visible=visible[visible.Theme.isin(themes)]
        if minstorey:visible=visible[pd.to_numeric(visible['Storeys mentioned'],errors='coerce')>=minstorey]
        st.caption(f'{len(visible):,} matching records out of {len(plan):,} retrieved. Raw status and appeal fields are preserved.')
        if not visible.empty:
            c1,c2=st.columns(2)
            with c1:st.markdown('#### Application themes');st.bar_chart(visible.Theme.value_counts())
            with c2:st.markdown('#### Reported council decisions');st.bar_chart(visible.Decision.replace('','Not supplied').value_counts())
        show(visible.drop(columns=['lat','lon']),height=440)
        if not visible.empty:
            idx=st.selectbox('Inspect source record',list(visible.index),format_func=lambda i:f"{visible.loc[i,'Reference']} | {visible.loc[i,'Address'][:80]}",help=explain('Reference'))
            row=visible.loc[idx]
            st.write(row.Description)
            st.write(f"Council decision: {row.Decision or 'Not supplied'}; appeal decision: {row['Appeal decision'] or 'Not supplied'}; grant date: {row['Grant date'] or 'Not supplied'}. Verify current authoritative status.")
            if row['Record link']:st.markdown(f"[Open official record]({row['Record link']})")
        st.caption('Storey mentions and themes are text heuristics. Residential-unit field may be missing, revised or not net additional. No summation of a planning pipeline into delivered housing is made.')
with tabs[2]:
    st.markdown('### Spatial evidence map')
    render_map((lat,lon),radius,plan,der,osm)
    st.caption('Blue: planning records; orange: Dublin register features; green: selected OSM features. Map caps display at 1,000 planning, 500 derelict and 700 amenities; tables retain retrieved rows. © OpenStreetMap contributors.')
    st.markdown('### Registered site research')
    if city!='Dublin':st.info('The automated derelict-register connector currently covers Dublin City only. Use the local authority register for Cork/Limerick; no absence or zero count is assumed.')
    elif der is None:st.info('Dublin register not retrieved; use Run live research.')
    else:
        show(der.drop(columns=['lat','lon']))
        if not der.empty:
            r=st.selectbox('Inspect register feature',list(der.index),format_func=lambda i:f"{der.loc[i,'Site reference']} | {der.loc[i,'Address'][:80]}",help=explain('Site reference'))
            st.write('Potential next step: check the latest register entry, site boundaries, occupancy, heritage designation and ownership through the official register before exploring reuse or redevelopment.')
        st.markdown('[Dublin official derelict register](https://www.dublincity.ie/planning-and-land-use/active-land-management/derelict-sites-register)')
    st.markdown('### Mapped amenities and existing-height context')
    if osm is None:st.info('Optional mapped context has not been retrieved.')
    else:
        show(ind)
        if not osm.empty:
            st.bar_chart(osm.Type.value_counts())
            show(osm.drop(columns=['lat','lon']),height=320)
        st.caption('Only volunteered numeric building-level tags are available, not comprehensive height measurements. Amenity counts do not measure service quality or capacity. A network walking-time analysis requires a routable network.')
with tabs[3]:
    st.markdown('### Interactive street space allocation')
    st.write('Test a reversible public-realm concept, then compare it with a measured baseline. The inputs below are assumptions, not a survey of this street.')
    c1,c2,c3=st.columns(3)
    width=c1.number_input('Street width (m)',6.0,60.0,20.0,.5,help=explain('Street width (m)'))
    foot=c2.slider('Footway each side (m)',0.0,8.0,2.5,.25,help=explain('Footway each side (m)'))
    cycle=c3.slider('Cycle lane each side (m)',0.0,4.0,1.75,.25,help=explain('Cycle lane each side (m)'))
    c1,c2,c3=st.columns(3)
    green=c1.slider('Planting each side (m)',0.0,4.0,1.0,.25,help=explain('Planting each side (m)'))
    loading=c2.slider('Loading / parking total (m)',0.0,12.0,0.0,.5,help=explain('Loading / parking total (m)'))
    bus=c3.slider('Reserved transit total (m)',0.0,12.0,0.0,.5,help=explain('Reserved transit total (m)'))
    street_result,street_table=street(width,foot,cycle,green,loading,bus)
    a,b,c=st.columns(3)
    metric(a,'Remaining roadway m',f"{street_result['Remaining roadway m']:.2f} m")
    metric(b,'Walking cycling greening share',f"{street_result['Walking cycling greening share']:.1%}")
    metric(c,'Footway share',f"{street_result['Footway share']:.1%}")
    if not street_result['Fits width']:st.error('Allocated spaces exceed the assumed total width. Reduce allocations; the concept cannot fit.')
    else:
        segments=[('Footway',foot,'#9b9b95'),('Planting',green,'#4e9b71'),('Cycle',cycle,'#419e9c'),('Loading',loading,'#b49a67'),('Transit',bus,'#8e83ac'),('General road',max(0,street_result['Remaining roadway m']),'#596777'),('Cycle',cycle,'#419e9c'),('Planting',green,'#4e9b71'),('Footway',foot,'#9b9b95')]
        pos=0;rects=[]
        for label,w,color in segments:
            if w<=0:continue
            px=pos/width*860;sw=w/width*860
            rects.append(f'<g><title>{label}: {w:.2f} m</title><rect x="{px:.2f}" y="22" width="{sw:.2f}" height="55" fill="{color}" stroke="#111923"/><text x="{px+sw/2:.2f}" y="53" fill="white" text-anchor="middle" font-size="12">{label if sw>72 else ""}</text><text x="{px+sw/2:.2f}" y="98" fill="#dbe9f5" text-anchor="middle" font-size="11">{w:.2f}</text></g>')
            pos+=w
        st.markdown('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 110" width="100%" role="img" aria-label="Conceptual street cross-section">'+''.join(rects)+'</svg>',unsafe_allow_html=True)
        st.caption('Diagram is a width budget, not an engineered cross-section. Reserved/loading positions are illustrative.')
    show(street_table,money=['Width m'])
    st.markdown('#### Implementation and monitoring')
    st.write('Survey kerbs and effective walking width, junctions, accessibility, bus/tram swept paths, utilities, loading, emergency access and drainage. Trial a reversible design with public consultation; compare pedestrian counts, vehicle diversion, bus delays, safety, trade and maintenance before permanent changes.')
    evidence_card({'id':'GSDG',**EVIDENCE['GSDG']});evidence_card({'id':'BAR',**EVIDENCE['BAR']})
with tabs[4]:
    st.markdown('### Building-height, density and housing capacity scenarios')
    st.write('Compare adaptive reuse / context-led infill, compact blocks and taller massing. Inputs are conceptual and are not site dimensions or approved building heights.')
    c1,c2,c3=st.columns(3)
    site=c1.number_input('Site area (m²)',100.0,100000.0,2500.0,100.0,help=explain('Site area (m²)'))
    coverage=c2.slider('Building footprint (%)',10,95,55,5,help=explain('Building footprint (%)'))/100
    res=c3.slider('Residential share (%)',0,100,70,5,help=explain('Residential share (%)'))/100
    c1,c2,c3=st.columns(3)
    eff=c1.slider('Net efficiency (%)',40,95,75,5,help=explain('Net efficiency (%)'))/100
    unit=c2.number_input('Average home size (m²)',30.0,200.0,75.0,5.0,help=explain('Average home size (m²)'))
    fh=c3.number_input('Floor-to-floor height (m)',2.5,6.0,3.2,.1,help=explain('Floor-to-floor height (m)'))
    c1,c2=st.columns(2)
    open_space=c1.slider('Open space target (%)',0,80,20,5,help=explain('Open space target (%)'))/100
    sun=c2.slider('Solar elevation (°)',5,80,25,5,help=explain('Solar elevation (°)'))
    floors=st.multiselect('Storey options',list(range(1,41)),default=[4,8,14,24] if case_exact and case.startswith('City Quay') else [4,6,10,16],help=explain('Storey options'))
    mass=compare_massing(site,coverage,res,eff,unit,fh,open_space,sun,floors)
    if mass.empty:st.info('Select at least one height option.')
    else:
        show(mass,money=['Footprint m²','Gross floor area m²','Floor area ratio','Residential net m²','Homes per ha','Height m','Unbuilt ground m²','Target open space m²','Illustrative shadow m'])
        c1,c2=st.columns(2)
        with c1:st.markdown('#### Illustrative housing yield');st.bar_chart(mass.set_index('Option')['Illustrative homes'])
        with c2:st.markdown('#### Height and simple shadow length');st.bar_chart(mass.set_index('Option')[['Height m','Illustrative shadow m']])
    st.warning('No planning score or entitlement. Compare character, views, heritage, wind, daylight, floorplate, fire access, infrastructure and public benefit with actual surveys. A ground-area screen is not usable-open-space or policy compliance.')
    if case_exact and case.startswith('City Quay'):
        st.markdown('#### Former City Arts Centre — documented context')
        evidence_card({'id':'ART24',**EVIDENCE['ART24']});evidence_card({'id':'ART14',**EVIDENCE['ART14']})
    evidence_card({'id':CITIES[city]['policy'],**EVIDENCE[CITIES[city]['policy']]})
with tabs[5]:
    st.markdown('### Transport connectivity & underground space')
    choices=TRANSPORT[city]
    route=st.selectbox('Transport concept',list(choices),help=explain('Transport concept'))
    concept=choices[route];nodes=concept['nodes'];walking=concept['kind']=='Walk'
    st.info(concept['note'])
    c1,c2,c3=st.columns(3)
    speed=c1.number_input('Moving speed (km/h)',1.0,120.0,4.5 if walking else 45.0,.5,key='speed_'+route,help=explain('Moving speed (km/h)'))
    detour=c2.slider('Route distance multiplier',1.0,2.0,1.25,.05,key='detour_'+route,help=explain('Route distance multiplier'))
    headway=c3.number_input('Service headway (min)',0.0,60.0,0.0 if walking else 6.0,.5,key='headway_'+route,help=explain('Service headway (min)'),disabled=walking)
    c1,c2,c3=st.columns(3)
    dwell=c1.number_input('Intermediate dwell (min)',0.0,10.0,0.0 if walking else .75,.25,key='dwell_'+route,help=explain('Intermediate dwell (min)'),disabled=walking)
    access=c2.number_input('Access / egress (min)',0.0,60.0,3.0 if walking else 8.0,.5,key='access_'+route,help=explain('Access / egress (min)'))
    baseline=c3.number_input('Baseline journey (min)',0.0,180.0,35.0 if walking else 45.0,1.0,key='baseline_'+route,help=explain('Baseline journey (min)'))
    cr=st.slider('Catchment radius (m)',200,1500,800,50,help=explain('Catchment radius (m)'))
    tr,edges=transport(nodes,speed,0.0 if walking else headway,0.0 if walking else dwell,detour,access,baseline,concept['kind'])
    c1,c2,c3,c4=st.columns(4)
    metric(c1,'Concept length km',f"{tr['Concept length km']:.2f} km")
    metric(c2,'Concept journey minutes',f"{tr['Concept journey minutes']:.1f} min")
    metric(c3,'Illustrative saving minutes',f"{tr['Illustrative saving minutes']:+.1f} min")
    metric(c4,'Single catchment km²',f"{catchment(cr):.2f} km²")
    render_map((lat,lon),radius,nodes=nodes,catch=cr)
    show(edges,money=['Straight line km','Assumed route km','Moving minutes'])
    show(pd.DataFrame([(k,v) for k,v in tr.items()],columns=['Indicator','Value']))
    st.markdown('#### Feasibility research required')
    st.write('Test the concept against upgrades to existing infrastructure and at-grade routes. Obtain origin–destination demand, capacity, realistic timetables, interchange and accessible egress, utility/archaeology/geotechnical surveys, flood risk, ventilation, fire safety, property rights, maintenance and whole-life cost. Underground walking links should complement active street frontages; a new rail line is not automatically preferable to frequency or interchange upgrades.')
    st.caption('No measured time savings or population served. Catchments are circles, not walking-network polygons, and must not be summed because they overlap.')
    evidence_card({'id':concept['source'],**EVIDENCE[concept['source']]})
    if concept['kind']=='Rail':evidence_card({'id':'TFL',**EVIDENCE['TFL']})
with tabs[6]:
    st.markdown('### Research library and international precedent')
    query=st.text_input('Research keywords',placeholder='e.g. underground pedestrian connectivity, urban regeneration',help=explain('Research keywords'))
    evidence=select_evidence(city,topic,query,case if case_exact else '')
    for e in evidence:evidence_card(e)
    if st.checkbox('Show complete curated reference library',help='Expand the evidence collection beyond the selected theme.'):
        for k,e in EVIDENCE.items():evidence_card({'id':k,**e})
    st.markdown('### Discover additional academic research')
    aq=st.text_input('Academic search',value='urban regeneration public space transport accessibility',help=explain('Academic search'))
    if st.button('Search Crossref academic metadata',use_container_width=True):
        try:st.session_state['academic_results']=papers(aq);st.session_state['academic_query']=aq
        except Exception as ex:st.warning('Academic provider unavailable: '+str(ex)[:180])
    if 'academic_results' in st.session_state:
        st.caption('Metadata results for: '+st.session_state.get('academic_query',''))
        show(st.session_state['academic_results'])
    st.caption('Crossref retrieves bibliographic metadata, not article findings. Open and evaluate the full paper before citing a conclusion. Curated source summaries distinguish empirical studies from municipal descriptions and policy.')
with tabs[7]:
    st.markdown('### Export research dossier')
    st.write('The dossier combines the active study area, data provenance, research hypotheses, scenario assumptions, constraints and citations. It does not assert planning feasibility or make unverified vacancy/height claims.')
    srcs=pd.DataFrame(evidence)
    assumptions=pd.DataFrame([('City',city),('Research centre',name),('Latitude',lat),('Longitude',lon),('Study radius m',radius),('Research theme',topic),('Street width',width),('Footway each side',foot),('Cycle each side',cycle),('Planting each side',green),('Loading total',loading),('Reserved transit total',bus),('Site area',site),('Footprint share',coverage),('Residential share',res),('Net efficiency',eff),('Average home size',unit),('Floor height',fh),('Open space target',open_space),('Sun elevation',sun),('Storeys',str(floors)),('Transport concept',route),('Moving speed',speed),('Detour factor',detour),('Headway',headway),('Dwell',dwell),('Access / egress',access),('Baseline',baseline),('Catchment radius',cr),('Live query',str(live.get('query',{})))],columns=['Assumption','Value'])
    def mdtable(df):
        # No optional tabulate dependency; escape pipes and newlines.
        def clean(v):return str(v).replace('|','\\|').replace('\n',' ').replace('\r',' ')
        cols=list(df.columns)
        return '\n'.join(['| '+' | '.join(map(clean,cols))+' |','| '+' | '.join(['---']*len(cols))+' |']+['| '+' | '.join(clean(v) for v in row)+' |' for row in df.itertuples(index=False,name=None)])
    report=['# Urban development research dossier',name,'Independent preliminary concept research — not a statutory planning, engineering or investment assessment.',brief,'## Source coverage',mdtable(status),'## Spatial indicators',mdtable(ind),'## Record-linked opportunity watch',mdtable(leads) if not leads.empty else 'No record-linked leads retrieved.','## Concepts and trade-offs',mdtable(options),'## Street cross-section assumptions',mdtable(street_table),'Width budget fits: '+str(street_result['Fits width']),'## Illustrative massing',mdtable(mass) if not mass.empty else 'No height options selected.','## Transport concept',route,concept['note'],mdtable(pd.DataFrame(tr.items(),columns=['Indicator','Value'])),'## Assumptions',mdtable(assumptions),'## Evidence and transferability']
    for e in evidence:report.extend([f"### [{e['id']}] {e['title']}",e['finding'],e['transfer'],'Limitations: '+e['limit'],e['url']])
    report.extend(['## Verification required','Verify statutory zoning, legal status, parcel boundaries, heritage, occupancy, actual heights/widths, accessibility, traffic, infrastructure, utilities, flood/geotechnical risk, archaeology, community impacts and whole-life costs. No planning approval probability, actual journey-time saving, housing delivery or economic return is inferred.'])
    st.download_button('Download Markdown research report','\n\n'.join(report),'urban_research_dossier.md','text/markdown',use_container_width=True)
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
        sheets={'Assumptions':assumptions,'Source coverage':status,'Spatial indicators':ind,'Concept options':options,'Opportunity watch':leads,'Street widths':street_table,'Massing options':mass,'Transport links':edges,'Transport summary':pd.DataFrame(tr.items(),columns=['Indicator','Value']),'Evidence':srcs,'Metric guide':pd.DataFrame(HELP.items(),columns=['Field','Explanation'])}
        for k,v in [('Planning records',plan),('Dublin register',der),('OSM context',osm)]:
            if v is not None:sheets[k]=v
        for k,df in sheets.items():
            df.to_excel(w,sheet_name=k,index=False);ws=w.sheets[k];ws.freeze_panes(1,0);ws.set_column(0,max(0,len(df.columns)-1),23)
            if k in ('Evidence','Concept options','Metric guide'):ws.set_column(1,max(1,len(df.columns)-1),65,w.book.add_format({'text_wrap':True,'valign':'top'}))
    st.download_button('Download Excel research pack',buf.getvalue(),'urban_research_pack.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)
    st.markdown('### Definitions and source methodology')
    for label,definition in HELP.items():
        with st.expander(label):st.write(definition)
    st.markdown('[Full user guide](https://github.com/StevenAmet/urban-intelligence-ai-platform/blob/main/docs/HOW_TO_USE.md)')
,'&#36;').replace(chr(92),'&#92;')
def render_map(center,radius,plan=None,der=None,osm=None,nodes=None,catch=None):
    m=folium.Map(location=center,zoom_start=14,tiles='OpenStreetMap',control_scale=True)
    folium.Circle(center,radius=radius,color='#16a79a',fill=False,tooltip='Study circle (straight-line)').add_to(m)
    folium.Marker(center,tooltip='Approximate research centre',icon=folium.Icon(color='blue',icon='info-sign')).add_to(m)
    if plan is not None and not plan.empty:
        group=MarkerCluster(name='Planning records').add_to(m)
        for r in plan.head(1000).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=4,color='#3468a8',fill=True,tooltip=esc(r['Reference']+' — '+r['Address'][:100]),popup=esc(r['Decision'][:180]+' | '+r['Description'][:350])).add_to(group)
    if der is not None and not der.empty:
        group=folium.FeatureGroup(name='Dublin register records').add_to(m)
        for r in der.head(500).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=6,color='#ad5732',fill=True,tooltip=esc(r['Address'] or r['Site reference'] or 'Register feature'),popup=esc(r['Register status'])).add_to(group)
    if osm is not None and not osm.empty:
        group=folium.FeatureGroup(name='Mapped amenities / transport').add_to(m)
        for r in osm[osm.Type!='Building levels'].head(700).to_dict('records'):
            folium.CircleMarker([r['lat'],r['lon']],radius=4,color='#39845b',fill=True,tooltip=esc(r['Type']+' — '+r['Name'])).add_to(group)
    if nodes:
        group=folium.FeatureGroup(name='Hypothetical concept — not official route').add_to(m)
        folium.PolyLine([(x[1],x[2]) for x in nodes],color='#b95bcb',weight=4,dash_array='8 6',tooltip='Schematic only').add_to(group)
        for n,y,x in nodes:
            folium.Marker([y,x],tooltip=esc(n),icon=folium.Icon(color='purple')).add_to(group)
            if catch:folium.Circle([y,x],radius=catch,color='#b95bcb',fill=True,fill_opacity=.07,weight=1).add_to(group)
        m.fit_bounds([(x[1],x[2]) for x in nodes],padding=(20,20))
    else:
        dy=radius/111000;dx=radius/(111000*math.cos(math.radians(center[0])))
        m.fit_bounds([(center[0]-dy,center[1]-dx),(center[0]+dy,center[1]+dx)])
    folium.LayerControl(collapsed=False).add_to(m)
    components.html(m.get_root().render(),height=470,scrolling=False)
def evidence_card(e):
    with st.expander(f"[{e['id']}] {e['title']} — {e['type']}"):
        st.write(e['finding']);st.markdown('**Possible local application:** '+e['transfer']);st.markdown('**Limitations:** '+e['limit']);st.markdown(f"[Read source]({e['url']})")
st.subheader(name)
st.write(brief)
if not case_exact:st.caption('Custom study area; case-specific claims are not carried over.')
st.caption(f'{city} · {lat:.5f}, {lon:.5f} · radius {radius:,} m · theme {topic} · approximate study centre')
if live.get('query'):
    q=live['query'];st.caption(f"Last research request: {live['run_at']} UTC · {q['days']} days by {q['date_mode']} · candidate cap {q['limit']:,}. Changing sidebar query settings does not replace results until Run live research.")
else:st.info('Concept mode: curated evidence and adjustable scenarios are available immediately. Run live research to retrieve actual planning and mapped records. No synthetic planning data are shown.')
cols=st.columns(4)
metric(cols[0],'Planning applications',f'{len(plan):,}' if plan is not None else 'Not retrieved')
metric(cols[1],'Registered site records',f'{len(der):,}' if der is not None else 'Not retrieved')
metric(cols[2],'Study area km²',f'{catchment(radius):.2f}')
rail=osm[osm.Type=='Rail / tram'] if osm is not None else None
metric(cols[3],'Nearest mapped rail/tram',f'{rail["Distance m"].min():,.0f} m' if rail is not None and len(rail) else 'None returned' if rail is not None else 'Not retrieved')
tabs=st.tabs(['Opportunity report','Planning intelligence','Spatial map & dereliction','Street redesign','Height & housing','Transport & underground','International research','Export & methodology'])
query=''
evidence=select_evidence(city,topic,case=case if case_exact else '')
options=proposals(topic)
ind=indicators(plan,der,osm,live['meta'])
status=[]
for kind in ['Planning','Derelict','OSM']:
    state='Retrieved' if kind in live['frames'] else 'Failed' if kind in live['errors'] else 'Not requested / unsupported'
    meta=live['meta'].get(kind,{})
    status.append({'Source':kind,'Status':state,'Returned records':len(live['frames'][kind]) if kind in live['frames'] else None,'Retrieved UTC':meta.get('retrieved',''),'Provider last edit / resource modified':meta.get('source_last_edit') or meta.get('resource_modified',''),'Possibly truncated':meta.get('possibly_truncated','Unknown'),'Detail':live['errors'].get(kind,meta.get('note','')),'Source URL':meta.get('source','')})
status=pd.DataFrame(status)
with tabs[0]:
    st.markdown('### Evidence → opportunities → alternatives → verification')
    st.write('The research agent combines the selected theme, local policy references, returned spatial indicators and relevant international precedents. The concepts below are hypotheses to investigate, not findings of dereliction or recommendations to grant planning permission.')
    show(ind)
    st.markdown('### Three development pathways')
    for i,r in options.iterrows():
        with st.expander(f"{i+1:02d} | {r['Concept']}",expanded=True):
            st.markdown('**What could be done:** '+r['Rationale'])
            st.markdown('**Research and next steps:** '+r['Evidence needed / next step'])
            st.markdown('**Trade-offs:** '+r['Trade-offs'])
            st.markdown('**Relevant evidence:** '+', '.join(f"[{e['id']}]({e['url']})" for e in evidence))
    st.markdown('### Evidence gaps and safeguards')
    for msg in ['Verify exact parcels, current ownership/occupancy and legal register status before labelling a property derelict or vacant.','Check adopted zoning, statutory designations, protected structures, conservation areas and relevant variations with the planning authority.','Survey existing widths/heights, utilities, flood risk, archaeological sensitivity, access and emergency servicing; none is inferred from proximity alone.','Compare baseline and alternative options using measured footfall, traffic, housing mix, viability, environmental effects and stakeholder feedback.','Do not count applications as completed homes or official projects as funded/operating services.']:
        st.markdown('- '+msg)
    st.markdown('### Evidence behind this report')
    for e in evidence:evidence_card(e)
    st.markdown('### Data coverage')
    show(status)
with tabs[1]:
    st.markdown('### Planning application and decision watch')
    st.markdown(f"[National planning data catalogue](https://data.gov.ie/dataset/national-planning-applications) · [Local planning register]({CITIES[city]['register']})")
    if plan is None:
        st.info('No planning records retrieved. Select planning in the sidebar and run research. A source failure is not a zero-record result.')
    else:
        if live['meta']['Planning'].get('possibly_truncated'):st.warning('Candidate query reached its record cap or provider transfer limit. Narrow the date window or area before interpreting counts.')
        if plan.empty:st.info('The provider returned no mapped records inside this query circle and date window. This does not establish that no planning applications exist.')
        search=st.text_input('Address / description filter',help=explain('Address / description filter'),placeholder='e.g. City Quay, Parnell Street')
        themes=st.multiselect('Planning theme',sorted(plan.Theme.unique()),help=explain('Planning theme'))
        minstorey=st.slider('Minimum storeys mentioned',0,30,0,help=explain('Minimum storeys mentioned'))
        visible=plan.copy()
        if search:visible=visible[visible.Address.str.contains(search,case=False,regex=False,na=False)|visible.Description.str.contains(search,case=False,regex=False,na=False)]
        if themes:visible=visible[visible.Theme.isin(themes)]
        if minstorey:visible=visible[pd.to_numeric(visible['Storeys mentioned'],errors='coerce')>=minstorey]
        st.caption(f'{len(visible):,} matching records out of {len(plan):,} retrieved. Raw status and appeal fields are preserved.')
        if not visible.empty:
            c1,c2=st.columns(2)
            with c1:st.markdown('#### Application themes');st.bar_chart(visible.Theme.value_counts())
            with c2:st.markdown('#### Reported council decisions');st.bar_chart(visible.Decision.replace('','Not supplied').value_counts())
        show(visible.drop(columns=['lat','lon']),height=440)
        if not visible.empty:
            idx=st.selectbox('Inspect source record',list(visible.index),format_func=lambda i:f"{visible.loc[i,'Reference']} | {visible.loc[i,'Address'][:80]}",help=explain('Reference'))
            row=visible.loc[idx]
            st.write(row.Description)
            st.write(f"Council decision: {row.Decision or 'Not supplied'}; appeal decision: {row['Appeal decision'] or 'Not supplied'}; grant date: {row['Grant date'] or 'Not supplied'}. Verify current authoritative status.")
            if row['Record link']:st.markdown(f"[Open official record]({row['Record link']})")
        st.caption('Storey mentions and themes are text heuristics. Residential-unit field may be missing, revised or not net additional. No summation of a planning pipeline into delivered housing is made.')
with tabs[2]:
    st.markdown('### Spatial evidence map')
    render_map((lat,lon),radius,plan,der,osm)
    st.caption('Blue: planning records; orange: Dublin register features; green: selected OSM features. Map caps display at 1,000 planning, 500 derelict and 700 amenities; tables retain retrieved rows. © OpenStreetMap contributors.')
    st.markdown('### Registered site research')
    if city!='Dublin':st.info('The automated derelict-register connector currently covers Dublin City only. Use the local authority register for Cork/Limerick; no absence or zero count is assumed.')
    elif der is None:st.info('Dublin register not retrieved; use Run live research.')
    else:
        show(der.drop(columns=['lat','lon']))
        if not der.empty:
            r=st.selectbox('Inspect register feature',list(der.index),format_func=lambda i:f"{der.loc[i,'Site reference']} | {der.loc[i,'Address'][:80]}",help=explain('Site reference'))
            st.write('Potential next step: check the latest register entry, site boundaries, occupancy, heritage designation and ownership through the official register before exploring reuse or redevelopment.')
        st.markdown('[Dublin official derelict register](https://www.dublincity.ie/planning-and-land-use/active-land-management/derelict-sites-register)')
    st.markdown('### Mapped amenities and existing-height context')
    if osm is None:st.info('Optional mapped context has not been retrieved.')
    else:
        show(ind)
        if not osm.empty:
            st.bar_chart(osm.Type.value_counts())
            show(osm.drop(columns=['lat','lon']),height=320)
        st.caption('Only volunteered numeric building-level tags are available, not comprehensive height measurements. Amenity counts do not measure service quality or capacity. A network walking-time analysis requires a routable network.')
with tabs[3]:
    st.markdown('### Interactive street space allocation')
    st.write('Test a reversible public-realm concept, then compare it with a measured baseline. The inputs below are assumptions, not a survey of this street.')
    c1,c2,c3=st.columns(3)
    width=c1.number_input('Street width (m)',6.0,60.0,20.0,.5,help=explain('Street width (m)'))
    foot=c2.slider('Footway each side (m)',0.0,8.0,2.5,.25,help=explain('Footway each side (m)'))
    cycle=c3.slider('Cycle lane each side (m)',0.0,4.0,1.75,.25,help=explain('Cycle lane each side (m)'))
    c1,c2,c3=st.columns(3)
    green=c1.slider('Planting each side (m)',0.0,4.0,1.0,.25,help=explain('Planting each side (m)'))
    loading=c2.slider('Loading / parking total (m)',0.0,12.0,0.0,.5,help=explain('Loading / parking total (m)'))
    bus=c3.slider('Reserved transit total (m)',0.0,12.0,0.0,.5,help=explain('Reserved transit total (m)'))
    street_result,street_table=street(width,foot,cycle,green,loading,bus)
    a,b,c=st.columns(3)
    metric(a,'Remaining roadway m',f"{street_result['Remaining roadway m']:.2f} m")
    metric(b,'Walking cycling greening share',f"{street_result['Walking cycling greening share']:.1%}")
    metric(c,'Footway share',f"{street_result['Footway share']:.1%}")
    if not street_result['Fits width']:st.error('Allocated spaces exceed the assumed total width. Reduce allocations; the concept cannot fit.')
    else:
        segments=[('Footway',foot,'#9b9b95'),('Planting',green,'#4e9b71'),('Cycle',cycle,'#419e9c'),('Loading',loading,'#b49a67'),('Transit',bus,'#8e83ac'),('General road',max(0,street_result['Remaining roadway m']),'#596777'),('Cycle',cycle,'#419e9c'),('Planting',green,'#4e9b71'),('Footway',foot,'#9b9b95')]
        pos=0;rects=[]
        for label,w,color in segments:
            if w<=0:continue
            px=pos/width*860;sw=w/width*860
            rects.append(f'<g><title>{label}: {w:.2f} m</title><rect x="{px:.2f}" y="22" width="{sw:.2f}" height="55" fill="{color}" stroke="#111923"/><text x="{px+sw/2:.2f}" y="53" fill="white" text-anchor="middle" font-size="12">{label if sw>72 else ""}</text><text x="{px+sw/2:.2f}" y="98" fill="#dbe9f5" text-anchor="middle" font-size="11">{w:.2f}</text></g>')
            pos+=w
        st.markdown('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 110" width="100%" role="img" aria-label="Conceptual street cross-section">'+''.join(rects)+'</svg>',unsafe_allow_html=True)
        st.caption('Diagram is a width budget, not an engineered cross-section. Reserved/loading positions are illustrative.')
    show(street_table,money=['Width m'])
    st.markdown('#### Implementation and monitoring')
    st.write('Survey kerbs and effective walking width, junctions, accessibility, bus/tram swept paths, utilities, loading, emergency access and drainage. Trial a reversible design with public consultation; compare pedestrian counts, vehicle diversion, bus delays, safety, trade and maintenance before permanent changes.')
    evidence_card({'id':'GSDG',**EVIDENCE['GSDG']});evidence_card({'id':'BAR',**EVIDENCE['BAR']})
with tabs[4]:
    st.markdown('### Building-height, density and housing capacity scenarios')
    st.write('Compare adaptive reuse / context-led infill, compact blocks and taller massing. Inputs are conceptual and are not site dimensions or approved building heights.')
    c1,c2,c3=st.columns(3)
    site=c1.number_input('Site area (m²)',100.0,100000.0,2500.0,100.0,help=explain('Site area (m²)'))
    coverage=c2.slider('Building footprint (%)',10,95,55,5,help=explain('Building footprint (%)'))/100
    res=c3.slider('Residential share (%)',0,100,70,5,help=explain('Residential share (%)'))/100
    c1,c2,c3=st.columns(3)
    eff=c1.slider('Net efficiency (%)',40,95,75,5,help=explain('Net efficiency (%)'))/100
    unit=c2.number_input('Average home size (m²)',30.0,200.0,75.0,5.0,help=explain('Average home size (m²)'))
    fh=c3.number_input('Floor-to-floor height (m)',2.5,6.0,3.2,.1,help=explain('Floor-to-floor height (m)'))
    c1,c2=st.columns(2)
    open_space=c1.slider('Open space target (%)',0,80,20,5,help=explain('Open space target (%)'))/100
    sun=c2.slider('Solar elevation (°)',5,80,25,5,help=explain('Solar elevation (°)'))
    floors=st.multiselect('Storey options',list(range(1,41)),default=[4,8,14,24] if case_exact and case.startswith('City Quay') else [4,6,10,16],help=explain('Storey options'))
    mass=compare_massing(site,coverage,res,eff,unit,fh,open_space,sun,floors)
    if mass.empty:st.info('Select at least one height option.')
    else:
        show(mass,money=['Footprint m²','Gross floor area m²','Floor area ratio','Residential net m²','Homes per ha','Height m','Unbuilt ground m²','Target open space m²','Illustrative shadow m'])
        c1,c2=st.columns(2)
        with c1:st.markdown('#### Illustrative housing yield');st.bar_chart(mass.set_index('Option')['Illustrative homes'])
        with c2:st.markdown('#### Height and simple shadow length');st.bar_chart(mass.set_index('Option')[['Height m','Illustrative shadow m']])
    st.warning('No planning score or entitlement. Compare character, views, heritage, wind, daylight, floorplate, fire access, infrastructure and public benefit with actual surveys. A ground-area screen is not usable-open-space or policy compliance.')
    if case_exact and case.startswith('City Quay'):
        st.markdown('#### Former City Arts Centre — documented context')
        evidence_card({'id':'ART24',**EVIDENCE['ART24']});evidence_card({'id':'ART14',**EVIDENCE['ART14']})
    evidence_card({'id':CITIES[city]['policy'],**EVIDENCE[CITIES[city]['policy']]})
with tabs[5]:
    st.markdown('### Transport connectivity & underground space')
    choices=TRANSPORT[city]
    route=st.selectbox('Transport concept',list(choices),help=explain('Transport concept'))
    concept=choices[route];nodes=concept['nodes'];walking=concept['kind']=='Walk'
    st.info(concept['note'])
    c1,c2,c3=st.columns(3)
    speed=c1.number_input('Moving speed (km/h)',1.0,120.0,4.5 if walking else 45.0,.5,key='speed_'+route,help=explain('Moving speed (km/h)'))
    detour=c2.slider('Route distance multiplier',1.0,2.0,1.25,.05,key='detour_'+route,help=explain('Route distance multiplier'))
    headway=c3.number_input('Service headway (min)',0.0,60.0,0.0 if walking else 6.0,.5,key='headway_'+route,help=explain('Service headway (min)'),disabled=walking)
    c1,c2,c3=st.columns(3)
    dwell=c1.number_input('Intermediate dwell (min)',0.0,10.0,0.0 if walking else .75,.25,key='dwell_'+route,help=explain('Intermediate dwell (min)'),disabled=walking)
    access=c2.number_input('Access / egress (min)',0.0,60.0,3.0 if walking else 8.0,.5,key='access_'+route,help=explain('Access / egress (min)'))
    baseline=c3.number_input('Baseline journey (min)',0.0,180.0,35.0 if walking else 45.0,1.0,key='baseline_'+route,help=explain('Baseline journey (min)'))
    cr=st.slider('Catchment radius (m)',200,1500,800,50,help=explain('Catchment radius (m)'))
    tr,edges=transport(nodes,speed,0.0 if walking else headway,0.0 if walking else dwell,detour,access,baseline,concept['kind'])
    c1,c2,c3,c4=st.columns(4)
    metric(c1,'Concept length km',f"{tr['Concept length km']:.2f} km")
    metric(c2,'Concept journey minutes',f"{tr['Concept journey minutes']:.1f} min")
    metric(c3,'Illustrative saving minutes',f"{tr['Illustrative saving minutes']:+.1f} min")
    metric(c4,'Single catchment km²',f"{catchment(cr):.2f} km²")
    render_map((lat,lon),radius,nodes=nodes,catch=cr)
    show(edges,money=['Straight line km','Assumed route km','Moving minutes'])
    show(pd.DataFrame([(k,v) for k,v in tr.items()],columns=['Indicator','Value']))
    st.markdown('#### Feasibility research required')
    st.write('Test the concept against upgrades to existing infrastructure and at-grade routes. Obtain origin–destination demand, capacity, realistic timetables, interchange and accessible egress, utility/archaeology/geotechnical surveys, flood risk, ventilation, fire safety, property rights, maintenance and whole-life cost. Underground walking links should complement active street frontages; a new rail line is not automatically preferable to frequency or interchange upgrades.')
    st.caption('No measured time savings or population served. Catchments are circles, not walking-network polygons, and must not be summed because they overlap.')
    evidence_card({'id':concept['source'],**EVIDENCE[concept['source']]})
    if concept['kind']=='Rail':evidence_card({'id':'TFL',**EVIDENCE['TFL']})
with tabs[6]:
    st.markdown('### Research library and international precedent')
    query=st.text_input('Research keywords',placeholder='e.g. underground pedestrian connectivity, urban regeneration',help=explain('Research keywords'))
    evidence=select_evidence(city,topic,query,case if case_exact else '')
    for e in evidence:evidence_card(e)
    if st.checkbox('Show complete curated reference library',help='Expand the evidence collection beyond the selected theme.'):
        for k,e in EVIDENCE.items():evidence_card({'id':k,**e})
    st.markdown('### Discover additional academic research')
    aq=st.text_input('Academic search',value='urban regeneration public space transport accessibility',help=explain('Academic search'))
    if st.button('Search Crossref academic metadata',use_container_width=True):
        try:st.session_state['academic_results']=papers(aq);st.session_state['academic_query']=aq
        except Exception as ex:st.warning('Academic provider unavailable: '+str(ex)[:180])
    if 'academic_results' in st.session_state:
        st.caption('Metadata results for: '+st.session_state.get('academic_query',''))
        show(st.session_state['academic_results'])
    st.caption('Crossref retrieves bibliographic metadata, not article findings. Open and evaluate the full paper before citing a conclusion. Curated source summaries distinguish empirical studies from municipal descriptions and policy.')
with tabs[7]:
    st.markdown('### Export research dossier')
    st.write('The dossier combines the active study area, data provenance, research hypotheses, scenario assumptions, constraints and citations. It does not assert planning feasibility or make unverified vacancy/height claims.')
    srcs=pd.DataFrame(evidence)
    assumptions=pd.DataFrame([('City',city),('Research centre',name),('Latitude',lat),('Longitude',lon),('Study radius m',radius),('Research theme',topic),('Street width',width),('Footway each side',foot),('Cycle each side',cycle),('Planting each side',green),('Loading total',loading),('Reserved transit total',bus),('Site area',site),('Footprint share',coverage),('Residential share',res),('Net efficiency',eff),('Average home size',unit),('Floor height',fh),('Open space target',open_space),('Sun elevation',sun),('Storeys',str(floors)),('Transport concept',route),('Moving speed',speed),('Detour factor',detour),('Headway',headway),('Dwell',dwell),('Access / egress',access),('Baseline',baseline),('Catchment radius',cr),('Live query',str(live.get('query',{})))],columns=['Assumption','Value'])
    def mdtable(df):
        # No optional tabulate dependency; escape pipes and newlines.
        def clean(v):return str(v).replace('|','\\|').replace('\n',' ').replace('\r',' ')
        cols=list(df.columns)
        return '\n'.join(['| '+' | '.join(map(clean,cols))+' |','| '+' | '.join(['---']*len(cols))+' |']+['| '+' | '.join(clean(v) for v in row)+' |' for row in df.itertuples(index=False,name=None)])
    report=['# Urban development research dossier',name,'Independent preliminary concept research — not a statutory planning, engineering or investment assessment.',brief,'## Source coverage',mdtable(status),'## Spatial indicators',mdtable(ind),'## Concepts and trade-offs',mdtable(options),'## Street cross-section assumptions',mdtable(street_table),'Width budget fits: '+str(street_result['Fits width']),'## Illustrative massing',mdtable(mass) if not mass.empty else 'No height options selected.','## Transport concept',route,concept['note'],mdtable(pd.DataFrame(tr.items(),columns=['Indicator','Value'])),'## Assumptions',mdtable(assumptions),'## Evidence and transferability']
    for e in evidence:report.extend([f"### [{e['id']}] {e['title']}",e['finding'],e['transfer'],'Limitations: '+e['limit'],e['url']])
    report.extend(['## Verification required','Verify statutory zoning, legal status, parcel boundaries, heritage, occupancy, actual heights/widths, accessibility, traffic, infrastructure, utilities, flood/geotechnical risk, archaeology, community impacts and whole-life costs. No planning approval probability, actual journey-time saving, housing delivery or economic return is inferred.'])
    st.download_button('Download Markdown research report','\n\n'.join(report),'urban_research_dossier.md','text/markdown',use_container_width=True)
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
        sheets={'Assumptions':assumptions,'Source coverage':status,'Spatial indicators':ind,'Concept options':options,'Street widths':street_table,'Massing options':mass,'Transport links':edges,'Transport summary':pd.DataFrame(tr.items(),columns=['Indicator','Value']),'Evidence':srcs,'Metric guide':pd.DataFrame(HELP.items(),columns=['Field','Explanation'])}
        for k,v in [('Planning records',plan),('Dublin register',der),('OSM context',osm)]:
            if v is not None:sheets[k]=v
        for k,df in sheets.items():
            df.to_excel(w,sheet_name=k,index=False);ws=w.sheets[k];ws.freeze_panes(1,0);ws.set_column(0,max(0,len(df.columns)-1),23)
            if k in ('Evidence','Concept options','Metric guide'):ws.set_column(1,max(1,len(df.columns)-1),65,w.book.add_format({'text_wrap':True,'valign':'top'}))
    st.download_button('Download Excel research pack',buf.getvalue(),'urban_research_pack.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)
    st.markdown('### Definitions and source methodology')
    for label,definition in HELP.items():
        with st.expander(label):st.write(definition)
    st.markdown('[Full user guide](https://github.com/StevenAmet/urban-intelligence-ai-platform/blob/main/docs/HOW_TO_USE.md)')
