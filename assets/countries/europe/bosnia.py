# This module contains the terrain layer definitions and geographical bounds for Bosnia and Herzegovina.
# Checked 2026-12-28: a nationwide LiDAR survey is being verified (news of August 2026). The geoportal of the Republika
# Srpska (geoportal.rgurs.org) already lists terrain models of 20 cm, 50 cm and 1 m but refuses them: check again,
# this is the most promising gap in the Balkans. The Federation offers 5 m only with registration.
# Borders: OpenStreetMap contributors, ODbL; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'BA-BRC': 'Brčko-Distrikt',
    'BA-BIH': 'Föderation Bosnien und Herzegowina',
    'BA-SRP': 'Republika Srpska',
}
globals().update(relief_only('bosnia', 'BA', 'Bosnien und Herzegowina', _REGIONS,
                             'landesweites LiDAR in Prüfung, noch nicht offen (Stand 12/2026)'))
