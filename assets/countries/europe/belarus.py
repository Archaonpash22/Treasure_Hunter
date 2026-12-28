# This module contains the terrain layer definitions and geographical bounds for Belarus.
# Checked 2026-12-28 (civil open data catalogues only): no open terrain model finer than Copernicus GLO-30.
# Borders: geoBoundaries ADM1 (CIESIN 2005, coarse), CC BY 3.0; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'BY-BR': 'Brest',
    'BY-HO': 'Homel',
    'BY-HR': 'Hrodna',
    'BY-MA': 'Mahiljou',
    'BY-MI': 'Minsk (Gebiet)',
    'BY-HM': 'Minsk (Stadt)',
    'BY-VI': 'Wizebsk',
}
globals().update(relief_only('belarus', 'BY', 'Belarus', _REGIONS,
                             'kein offenes Geländemodell'))
