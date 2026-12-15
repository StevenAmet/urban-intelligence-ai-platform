# Urban Intelligence | City Explorer

**Author: Steven Amet**

**Live dashboard:** [https://urban-intelligence-ai-platform-sa.streamlit.app/](https://urban-intelligence-ai-platform-sa.streamlit.app/)

A simple, photo-led urban regeneration and architecture explorer for Irish cities. V2.0 replaces the earlier complex planning dashboard with curated, documented case studies, real photographs and straightforward ideas. No API keys, paid data or GIS calculations are required.

## Urban News & Opportunities (V2.1)

A daily Ireland-wide news index with searchable town/street/building text, all 32 county filters, topic and date filters. GitHub Actions checks public Google News RSS searches and Irish Examiner feeds at approximately 08:15 UTC every day. It retains a rolling 90-day index, including manually reviewed starter stories, and preserves previous results when a feed fails. Streamlit reads the saved JSON rather than querying live sites on page load. Headline-only entries are labelled as unreviewed research leads; suggestions are transparent topic-based ideas, not full-article analysis or a planning assessment. No paywall bypass or news photographs are copied. Feed coverage, county detection and scheduling are best-effort, not a complete planning register. Run the **Refresh urban news** workflow manually to update on demand.

## Explore five case studies

- Dublin O’Connell Street — former Carlton Cinema, historic buildings and redevelopment.
- City Quay — former City Arts Centre, planning refusals and possible alternative designs.
- Cork St Patrick’s Street — former department-store and retail reuse.
- Limerick O’Connell Street — former department stores and regeneration.
- Underground Dublin — rail and pedestrian connectivity, with Toronto PATH as a precedent.

Each case includes attributed Wikimedia Commons photos, selected public buildings, dated reporting or official sources, practical improvement ideas, evidence limitations and a link to search the last five years of news.

## How to use me

[Simple user guide](docs/HOW_TO_USE.md). Select an amber location; scroll down. The main page has no configuration sidebar, metrics, hypothetical transport parameters or required data retrieval.

## Evidence and photographs

Facts are curated as of 15 December 2026 and linked to original reporting or official sources. A report of vacancy or planning permission is not a current occupancy or construction finding. The app does not reproduce news photographs or articles. Commons images are credited and dated; older views are clearly identified. The optional GitHub photo workflow downloads and resizes Commons originals to local files for more reliable display, retaining their attribution. If a local file is unavailable, the original Commons URL is used instead. The five-year case-study search is an external discovery link. The separate daily news index is an automated feed discovery service, not automatic fact verification.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Deploy from main / app.py, Python 3.12. No secrets required.

## Project structure

- app.py — photo-first Streamlit explorer.
- visual_cases.py — curated case records, source links and photo credits.
- photos/ — locally cached resized open-licence photos when available.
- prepare_photos.py — optional build-time photo fetch, not used on app startup.
- docs/HOW_TO_USE.md — user guide.
- tests/ — offline validation of source data and user navigation.

The original V1.1 modelling and live-data implementation is preserved in Git history at commit 1d1e7ca6e53f69441625b6fee38ec1128fbf1b6b. It is no longer part of the deployed app.
