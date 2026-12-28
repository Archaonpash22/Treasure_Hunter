# This module contains the terrain layer definitions and geographical bounds for Scotland.
# Checked 2026-12-28: LiDAR covers about 43 % of the land (south and central belt nearly complete, Highlands thin).
# Mapterhorn holds phases 1-6, the surveys of Historic Environment Scotland and the Outer Hebrides (0.25-1 m).
# The Scottish Remote Sensing Portal adds the national programme 2025-26, the coast 2025-26 and Orkney 2023, all
# 0.5 m. Its WMS only has coloured heights; the hillshade comes from a style sent along (geoserver_sld.py).
# The programme runs until July 2027 with new blocks about twice a year: check the shares again.
import geoserver_sld

from ._common import GLO30, add_bounds, base, box, load_outlines, mapterhorn, region_ids

# The 32 council areas (ISO 3166-2 GB-xxx; Office for National Statistics, December 2024, OGL v3).
outlines = load_outlines('scotland')
bounds = {'scotland': box(outlines, ['scotland'])}
REGIONS = region_ids(outlines, 'scotland')


def _portal(layer, codes, name):
    return {
        'url': 'https://ows.remotesensing.data.gov.scot/geoserver/ows',
        'options': {
            'clipTo': codes, 'layers': layer, 'format': 'image/png', 'transparent': True, 'version': '1.3.0',
            'extraParams': geoserver_sld.hillshade(layer, 5), 'grayscale': True, 'gamma': 3,
            'tileSize': 512, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 18,
            'attribution': f'{name} &copy; Crown copyright Scottish Government, Scottish Remote Sensing Portal'
        }
    }


terrain_layers = {
    'sc_nlp': _portal('scotland:nlp-dtm', ['GB-DGY', 'GB-ABD', 'GB-ANS', 'GB-FIF', 'GB-HLD', 'GB-NAY', 'GB-SAY', 'GB-AGB'],
                      'National LiDAR Programme DTM 0,5 m 2025-26'),
    'sc_orkney': _portal('scotland:orkney-islands-council-23-dtm', ['GB-ORK'], 'Orkney LiDAR DTM 0,5 m 2023'),
    'sc_coast': _portal('scotland:coastal-2025-2026-dtm', ['GB-ABD', 'GB-AGB', 'GB-ANS', 'GB-DGY', 'GB-FIF', 'GB-HLD',
                                                       'GB-NAY', 'GB-ORK', 'GB-SAY'], 'Coastal LiDAR DTM 0,5 m 2025-26'),
    'sc_lidar': mapterhorn(REGIONS, 18, 'LiDAR DTM 0,25-1 m &copy; Scottish Government / HES, OGL v3'),
    'sc_glo30': base('scotland', outlines),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'scotland': {'14': ['sc_nlp', 'sc_orkney', 'sc_coast', 'sc_lidar', 'sc_glo30'],
                            '9': ['sc_lidar', 'sc_glo30'], '0': ['sc_glo30']}}

country = {'id': 'GB-SCT', 'name': 'Schottland'}
base_relief = {'layers': ['sc_glo30'], **GLO30}
# (name, share of the area with LiDAR in %)
_AREAS = {
    'GB-ABE': ('Aberdeen', 37), 'GB-ABD': ('Aberdeenshire', 31), 'GB-ANS': ('Angus', 41), 'GB-AGB': ('Argyll and Bute', 18),
    'GB-SCB': ('Borders', 78), 'GB-CLK': ('Clackmannanshire', 68), 'GB-DGY': ('Dumfries and Galloway', 84),
    'GB-DND': ('Dundee', 96), 'GB-EAY': ('East Ayrshire', 68), 'GB-EDU': ('East Dunbartonshire', 100),
    'GB-ELN': ('East Lothian', 97), 'GB-ERW': ('East Renfrewshire', 100), 'GB-EDH': ('Edinburgh', 100),
    'GB-FAL': ('Falkirk (Antoninuswall)', 100), 'GB-FIF': ('Fife', 100), 'GB-GLG': ('Glasgow', 100),
    'GB-HLD': ('Highland', 12), 'GB-ELS': ('Hebriden (Na h-Eileanan Siar)', 42), 'GB-IVC': ('Inverclyde', 99),
    'GB-MLN': ('Midlothian', 100), 'GB-MRY': ('Moray', 23), 'GB-NAY': ('North Ayrshire (Arran)', 99),
    'GB-NLK': ('North Lanarkshire', 100), 'GB-ORK': ('Orkney', 94), 'GB-PKN': ('Perth and Kinross', 31),
    'GB-RFW': ('Renfrewshire', 100), 'GB-ZET': ('Shetland', 22), 'GB-SAY': ('South Ayrshire', 76),
    'GB-SLK': ('South Lanarkshire', 80), 'GB-STG': ('Stirling', 20), 'GB-WDU': ('West Dunbartonshire', 77),
    'GB-WLN': ('West Lothian', 100),
}
regions = []
for _id, (_name, _share) in _AREAS.items():
    _new = [k for k in ('sc_nlp', 'sc_orkney', 'sc_coast') if _id in terrain_layers[k]['options']['clipTo']]
    regions.append({'id': _id, 'name': _name, 'layers': _new + ['sc_lidar'], 'resolution': '50 cm',
                    'source': f'LiDAR 0,25-1 m auf ~{_share} % der Fläche' + ('' if _share > 95 else ', sonst 30 m')})
