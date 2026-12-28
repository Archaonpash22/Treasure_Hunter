# This module contains the terrain layer definitions and geographical bounds for the provinces of Turkey that lie (partly) in Europe.
# Checked 2026-12-28: no open terrain model finer than Copernicus GLO-30 found (light check).
# Borders: geoBoundaries ADM1 (OpenStreetMap 2021), CC BY-SA 2.0; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'TR-17': 'Çanakkale (mit Troja)',
    'TR-22': 'Edirne',
    'TR-34': 'Istanbul',
    'TR-39': 'Kırklareli',
    'TR-59': 'Tekirdağ',
}
globals().update(relief_only('turkey', 'TR', 'Türkei (Thrakien)', _REGIONS,
                             'kein offenes Geländemodell gefunden'))
