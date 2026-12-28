# This module contains the terrain layer definitions and geographical bounds for North Macedonia.
# Checked 2026-12-28: the agency (katastar.gov.mk) has LiDAR for part of the country and sells it; its servers did not
# answer from here, so an open service cannot be ruled out: check again.
# Borders: OpenStreetMap contributors, ODbL; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
}
globals().update(relief_only('north_macedonia', 'MK', 'Nordmazedonien', _REGIONS,
                             ''))
