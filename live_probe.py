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
try:
    from inventory import inventory, STREETS, business_count, residential_count
    from cases import CASES
    name='O’Connell Street'
    _,lat,lon,_,_=CASES[name]
    data,m=inventory(lat,lon,750,STREETS[name])
    p,b=data['places'],data['buildings']
    results.append({'source':'O’Connell Street mapped local uses','status':'retrieved','mapped_businesses':business_count(p),'mapped_residential_buildings':residential_count(b),'street_address_places':int(p['Street match'].eq('Address on street').sum()),'categories':{str(k):int(v) for k,v in p.Category.value_counts().items()},'metadata':m})
except Exception as e:results.append({'source':'O’Connell Street mapped local uses','status':'failed','error':str(e)[:300]})
print(json.dumps(results,indent=2,default=str))
if not any(x['status']=='retrieved' for x in results):raise SystemExit(1)
