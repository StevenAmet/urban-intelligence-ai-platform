"""One uncomplicated news page; all external retrieval happens in GitHub Actions."""
import streamlit as st
from urban_news import COUNTIES,TOPICS,read_index,select_items,analysis_for,query_link

def render(root):
    st.header('Urban News & Opportunities')
    st.write('Discover reported buildings, planning decisions and regeneration ideas from across Ireland.')
    data=read_index(root/'data'/'urban_news.json')
    if not data.get('last_attempt'):
        st.caption('Initial reviewed articles are available. The first automated scan has not yet been confirmed.')
    else:
        successful=sum(x['status']=='Retrieved' for x in data.get('sources',[]))
        st.caption(f"Last scan: {data['last_attempt'][:16].replace('T',' ')} UTC · {successful}/{len(data.get('sources',[]))} feeds retrieved")
        if successful==0:st.warning('Latest scan could not reach the feeds. Showing retained stories; these are not newly verified results.')
        elif successful<len(data.get('sources',[])):st.caption('Some feeds were unavailable; the news list is not exhaustive.')
    a,b,c=st.columns([2,2,1])
    county=a.selectbox('Location',['All Ireland']+COUNTIES+['Location not identified'],help='Choose any county, including Northern Ireland. Automatic county matches use places mentioned in headlines, not geocoding or verified site boundaries.')
    topic=b.selectbox('Topic',['All topics']+list(TOPICS),help='Automatically groups stories by keywords. One article can match several themes.')
    days=c.selectbox('Published in last',[7,30,90],index=1,format_func=lambda n:f'{n} days',help='Uses the publisher/feed publication date, not the date planning was granted or works completed.')
    search=st.text_input('Search any town, street or building',placeholder='e.g. Dunmore, Dalkey, Cleeves, former cinema',help='Searches stored headlines, publisher names, location tags and manually reviewed summaries. Use All Ireland if a county was not detected.')
    items=select_items(data.get('items',[]),county,topic,search,days)
    st.caption(f'{len(items)} matching stories · newest first')
    if not items:
        st.info('No matching stories in the saved index. Try another location, a wider date range or search the web below. This does not mean there are no planning or development projects.')
    limit=st.selectbox('Stories to display',[10,20,50],index=0,help='Limits display only; all matching stories remain searchable.') if len(items)>10 else 10
    for i in items[:limit]:
        with st.container(border=True):
            st.caption(i['published']+' · '+i['publisher']+' · '+(', '.join(i.get('locations',[])) or 'Location not identified / national')+' · '+i['topics'][0])
            st.subheader(i['title'])
            if i.get('summary'):st.write(i['summary'])
            else:st.caption('Automatically discovered headline — article text has not been reviewed.')
            idea,checks,precedent,url=analysis_for(i)
            st.markdown('**What could be done?**')
            st.write(i.get('idea',idea))
            with st.expander('Why this idea / what to check?'):
                st.write(i.get('checks',checks))
                st.markdown(f'[Related research or official guidance: {precedent}]({url})')
                st.caption('Conceptual suggestion based on the reported topic, not a finding of feasibility, vacancy, permission or approval.')
            st.link_button('Read original story',i['url'],help='Opens the publisher article or news-feed redirect. Publisher access restrictions may apply.')
    st.link_button('Search more recent news on the web',query_link(search or county,topic),use_container_width=True)
    with st.expander('About the daily scan and its limitations'):
        st.write('Public news feeds are checked daily at approximately 08:15 UTC by GitHub Actions. The index retains up to 90 days and 600 automatically discovered headlines, plus recent reviewed sources. A failed scan keeps previous stories. News publication dates are not site inspections or planning decision dates. Headline-only records receive topic-based ideas; the full article must be read before relying on them. County tagging is approximate, and repeated coverage of the same event can appear. This is not a full planning register or comprehensive internet crawl.')
        for s in data.get('sources',[]):st.write(f"{s['source']}: {s['status']} ({s['matches']} matches)")
