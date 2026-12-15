# How to use me — Urban Intelligence & City Development

## 1. What this platform is

An independent evidence-led urban research agent for Dublin, Cork and Limerick. It uses public planning records, optional volunteered map data, a curated international evidence library, explicit rules and reproducible scenario calculations. It is not a planning authority, an architect, a statutory zoning checker, a survey, a traffic model or a generative LLM. No paid API or account is required. The word agent refers to the automated retrieval, classification, evidence selection, analysis and report workflow; reasoning is transparent and rule-based.

The platform uses the compact institutional report style. Hover over the **?** beside inputs or metrics (tap on touchscreens); hover over table headings for meanings. Full definitions are also in the Excel glossary.

## 2. Start with a real place

Click the teal **How to use me** button to return to this guide. Amber example buttons load the mapped businesses and buildings for a chosen place. Click the blue **Explore this area — load planning and local data** button to retrieve planning records, the Dublin register and selected map data. Choose one of twelve curated cases, or select a city and apply custom public-place latitude/longitude coordinates. OpenStreetMap can help locate a street; the planning tab can filter returned records by street name or development description. Case coordinates are approximate study centres, not parcel boundaries. The selected city determines the reference development plan, not the planning authority of a record.

| Study area | Research question |
|---|---|
| City Quay / former City Arts Centre | Compare contextual mid-rise, mixed-use and landmark massing |
| O’Connell Street | Upper-floor reuse, active frontages and public realm |
| Parnell Street | Walking, crossings, greenery and infill |
| North Lotts / Docklands | Density and tall-building alternatives with waterfront constraints |
| Thomas Street | Heritage-led regeneration and housing above shops |
| College Green | Civic space, transit, servicing and universal access |
| City centre underground links | Toronto PATH-inspired connections |
| Heuston to Docklands | Cross-city rail concept, not official alignment |
| Cork Docklands | Waterfront development, flood resilience and mixed-use density |
| Patrick Street / Grand Parade | Pedestrian, cycling and public-realm options |
| Limerick O’Connell Street | Heritage-led infill and vacant upper-floor investigation |
| Colbert Quarter | Station connections and compact urban growth |

Changing a study area clears old retrieved records. The project never invents current dereliction, ownership or building conditions.

## 2A. What is already here? — businesses and buildings

The Overview & ideas page starts with a plain-language summary of mapped local uses and a short directory preview. The Businesses & buildings tab provides the full searchable list and two separate breakdowns: business/amenity categories (retail, food and drink, hotels, offices, services, community and leisure) and mapped building types (apartments, houses, offices, retail, hotels, explicit mixed use, other/unknown).

Example: choose O’Connell Street. The directory uses the matching mapped street address, including Upper and Lower where tagged. You can instead include unaddressed points within about 35 m of the mapped street centreline or choose the entire study circle. Nearby points are not proven frontage occupiers. Each public business has a map link and an address where available; unnamed entries are clearly identified. The map directory can be filtered by category or search text.

OpenStreetMap building types do not prove actual use or current tenants. Apartment building counts are not apartment counts. Mixed use requires explicit map tags; absence of such tags is not proof of single use. Tagged vacancy/inactive status must be independently verified. Counts use returned map objects rather than land area, floor area or a full census; businesses and buildings can overlap. The connector retrieves a bounded area up to 1 km, uses a limited duplicate rule for named businesses and preserves map/retrieval timestamps. When the source fails, the dashboard displays an unavailable message rather than inventing occupants. The full directory and category breakdowns are exported to Excel.

## 3. Run live research

In the sidebar, choose the radius, date window, date basis and candidate cap. Click Explore this area or Run live research. Clicking an example automatically retrieves only the local-use directory; the other sources load when full research is requested. The public national planning points service is queried using WGS84 spatial bounds and a date filter; results are filtered to the exact approximate study circle and deduplicated by authority and application reference. The latest candidate records are requested, with a bounded 250–2,000 cap. A cap warning means the results can omit applications, including inside the circle. Narrow the query when needed.

Received date shows recently lodged applications; Decision date shows recently recorded council decisions. An appeal is a separate process and may overturn a grant. The register may lag, omit authorities or missing-location records, and not include all current cases. Do not equate application, permission, commencement or completion. The provider's last edit date and per-record ETL date are separate from retrieval time. Always inspect the original record. The app does not fetch applicant identity fields.

Dublin City derelict data is separately retrieved from the current Smart Dublin dataset catalogue. The connector selects the newest listed GeoJSON resource using resource metadata and checks geometry nearest points to the study circle. The source schema can change; unmatched property fields remain blank or Not supplied. The presence of a feature is not confirmation of current legal status, vacancy or ownership. This connector does not cover Cork/Limerick; consult their authorities separately. It is not a complete vacant-land inventory.

Optional OSM context retrieves selected transport stops, amenities and level-tagged buildings within at most 2 km. OpenStreetMap is volunteered data: completeness varies, facilities can be represented more than once, building levels are incomplete and service frequency is unknown. A straight-line distance is not a walking-route calculation. All sources are cached for up to 30 minutes. Failed sources are displayed separately from successful zero-record results. No synthetic fallback is used.

## 4. Read the Opportunity report

The agent selects the local plan, theme-relevant source material and applicable case evidence. It presents three different pathways, each with a rationale, verification needs, risks and source links. These are opportunities to investigate rather than decisions to develop a site.

For example, the former City Arts Centre case presents contextual reuse/infill, compact mixed-use and a slender landmark alternative. RTÉ reported that the 14-storey scheme granted by the council in July 2025 was subsequently refused on appeal in July 2026; the 24-storey proposal was also reported refused in July 2026. A prior council grant is therefore not evidence of current permission. Read the full appeal orders and inspector reports, check later applications, survey the exact site, and compare design performance and public benefit. The app does not predict approval.

The Record-linked opportunity watch adds specific public-record leads: register-led site review, height/massing text flags, reuse and regeneration applications, infrastructure/public-realm proposals, refusal/appeal review and mapped transit connections. Each separates observed evidence, possible intervention and checks. It is a bounded screening tool, not a verified list of available sites or an automated ranking.

## 5. Planning intelligence and maps

Filter the returned planning table by street/address/description, theme and numeric storey mention. Theme classification uses keyword rules, not official classifications. A numeric mention of 14 storeys might describe an existing building, an adjacent proposal or demolition. Inspect the description and original drawings before interpreting it as proposed height. Reported residential units may be gross, revised, missing or not net additional; the app deliberately does not convert them into a forecast of homes delivered.

The map distinguishes planning points, Dublin register geometry reference points, OSM amenities and conceptual transport lines. Map layer controls enable comparisons. Marker rendering is bounded; tables retain retrieved records. All maps credit OpenStreetMap. The official registers remain the source of truth.

## 6. Street redesign — a worked width budget

Set a measured or hypothetical 20 m street width, footways 2.5 m per side, cycle lanes 1.75 m per side and planting 1 m per side, with no loading or reserved transit. Non-general-road allocation is 2 × (2.5 + 1.75 + 1) = 10.5 m, leaving 9.5 m. The walking/cycling/greening share is 52.5%. Add a 3 m loading strip and the general roadway falls to 6.5 m. If allocations exceed 20 m the app flags the negative width rather than drawing a feasible design.

These widths are not a survey or regulatory design standard. Actual clear walking width excludes obstacles; real cycle design may require buffers, and crossings, kerbs, bus/tram swept paths, drainage, emergency access and delivery access must be surveyed. A high non-road share is not inherently a better outcome. Compare before/after pedestrian footfall, collisions, traffic displacement, transit delay, access, business effects, resident experience and maintenance. Barcelona's observational superblock research provides useful hypotheses, not Irish forecasts. The Global Street Design Guide informs context-sensitive design, not legal compliance.

## 7. Height, density and housing — worked conceptual example

Take an assumed 2,500 m² parcel, 55% building footprint, 70% residential gross area, 75% net efficiency, average net home size 75 m² and 3.2 m floor-to-floor height. At 8 storeys: footprint = 1,375 m²; gross floor area = 11,000 m²; FAR = 4.4; residential net = 5,775 m²; illustrative homes = floor(5,775/75) = 77; height = 25.6 m. Unbuilt ground = 1,125 m². An illustrative 20% open-space target is 500 m²; a ground-area screen is not proof that usable public space meets policy.

At 25° solar elevation, simple shadow length = height/tan(25°) ≈ 54.9 m. This ignores direction, actual sun path, adjacent buildings and topography. It is not a daylight/sunlight study. Comparing 4, 8, 14 and 24 storeys changes theoretical floor area, yield and shadow, not approval chances. Real towers have cores, setbacks, structure, plant, fire constraints and varying floorplates. Density does not necessarily require high rise. Verify site zoning, adopted plan and variations, protected structures, views, daylight, wind, street character, unit mix, infrastructure, viability, embodied carbon and public benefit.

## 8. Transport and underground — what is actually calculated

Select a schematic corridor: Dublin cross-city rail, PATH-inspired underground pedestrian links, or north–south metro study; Cork Kent Station/Docklands or Limerick Colbert connections. These are approximate hypothetical lines, not official route geometry or funded commitments.

The engine measures great-circle distances between consecutive nodes, multiplies by a configurable detour factor and divides by assumed moving speed. Rail adds intermediate dwell, half headway (random-arrival waiting assumption), and access/egress time. Walking uses zero dwell/headway. A user-entered baseline is compared with this modelled total; a negative saving means the concept is slower on those inputs. Example: 4 km assumed distance at 40 km/h = 6 minutes moving; two 0.75-minute intermediate stops + 3 minutes average wait + 8 minutes access = 18.5 minutes. An assumed 35-minute baseline implies 16.5 minutes illustrative saving, not measured benefit.

Catchment circles show a geometric radius. An 800 m circle is about 2.01 km². They overlap; no population, ridership or walking-access forecast is inferred. Actual proposals need travel demand, service patterns, capacity, accessibility, routes, geological conditions, archaeology, flood protection, utilities, ownership, fire egress, ventilation and whole-life costs. Compare lower-cost upgrades and at-grade sheltered pedestrian paths first.

Toronto describes PATH as a mostly underground network over 30 km. That is a precedent, not proof of benefits in Dublin. Examine whether underground links complement street-level activity, and test short station connections before a wider network. The GDA strategy and MetroLink website provide official context, not proof of delivery. The London Elizabeth line evaluation informs evaluation methods; its results are not transferred directly.

## 9. International evidence and further research

The library contains city plan links, official infrastructure context, the Barcelona observational study, Toronto municipal description, Global Street Design Guide, London post-opening evaluation and documented City Quay reporting. Each source has a type, finding, potential local application and limitation. Keyword retrieval is transparent and limited to the curated library; a source link is not proof of statutory compliance. Use Crossref academic search to find articles by metadata. The platform does not summarise articles it has not read. Review the full research, study design, context and publication date before claiming outcomes. It does not issue unsupported numerical feasibility or policy scores.

## 10. Export and reproduce

Download the Markdown dossier or Excel pack. The report includes active area, data status, source links, concept alternatives, street and massing assumptions, transport scenarios, and verification needs. Excel also includes complete returned datasets (excluding applicant fields), provenance, evidence and metric glossary. Numeric scenario outputs are illustrative assumptions, not actual property measurements. No paid data, private records, user tracking, automatic background monitoring or autonomous planning submissions.

## 11. Data sources and limitations

- [National planning dataset](https://data.gov.ie/dataset/national-planning-applications) and [REST schema](https://services.arcgis.com/NzlPQPKn5QF9v2US/ArcGIS/rest/services/IrishPlanningApplications/FeatureServer/layers)
- [Dublin derelict dataset](https://data.smartdublin.ie/dataset/derelict-site-register)
- [OpenStreetMap copyright and licence](https://www.openstreetmap.org/copyright)
- [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)
- [Dublin plan policy](https://www.dublincity.ie/dublin-city-development-plan-2022-2028/written-statement/chapter-4-shape-and-structure-city/45-policies-and-objectives)
- [Cork city plan](https://www.corkcity.ie/en/council-services/services/planning/development-plan-documents/city-development-plan/)
- [Limerick plan](https://www.limerick.ie/council/services/planning-and-placemaking/development-plan-strategies/limerick-development-plan-0)

Respect provider terms and attribution. Live endpoints can fail, change schema or rate-limit; no always-on scraping. Sources and case descriptions were researched on 14 December 2026. No automatic zoning, flood map, protected-structure polygon, real-time transit, traffic, footfall, population or 3D building model is included in V1.0. These are appropriate future extensions with verified spatial layers and data quality checks.
