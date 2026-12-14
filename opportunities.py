"""Record-linked research leads, not automatic vacancy, feasibility or approval decisions."""
import pandas as pd
COLUMNS=['Research lead','Location / reference','Observed evidence','Possible intervention','Checks before proceeding','Source']
def scan(plan,der,osm,limit=25):
    rows=[]
    if der is not None and not der.empty:
        for _,r in der.sort_values('Distance m').head(limit).iterrows():
            rows.append(['Register-led site review',f"{r['Address'] or 'Address not supplied'} | {r['Site reference'] or 'Reference not supplied'}",
             f"Dublin register feature; status: {r['Register status']}; protected structure flag: {r['Protected structure']}; approx. {r['Distance m']} m from study centre.",
             'Investigate stabilisation, heritage-sensitive reuse, housing above active uses or contextual infill. Do not assume demolition is appropriate.',
             'Confirm current legal register status, exact boundary, occupation, title, building condition, heritage and zoning before site design.',
             'https://www.dublincity.ie/planning-and-land-use/active-land-management/derelict-sites-register'])
    if plan is not None and not plan.empty:
        for _,r in plan.head(max(limit*4,100)).iterrows():
            levels=r['Storeys mentioned'];theme=r['Theme'];appeal=str(r['Appeal decision'] or '')
            high=pd.notna(levels) and float(levels)>=8
            refusal='REFUS' in (appeal or str(r.Decision)).upper()
            if high:
                typ='Height / massing review';action='Compare context-led, compact mid-rise and taller alternatives; quantify housing yield, open space and shadow using surveyed inputs.'
                check='Read description and drawings; storey mention may not be the proposed height. Check zoning, heritage, views, daylight, wind, infrastructure, public benefit and appeal order.'
            elif theme=='Reuse / regeneration':
                typ='Reuse / regeneration review';action='Investigate whether adaptive reuse, active frontage or infill could improve the site.'
                check='Verify actual proposed works, occupancy, condition, ownership and current permission. Keyword classification is not evidence of vacancy.'
            elif theme=='Infrastructure / public realm':
                typ='Public-realm / transport review';action='Assess how the proposal could improve walking, cycling, connectivity or accessible public spaces.'
                check='Read actual drawings and transport assessment; measure access, servicing, demand and effects on adjacent streets.'
            elif refusal:
                typ='Refusal / appeal review';action='Compare a revised or lower-impact alternative only after examining the decision reasons.'
                check='Read the full decision and inspector report; refusal can reflect multiple constraints and is not evidence a different scheme is feasible.'
            else:continue
            fact=f"Description theme: {theme}; council decision: {r.Decision or 'Not supplied'}; appeal decision: {appeal or 'Not supplied'}."
            if high:fact+=f" Numeric storey mention: {int(levels)} (unverified proposed height)."
            rows.append([typ,f"{r.Address} | {r.Authority} {r.Reference}",fact,action,check,r['Record link'] or 'https://data.gov.ie/dataset/national-planning-applications'])
            if sum(x[0]!='Register-led site review' for x in rows)>=limit:break
    if osm is not None and not osm.empty:
        rail=osm[osm.Type=='Rail / tram'].sort_values('Distance m')
        if not rail.empty:
            r=rail.iloc[0]
            rows.append(['Transit connectivity review',r['Name'] or 'Unnamed mapped rail/tram feature',f"Mapped feature approximately {r['Distance m']} m from study centre (straight line).",'Study accessible links, interchange improvements and transit-oriented development where policy and capacity support it.','Verify current service, walking route, accessibility, demand, capacity, and actual zoning; mapped proximity alone establishes no development entitlement.','https://www.openstreetmap.org/copyright'])
    return pd.DataFrame(rows,columns=COLUMNS)
