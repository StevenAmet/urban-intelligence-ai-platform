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

def test_public_data_fixture(monkeypatch):
    import pandas as pd
    import sources
    a=AppTest.from_file(str(APP),default_timeout=120).run()
    assert not a.exception
    fixture={'features':[{'attributes':{'PlanningAuthority':'Dublin City Council','ApplicationNumber':'FIXTURE-1','DevelopmentAddress':'City Quay','DevelopmentDescription':'8-storey apartments','Decision':'GRANT','AppealDecision':'REFUSE'},'geometry':{'x':-6.2528,'y':53.3468}}]}
    def mock_plan(lat,lon,radius,days,cap,date_mode):
        return sources.parse_planning(fixture,lat,lon,radius),{'source':sources.PLANNING,'retrieved':'fixture','possibly_truncated':False}
    monkeypatch.setattr(sources,'planning',mock_plan)
    monkeypatch.setattr(sources,'derelict',lambda *args: (_ for _ in ()).throw(ValueError('fixture provider failure')))
    next(b for b in a.button if b.label=='Run live research').click().run(timeout=120)
    assert not a.exception,[e.message for e in a.exception]
    assert next(m for m in a.metric if m.label=='Planning applications').value=='1'
    assert any('FIXTURE-1' in x.value.to_string() for x in a.dataframe)
