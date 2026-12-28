# This module contains the terrain layer definitions and geographical bounds for Guernsey.
# Checked 2026-12-28: no open LiDAR found (Digimap shows only maps and aerial photos).
# Borders: geoBoundaries ADM0, CC BY 4.0; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'GG': 'Guernsey, Alderney, Sark',
}
globals().update(relief_only('guernsey', 'GG', 'Guernsey', _REGIONS,
                             'kein offenes LiDAR gefunden'))
