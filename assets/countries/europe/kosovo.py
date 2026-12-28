# This module contains the terrain layer definitions and geographical bounds for Kosovo.
# Checked 2026-12-28: the cadastral agency shows a DTM hillshade 2024 (~2.5 m, photogrammetric) on its web map, but only
# through that page's internal proxy; it is no published service and the data are sold per km2: not used.
# Borders: geoBoundaries ADM1 (OpenStreetMap), CC BY-SA 2.0; own region keys; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'XK-FER': 'Ferizaj',
    'XK-GJA': 'Gjakova',
    'XK-GJI': 'Gjilan',
    'XK-MIT': 'Mitrovica',
    'XK-PEJ': 'Peja',
    'XK-PRI': 'Prishtina',
    'XK-PRZ': 'Prizren',
}
globals().update(relief_only('kosovo', 'XK', 'Kosovo', _REGIONS,
                             'Geländemodell 2024 nicht frei (Katasterbehörde verkauft es)'))
