from datetime import date
from pathlib import Path
from streamlit.testing.v1 import AppTest
from visual_cases import CASES,PHOTOS,file_page,image_url,news_search

APP=Path(__file__).resolve().parents[1]/'app.py'

def test_start_and_all_examples():
    a=AppTest.from_file(str(APP),default_timeout=30).run()
    assert not a.exception,[e.message for e in a.exception]
    assert any('City Explorer' in t.value for t in a.title)
    for key,c in CASES.items():
        a.button(key='case_'+key).click().run()
        assert not a.exception,[e.message for e in a.exception]
        assert any(c['name']==h.value for h in a.header)
        assert any('What could be done?' in m.value for m in a.markdown)
        assert not a.slider and not a.number_input
def test_guide():
    a=AppTest.from_file(str(APP)).run()
    a.button(key='open_guide').click().run()
    assert not a.exception
    assert any('How to use me — City Explorer' in m.value for m in a.markdown)
def test_case_data_and_attribution():
    for key,c in CASES.items():
        assert c['photos'] and c['buildings'] and c['news'] and c['ideas']
        for p in c['photos']:
            photo=PHOTOS[p]
            assert photo['credit'] and photo['year'] and photo['license_url'].startswith('https://')
            assert file_page(photo).startswith('https://commons.wikimedia.org/wiki/File:')
            assert image_url(photo).startswith('https://upload.wikimedia.org/wikipedia/commons/')
        for a in c['news']:
            assert date.fromisoformat(a['date'])>=date(2021,12,15)
            assert a['url'].startswith('https://')
    assert 'after%3A2021-12-15' in news_search('Dublin',date(2026,12,15))

def test_news_navigation():
    a=AppTest.from_file(str(APP)).run()
    a.button(key='open_news').click().run()
    assert not a.exception,[e.message for e in a.exception]
    assert any(h.value=='Urban News & Opportunities' for h in a.header)
    assert any(s.label=='Location' and 'Kerry' in s.options for s in a.selectbox)
    a.button(key='case_oconnell').click().run()
    assert not a.exception
    assert any(h.value==CASES['oconnell']['name'] for h in a.header)
