# This module contains the terrain layer definitions and geographical bounds for Serbia.
# Checked 2026-12-28: the geodetic authority RGZ has 1 m LiDAR for flood areas (Tisza ~2,000 km2, more in progress) and
# issues it against fees; its geoportal did not answer from here: check again.
# Borders: geoBoundaries ADM1 (OpenStreetMap 2017), ODbL; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'RS-00': 'Belgrad',
    'RS-14': 'Bor',
    'RS-11': 'Braničevo',
    'RS-23': 'Jablanica',
    'RS-09': 'Kolubara',
    'RS-08': 'Mačva',
    'RS-02': 'Mittelbanat',
    'RS-17': 'Moravica',
    'RS-20': 'Nišava',
    'RS-01': 'Nordbatschka',
    'RS-03': 'Nordbanat',
    'RS-24': 'Pčinja',
    'RS-22': 'Pirot',
    'RS-10': 'Podunavlje',
    'RS-13': 'Pomoravlje',
    'RS-19': 'Rasina',
    'RS-18': 'Raška',
    'RS-12': 'Šumadija',
    'RS-06': 'Südbatschka',
    'RS-04': 'Südbanat',
    'RS-07': 'Syrmien',
    'RS-21': 'Toplica',
    'RS-05': 'Westbatschka',
    'RS-15': 'Zaječar',
    'RS-16': 'Zlatibor',
}
globals().update(relief_only('serbia', 'RS', 'Serbien', _REGIONS,
                             'LiDAR 1 m nur für Hochwassergebiete und gegen Gebühr (RGZ)'))
