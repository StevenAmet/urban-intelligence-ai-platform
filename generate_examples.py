from pathlib import Path
from cases import CASES,TRANSPORT
from engine import street,compare_massing,transport,catchment
from research import select_evidence

def build():
    s,_=street(20,2.5,1.75,1,0,0)
    mass=compare_massing(2500,.55,.70,.75,75,3.2,.20,25,[4,8,14,24])
    nodes=TRANSPORT['Dublin']['Cross-city rail / DART tunnel concept']['nodes']
    t,_=transport(nodes,45,6,.75,1.25,8,45,'Rail')
    lines=['# Reproducible conceptual urban research examples','','These are assumption-based calculations, not surveyed conditions or live planning records.','',
           '## Street width budget','',f'20 m width; 2.5 m footway, 1.75 m cycle lane, 1 m planting each side. Remaining general roadway {s["Remaining roadway m"]:.2f} m; walking/cycling/greening share {s["Walking cycling greening share"]:.1%}.','',
           '## Conceptual massing options','','Assumed 2,500 m² parcel, 55% footprint, 70% residential, 75% net efficiency, 75 m² average home, 3.2 m storeys, 25° sun angle.','',
           '| Option | GFA m² | FAR | Homes | Height m | Simple shadow m |','|---|---:|---:|---:|---:|---:|']
    for _,r in mass.iterrows():lines.append(f'| {r.Option} | {r["Gross floor area m²"]:,.0f} | {r["Floor area ratio"]:.2f} | {r["Illustrative homes"]} | {r["Height m"]:.1f} | {r["Illustrative shadow m"]:.1f} |')
    lines+=['','## Cross-city rail concept','',f'Schematic line only; 45 km/h assumed moving speed, 6 min headway, 0.75 min intermediate dwell, 1.25 distance factor, 8 min access and 45 min assumed baseline. Length {t["Concept length km"]:.2f} km; time {t["Concept journey minutes"]:.2f} min; illustrative difference {t["Illustrative saving minutes"]:.2f} min. Not a measured saving or official alignment. 800 m circular catchment {catchment(800):.2f} km² per node, not population served.','','## Case study evidence']
    for name,(city,lat,lon,topic,brief) in CASES.items():
        lines+=['',f'### {name}',brief]
        for e in select_evidence(city,topic,case=name):lines.append(f'- [{e["title"]}]({e["url"]}): {e["transfer"]} Limitation: {e["limit"]}')
    lines+=['','[Full methodology and guide](../docs/HOW_TO_USE.md)']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    p=Path('examples/RESULTS.md');p.parent.mkdir(exist_ok=True);p.write_text(build(),encoding='utf-8')
