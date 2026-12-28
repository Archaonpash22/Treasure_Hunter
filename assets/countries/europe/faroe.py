# This module contains the terrain layer definitions and geographical bounds for the Faroe Islands.
# Checked 2026-12-28: no LiDAR. ArcticDEM (2 m, satellite stereo, a noisy surface model) shows roads and field walls;
# the official DTM of 2009 (10 m, bare earth) lies below.
from ._common import add_bounds, base, box, load_outlines

outlines = load_outlines('faroe')   # municipalities of Umhvørvisstovan (gis.us.fo), dissolved
bounds = {'faroe': box(outlines, ['faroe'])}

terrain_layers = {
    'fo_dem2': {
        'type': 'arcgis_image',
        'url': 'https://di-pgc.img.arcgis.com/arcgis/rest/services/arcticdem_latest/ImageServer',
        'options': {
            'clipTo': ['FO'], 'renderingRule': {'rasterFunction': 'Hillshade Gray'}, 'imageFormat': 'png',
            'tileSize': 512, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 16,
            'attribution': 'ArcticDEM 2 m &copy; Polar Geospatial Center, CC BY 4.0'
        }
    },
    'fo_base': base('faroe', outlines, 13, 'DTM 10 m 2009 &copy; Umhvørvisstovan'),
}
add_bounds(terrain_layers, outlines)

layer_logic = {'faroe': {'13': ['fo_dem2', 'fo_base'], '0': ['fo_base']}}

country = {'id': 'FO', 'name': 'Färöer'}
base_relief = {'layers': ['fo_base'], 'name': 'Grundrelief', 'resolution': '10 m', 'source': 'Umhvørvisstovan via Mapterhorn'}
regions = [{'id': 'FO', 'name': 'Färöer (alle Inseln)', 'layers': ['fo_dem2'], 'resolution': '2 m', 'lidar': False,
            'source': 'ArcticDEM (Satellitenmodell, kein LiDAR)'}]
