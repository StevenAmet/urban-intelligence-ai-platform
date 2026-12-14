"""Curated research starting points, not surveyed boundaries or findings."""
CITIES={
 'Dublin':{'lat':53.3498,'lon':-6.2603,'policy':'DUB','register':'https://www.dublincity.ie/planning-and-land-use/find-planning-application/view-or-search-planning-applications'},
 'Cork':{'lat':51.8985,'lon':-8.4756,'policy':'CORK','register':'https://www.corkcity.ie/en/council-services/services/planning/'},
 'Limerick':{'lat':52.6638,'lon':-8.6267,'policy':'LIM','register':'https://www.limerick.ie/council/services/planning-and-placemaking'}
}
# Approximate research-centre coordinates, not parcel boundaries or engineering alignments.
CASES={
 'City Quay / former City Arts Centre':('Dublin',53.3468,-6.2528,'height','Compare a heritage/context-led mid-rise, mixed-use block and revised landmark concept; verify exact site and appeal records.'),
 'O’Connell Street':('Dublin',53.3506,-6.2603,'regeneration','Investigate vacant upper floors, active frontages, cultural uses, public spaces and pedestrian comfort.'),
 'Parnell Street':('Dublin',53.3526,-6.2633,'street','Test wider footpaths, crossing improvements, greening and reuse of upper floors without assuming any property is vacant.'),
 'North Lotts / Docklands':('Dublin',53.3495,-6.2392,'height','Compare compact blocks and taller elements near transit, public realm and waterfront constraints; check the applicable planning scheme.'),
 'Thomas Street':('Dublin',53.3431,-6.2770,'regeneration','Heritage-led adaptive reuse, housing above shops and local walking improvements.'),
 'College Green':('Dublin',53.3446,-6.2596,'street','Explore civic-space layouts, pedestrian comfort, bus and tram operations, servicing and universal access.'),
 'City centre underground links':('Dublin',53.3478,-6.2570,'path','Study weather-protected links between transport, workplaces and retail with street-level vitality safeguards.'),
 'Heuston to Docklands':('Dublin',53.3466,-6.2918,'rail','Compare cross-city rail tunnel concepts with surface network improvements. Not an official alignment.'),
 'Cork Docklands':('Cork',51.9000,-8.4550,'height','Test brownfield mixed-use blocks, compact density, waterfront access and flood-resilience constraints.'),
 'Patrick Street / Grand Parade':('Cork',51.8982,-8.4748,'street','Explore walking, cycling, public space, street trees and active ground-floor uses alongside access needs.'),
 'Limerick O’Connell Street':('Limerick',52.6618,-8.6284,'regeneration','Investigate upper-floor reuse, heritage-led infill, active frontages and streetscape connections.'),
 'Colbert Quarter':('Limerick',52.6586,-8.6238,'rail','Explore station-centred mixed-use development and better walking connections; check current framework and transport plans.')
}
TRANSPORT={
 'Dublin':{
 'Cross-city rail / DART tunnel concept':{'nodes': [('Heuston',53.3465,-6.2918),('St Stephen’s Green',53.3385,-6.2590),('Pearse',53.3433,-6.2482),('Docklands',53.3504,-6.2414)],'kind':'Rail','source':'NTA','note':'Hypothetical schematic link, not an official DART+ Tunnel route. The published GDA strategy must be checked for timing and alignment.'},
 'PATH-inspired pedestrian links':{'nodes':[('Connolly',53.3519,-6.2497),('IFSC',53.3496,-6.2463),('Tara Street',53.3470,-6.2540),('College Green',53.3446,-6.2596),('St Stephen’s Green',53.3385,-6.2590)],'kind':'Walk','source':'PATH','note':'Conceptual segments only; no continuous tunnel is known or assumed. Consider separate station links before an extensive network.'},
 'North–south metro study':{'nodes':[('Airport',53.4264,-6.2499),('Ballymun',53.3996,-6.2668),('City centre',53.3506,-6.2603),('Charlemont',53.3303,-6.2580)],'kind':'Rail','source':'METRO','note':'Simplified research corridor with approximate points, not the official MetroLink alignment or station list.'}},
 'Cork':{'Kent Station–Docklands connection':{'nodes':[('Kent Station',51.9010,-8.4584),('Docklands',51.9000,-8.4550),('City centre',51.8985,-8.4756)],'kind':'Walk','source':'CORK','note':'Hypothetical links; investigate bridges, river crossings, active travel and public transport.'}},
 'Limerick':{'Colbert–city centre–river connection':{'nodes':[('Colbert Station',52.6586,-8.6238),('City centre',52.6638,-8.6267),('Arthur’s Quay',52.6653,-8.6261)],'kind':'Walk','source':'LIM','note':'Hypothetical walking links, not surveyed routes or a committed project.'}}
}
