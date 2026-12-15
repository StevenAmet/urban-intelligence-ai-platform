from datetime import datetime,timezone,date
from urban_news import locations,classify,select_items,analysis_for
from refresh_news import parse_feed,build
def test_locations_and_topics():
    assert 'Limerick' in locations('Limerick factory regeneration')
    assert 'Down' not in locations('Planning permissions down in Ireland')
    assert 'Dublin' in locations('Dalkey planning permission')
    assert 'Dereliction & reuse' in classify('Vacant shop to become homes')
def test_feed_parser():
    raw=b'<rss version="2.0"><channel><item><title>Galway vacant buildings - Irish Examiner</title><link>https://news.google.com/rss/articles/test</link><source url="https://www.irishexaminer.com/">Irish Examiner</source><pubDate>Tue, 15 Dec 2026 08:00:00 GMT</pubDate></item></channel></rss>'
    rows=parse_feed(raw,'fixture',datetime(2026,12,15,12,tzinfo=timezone.utc))
    assert len(rows)==1 and rows[0]['locations']==['Galway']
    assert rows[0]['kind']=='Headline research lead'
    assert len(select_items(rows,'Galway','Dereliction & reuse','vacant',7,date(2026,12,15)))==1
    assert not select_items(rows,'Cork',days=7,today=date(2026,12,15))
    assert analysis_for(rows[0])[0]
def test_failed_feeds_keep_reviewed():
    def failed(url):raise OSError('fixture')
    result=build(datetime(2026,12,15,12,tzinfo=timezone.utc),failed)
    assert result['items'] and all(s['status']=='Unavailable' for s in result['sources'])
