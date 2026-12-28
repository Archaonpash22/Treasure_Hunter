"""Shared parts of the country modules added from 2026-12-28 on (older modules spell this out themselves)."""
import json
import os

MAPTERHORN = 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp'


def load_outlines(country):
    """{code: [[lat, lon] rings]} of a country's regions and of the country itself."""
    with open(os.path.join(os.path.dirname(__file__), country + '_regions.json'), encoding='utf-8') as f:
        return json.load(f)


def region_ids(outlines, country):
    return sorted(k for k in outlines if k != country)


def box(outlines, codes, margin=0.01):
    pts = [pt for code in codes for ring in outlines[code] for pt in ring]
    return [[round(min(p[0] for p in pts) - margin, 4), round(min(p[1] for p in pts) - margin, 4)],
            [round(max(p[0] for p in pts) + margin, 4), round(max(p[1] for p in pts) + margin, 4)]]


def add_bounds(terrain_layers, outlines):
    """Bounding boxes from the outlines (the page skips layers out of view); a layer's own 'bounds' stay."""
    for info in terrain_layers.values():
        info['options'].setdefault('bounds', box(outlines, info['options']['clipTo']))


def mapterhorn(codes, max_native, attribution, **options):
    """Heights from Mapterhorn, shaded by the app. max_native: app zoom = Mapterhorn zoom + 1."""
    return {
        'type': 'dem_terrarium',
        'url': MAPTERHORN,
        'options': {
            'clipTo': codes, 'transparentNoData': True, 'tileSize': 512, 'retryBlank': False,
            'maxZoom': 20, 'maxNativeZoom': max_native,
            'attribution': attribution + ' via &copy; Mapterhorn (Schummerung berechnet)', **options
        }
    }


def base(country, outlines, max_native=13, attribution='Copernicus GLO-30 &copy; DLR/Airbus'):
    """The relief under all regional layers; by default Copernicus GLO-30 (30 m, a surface model)."""
    return mapterhorn([country], max_native, attribution, fallbackFor=region_ids(outlines, country), fallbackFrom=99)


GLO30 = {'name': 'Grundrelief', 'resolution': '30 m', 'source': 'Copernicus via Mapterhorn'}


def esri_hillshade(codes, **options):
    """Esri World Hillshade: holds the national 1 m LiDAR models of Latvia and Lithuania and Denmark's DHM, shown at
    about 1.4 m per pixel. Not open data: only viewed live, never stored or downloaded in bulk. Where it has no data
    it answers with a grey picture of exactly 2521 bytes. Very pale, therefore stretched."""
    return {
        'url': 'https://services.arcgisonline.com/arcgis/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}',
        'options': {
            'clipTo': codes, 'grayscale': True, 'stretch': [244, 5, 190], 'noDataSize': 2521, 'noStore': True,
            'noBulk': True, 'retryBlank': False, 'maxZoom': 20, 'maxNativeZoom': 16,
            'attribution': 'World Hillshade: Esri, Airbus DS, USGS, NGA, NASA, CGIAR, NCEAS, NLS, OS, NMA, '
                           'Geodatastyrelsen, GSA, FEMA, Intermap and the GIS user community', **options
        }
    }


def relief_only(country, ident, name, regions, note):
    """Everything a module needs for a country without any open fine terrain model (Copernicus GLO-30 only)."""
    outlines = load_outlines(country)
    key = country + '_glo30'
    layers = {key: base(country, outlines)}
    add_bounds(layers, outlines)
    return {
        'outlines': outlines, 'bounds': {country: box(outlines, [country])}, 'terrain_layers': layers,
        'layer_logic': {country: {'0': [key]}}, 'country': {'id': ident, 'name': name},
        'base_relief': {'layers': [key], **GLO30},
        'regions': [{'id': k, 'name': n, 'layers': [], 'resolution': '30 m', 'note': note} for k, n in regions.items()],
    }
