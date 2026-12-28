# This module contains the terrain layer definitions and geographical bounds for the Isle of Man.
# Checked 2026-12-28: the LiDAR of 2013 (0.5-2 m) is only sold (Bluesky / Isle of Man Government).
# Borders: geoBoundaries ADM0, CC BY 4.0; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'IM': 'Isle of Man (Insel)',
}
globals().update(relief_only('isle_of_man', 'IM', 'Isle of Man', _REGIONS,
                             'LiDAR 2013 wird nur verkauft'))
