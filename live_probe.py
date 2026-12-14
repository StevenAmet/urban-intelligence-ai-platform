"""One bounded integration probe; outputs counts and dates, never record details."""
from cases import CITIES
from sources import planning,derelict
import json
results=[]
for city,config in CITIES.items():
    try:
        df,m=planning(config['lat'],config['lon'],1500,365,250)
        results.append({'source':city+' planning','status':'retrieved','records':len(df),'metadata':m})
    except Exception as e:results.append({'source':city+' planning','status':'failed','error':str(e)[:300]})
try:
    df,m=derelict(CITIES['Dublin']['lat'],CITIES['Dublin']['lon'],1500)
    results.append({'source':'Dublin register','status':'retrieved','records':len(df),'metadata':m})
except Exception as e:results.append({'source':'Dublin register','status':'failed','error':str(e)[:300]})
print(json.dumps(results,indent=2,default=str))
if not any(x['status']=='retrieved' for x in results):raise SystemExit(1)
