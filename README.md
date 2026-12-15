# Urban Intelligence & City Development AI Platform

**Author: Steven Amet**

Independent urban intelligence and decision-support research for Dublin, Cork and Limerick. Investigate urban regeneration, planning applications, height and density alternatives, street redesign, transport accessibility and underground pedestrian concepts. Built with Python and Streamlit; compact institutional report style, contextual question-mark explanations, maps, international evidence and exportable research dossiers. No paid APIs.

## Live dashboard

**Live dashboard:** [https://urban-intelligence-ai-platform-sa.streamlit.app/](https://urban-intelligence-ai-platform-sa.streamlit.app/)

Deploy main / app.py / Python 3.12; no secrets required.

## How to use me

[Detailed guide with worked street, housing and transport examples](docs/HOW_TO_USE.md)

Choose an amber example to load public mapped businesses and buildings. Use the blue Explore this area button for planning and optional map research, then compare alternatives and export a dossier. The teal guide and question-mark tooltips explain each step.

## Modules

| Module | Capability |
|---|---|
| Overview & ideas | Plain-language current-use overview, specific research leads, three improvement pathways and evidence |
| Businesses & buildings | Live OSM directory, separate business and building-use breakdowns, street/address filters and map links |
| Planning intelligence | National planning points, received/decision date filter, source status, street/description search, themes, storey mentions, raw appeal fields |
| Spatial map | Planning points, Dublin register features, selected OSM transit/amenities and tagged building levels |
| Street redesign | Interactive width budget, cross-section and overflow checks |
| Height & housing | Footprint, gross/net area, FAR, illustrative dwellings/ha, height, open-space screen and geometric shadow |
| Transport & underground | Schematic rail/PATH concepts, assumed distances, speed, dwell, wait, access, time comparisons and catchment circles |
| International research | Curated local and overseas references, source type, limitations, transferability, Crossref discovery |
| Export | Markdown dossier and Excel pack with assumptions, public data, sources and metric glossary |

## Twelve research cases

Dublin: City Quay / former City Arts Centre, O’Connell Street, Parnell Street, North Lotts / Docklands, Thomas Street, College Green, underground pedestrian links, Heuston–Docklands. Cork: Docklands, Patrick Street / Grand Parade. Limerick: O’Connell Street, Colbert Quarter.

## Architecture and data

- `inventory.py`: mapped business and building-use directory, street matching and category breakdowns. Not a verified tenant register.
- `sources.py`: bounded public requests and explicit failure handling; no fabricated live records.
- `cases.py`: approximate research centres and hypothetical transport nodes.
- `research.py`: source-grounded evidence and local keyword retrieval.
- `opportunities.py`: record-linked research leads and verification requirements.
- `engine.py`: reproducible geometry and scenario models.
- `explanations.py`: shared learning tooltips and exported glossary.
- `app.py`: Streamlit orchestration, maps, filters and exports.

Public sources: [National planning points](https://data.gov.ie/dataset/national-planning-applications), [Dublin register](https://data.smartdublin.ie/dataset/derelict-site-register), [OpenStreetMap](https://www.openstreetmap.org/copyright), [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). Sources are requested only after user action and cached. Provider dates, truncation and failures remain visible. Dublin derelict connector only; other cities use official planning register and optional OSM. No applicant identity fields retrieved.

## Methodology and limitations

The default agent is **rule-based**, not an LLM. International evidence is curated, and academic discovery returns bibliographic metadata only. Real records are never substituted by fictional data. Study centres are approximate. All design scenarios and route lines are conceptual; no statutory planning compliance, site vacancy, ownership, height entitlement, measured time savings, ridership or delivery forecasts are asserted. No 3D, zoning overlay, network isochrone, current flood or heritage layer in this release. Real feasibility requires surveys, statutory plans and professional assessment.

## Reproducible worked scenarios

[Scenario results and interpretations](examples/RESULTS.md). Generate locally: `python generate_examples.py`.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Validation

```bash
pip install pytest
python -m pytest -q
```

Automated calculation, parser and Streamlit tests use controlled fixtures without calling public endpoints. Live endpoint connectivity is separately tested by users through Run live research.
