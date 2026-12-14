from pathlib import Path
from streamlit.testing.v1 import AppTest
APP=Path(__file__).resolve().parents[1]/'app.py'
def test_app_start_and_guide():
    a=AppTest.from_file(str(APP),default_timeout=120).run()
    assert not a.exception,[e.message for e in a.exception]
    assert any(m.label=='Planning applications' for m in a.metric)
    assert next(m for m in a.metric if m.label=='Study area km²').proto.help
    a.button(key='open_guide').click().run(timeout=120)
    assert not a.exception,[e.message for e in a.exception]
    assert any('How to use me — Urban Intelligence' in m.value for m in a.markdown)
    next(b for b in a.button if b.label=='Load City Quay example').click().run(timeout=120)
    assert not a.exception,[e.message for e in a.exception]
