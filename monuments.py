"""Registered archaeological sites of whole countries, drawn like Bavaria's ground monuments.

Each country is fetched once as a whole from the authority's own download service, kept on disk for a week and
handed to the map page as GeoJSON. If the service is down, the last copy stays in use. Sources and terms:
docs/research/bodendenkmaeler/.
"""
import json
import math
import os
import re
import threading
import time

MAX_AGE = 7 * 24 * 3600
NAMES = {'HR': 'Kroatien', 'SI': 'Slowenien'}
_R = 6378137.0

_HR_URL = 'https://geoportal.kulturnadobra.hr/servisi/grafika/ProtectedSites/wfs'
_HR_KIND = {'kopnena arheološka zona/nalazište': 'Fundstelle an Land',
            'podvodna arheološka zona/nalazište': 'Fundstelle unter Wasser'}
_SI_URL = 'https://geohub.gov.si/ags/rest/services/MK/ISKD_EVRD/MapServer'
# Sites, plus archaeological heritage protected as a monument; not the mere surroundings ("vplivno območje").
_SI_WHERE = "REZIM='arheološko najdišče' OR (TIP='arheološka dediščina' AND REZIM NOT LIKE 'vplivno%')"


def countries_of(enabled_ids):
    """Countries with a source here that have at least one LiDAR entry ticked ('HR-18', 'HR:base')."""
    chosen = {re.split('[-:]', i)[0] for i in enabled_ids}
    return [c for c in NAMES if c in chosen]


def _dating_de(text):
    """'1. st. n.e. - 7. st. n.e.' -> '1. Jh. n. Chr. - 7. Jh. n. Chr.'"""
    text = re.sub(r'\bp\.\s?n\.\s?e\.', 'v. Chr.', text or '')
    text = re.sub(r'\bn\.\s?e\.', 'n. Chr.', text)
    return re.sub(r'\btis\.', 'Jt.', re.sub(r'\bst\.', 'Jh.', text))


def _to_lonlat(x, y):
    return [round(math.degrees(x / _R), 6), round(math.degrees(2 * math.atan(math.exp(y / _R)) - math.pi / 2), 6)]


def _feature(geometry, **props):
    return {'type': 'Feature', 'geometry': geometry,
            'properties': {k: str(v).strip() for k, v in props.items() if v and str(v).strip() not in ('', '-')}}


def _croatia(session):
    # In metres: asked for in degrees, the server rounds to two decimals (about 1 km).
    r = session.get(_HR_URL, timeout=(10, 90), params={
        'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'srsName': 'EPSG:3857',
        'typeNames': 'RKD_MK_INSPIRE:PS.ProtectedSitesArchaeological', 'outputFormat': 'application/json'})
    r.raise_for_status()
    out = []
    for f in r.json()['features']:
        p, g = f['properties'], f.get('geometry')
        if not g:
            continue
        polygons = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        geometry = {'type': 'MultiPolygon',
                    'coordinates': [[[_to_lonlat(*pt[:2]) for pt in ring] for ring in poly] for poly in polygons]}
        out.append(_feature(geometry, name=p.get('naziv'), number=p.get('registarski_broj'), place=p.get('adresa') or p.get('grad'),
                            kind=_HR_KIND.get(p.get('klasifikacija'), 'Fundstelle an Land und unter Wasser'),
                            dating=_dating_de(p.get('datacija')), text=p.get('opis'),
                            status='vorläufig geschützt' if 'rivremeno' in (p.get('status_zastite') or '') else 'geschützt'))
    return out


def _slovenia(session):
    r = session.get(_SI_URL, params={'f': 'json'}, timeout=(10, 60))
    r.raise_for_status()
    # The layer number is assigned by the server and may change; the service holds only this register.
    layer = max(entry['id'] for entry in r.json()['layers'])
    out, offset = [], 0
    while True:
        r = session.post(f'{_SI_URL}/{layer}/query', timeout=(10, 90), data={
            'f': 'json', 'where': _SI_WHERE, 'outSR': 4326, 'geometryPrecision': 6, 'maxAllowableOffset': 0.00001,
            'outFields': 'OBJECTID,ESD,IME,REZIM,REZIMPOVEZ,GESLA,OPIS,DATACIJA,NASELJE,OBCINA',
            'orderByFields': 'OBJECTID', 'resultOffset': offset, 'resultRecordCount': 1000})
        r.raise_for_status()
        page = r.json()
        if 'error' in page:
            raise ValueError(page['error'].get('message') or 'Fehler des Dienstes')
        for f in page['features']:
            p, rings = f['attributes'], (f.get('geometry') or {}).get('rings')
            if not rings:
                continue
            place = ', '.join(dict.fromkeys(x.title() for x in (p.get('NASELJE'), p.get('OBCINA')) if x))
            out.append(_feature({'type': 'Polygon', 'coordinates': rings}, name=p.get('IME'),
                                number=int(p['ESD']) if p.get('ESD') else None, place=place, kind=p.get('GESLA'),
                                dating=p.get('DATACIJA'), text=p.get('OPIS'), link=p.get('REZIMPOVEZ'),
                                status='Denkmal' if 'spomenik' in (p.get('REZIM') or '') else 'archäologische Fundstelle'))
        offset += len(page['features'])
        if not page['features'] or not page.get('exceededTransferLimit'):
            return out


SOURCES = {'HR': _croatia, 'SI': _slovenia}
_locks = {code: threading.Lock() for code in SOURCES}


def load(code, cache_dir, session):
    """GeoJSON bytes of one country; raises when there is neither a service nor an older copy."""
    path = os.path.join(cache_dir, '_monuments', f'{code}.json')
    with _locks[code]:
        have = os.path.isfile(path)
        if not have or time.time() - os.path.getmtime(path) > MAX_AGE:
            try:
                features = SOURCES[code](session)
                if not features:
                    raise ValueError('keine Fundstellen erhalten')
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path + '.tmp', 'w', encoding='utf-8') as f:
                    json.dump({'type': 'FeatureCollection', 'features': features}, f, ensure_ascii=False, separators=(',', ':'))
                os.replace(path + '.tmp', path)
            except Exception:
                if not have:
                    raise
        with open(path, 'rb') as f:
            return f.read()
