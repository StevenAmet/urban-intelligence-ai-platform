"""Simple, photo-led Irish urban research explorer. No live API required."""
from pathlib import Path
import streamlit as st
from news_page import render as render_news
from visual_cases import CASES,PHOTOS,REVIEWED,file_page,image_url,map_link,news_search

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='Urban Intelligence | City Explorer',layout='wide')
st.markdown('<style>'+(ROOT/'.streamlit'/'report.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
st.title('Urban Intelligence | City Explorer')
st.caption('Dublin · Cork · Limerick  |  Explore existing buildings, documented planning stories and ideas for better cities.  |  Steven Amet')
def load(key):
    st.session_state['selected_case']=key
    st.session_state['page']='case'
    st.session_state['guide']=False
def toggle_guide():
    st.session_state['guide']=not st.session_state.get('guide',False)
if 'selected_case' not in st.session_state:load('oconnell')
st.button('How to use me',key='open_guide',type='primary',on_click=toggle_guide,help='Choose an amber location, view photos, read the evidence and explore possible improvements.',use_container_width=True)
if st.session_state.get('guide'):
    st.markdown((ROOT/'docs'/'HOW_TO_USE.md').read_text(encoding='utf-8'))
    st.button('Return to City Explorer',on_click=toggle_guide,type='primary',use_container_width=True)
    st.stop()
def open_news():
    st.session_state['page']='news'
    st.session_state['guide']=False
st.button('Urban News & Opportunities — all Ireland',key='open_news',on_click=open_news,type='primary',use_container_width=True,help='Daily news discovery with county, topic and town filters.')
st.markdown('### Choose a location')
with st.container(key='example_buttons'):
    for row in (['oconnell','cityarts','transport'],['cork','limerick']):
        for col,key in zip(st.columns(len(row)),row):
            col.button(CASES[key]['short'],key='case_'+key,on_click=load,args=(key,),type='primary',use_container_width=True)
if st.session_state.get('page')=='news':
    render_news(ROOT)
    st.stop()
case=CASES[st.session_state.selected_case]
st.divider()
st.header(case['name'])
st.caption(case['location']+' · '+case['theme'])
st.write(case['intro'])
st.markdown('**Latest documented context:** '+case['status'])
st.caption('Research reviewed '+REVIEWED+'. This is a dated case study, not a live inspection.')
def display_photo(pid):
    p=PHOTOS[pid]
    local=ROOT/'photos'/(pid+'.jpg')
    if local.is_file():
        st.image(str(local),use_container_width=True)
    else:
        # Remote fallback is a directly linked licensed Commons file, not a map API.
        st.image(image_url(p),use_container_width=True)
    st.caption(f"{p['caption']} • {p['year']} • Photo: {p['credit']} • [{p['license']}]({p['license_url']}) • [Original photo]({file_page(p)})"+(' • Resized for display' if local.is_file() else ''))
if len(case['photos'])==2:
    for col,p in zip(st.columns(2),case['photos']):
        with col:display_photo(p)
else:
    col,_=st.columns([3,1])
    with col:display_photo(case['photos'][0])
st.markdown(f"[View location on a map]({map_link(case)})")
st.caption('Photographs may predate the latest news. They are identified by their actual subject and year; the Toronto image is an overseas precedent.')
st.markdown('## Buildings and sites to know')
st.caption('Selected public landmarks and documented sites — not a complete street directory or current tenant list.')
for b in case['buildings']:
    with st.container(border=True):
        st.markdown('**'+b['name']+'**')
        st.caption(b['type']+' · '+b['status'])
        st.write(b['detail'])
        st.markdown(f"[Source / building details]({b['source']})")
st.markdown('## What could be done?')
st.caption('Our research ideas, not approved schemes.')
for i,(title,detail) in enumerate(case['ideas'],1):
    st.markdown(f'**{i}. {title}**')
    st.write(detail)
title,detail,url=case['precedent']
with st.container(border=True):
    st.markdown('**Research or international precedent: '+title+'**')
    st.write(detail)
    st.markdown(f'[Read the supporting source]({url})')
with st.expander('What would need to be checked?'):
    st.write(case['checks'])
st.markdown('## News and planning history')
st.caption('Selected articles and decisions, sorted newest first. Historical vacancy, permission or construction reporting does not prove today’s status.')
for a in sorted(case['news'],key=lambda x:x['date'],reverse=True):
    st.markdown(f"**{a['date'][:7]} · [{a['title']}]({a['url']})**")
    st.caption(a['publisher'])
    st.write(a['summary'])
st.link_button('Search the last five years of news',news_search(case['query']),use_container_width=True,help='Opens a live news search on the web. Results are not automatically treated as verified facts.')
st.caption('News articles are linked, not copied. This case study uses curated evidence. Use Urban News & Opportunities for the daily public-feed index.')
