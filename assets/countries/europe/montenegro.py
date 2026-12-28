# This module contains the terrain layer definitions and geographical bounds for Montenegro.
# Checked 2026-12-28: no sign of a national LiDAR model; geoportal.co.me did not answer from here.
# Borders: geoBoundaries ADM1 (OpenStreetMap 2017), ODbL; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'ME-01': 'Andrijevica',
    'ME-02': 'Bar',
    'ME-03': 'Berane',
    'ME-04': 'Bijelo Polje',
    'ME-05': 'Budva',
    'ME-06': 'Cetinje',
    'ME-07': 'Danilovgrad',
    'ME-22': 'Gusinje',
    'ME-08': 'Herceg Novi',
    'ME-09': 'Kolašin',
    'ME-10': 'Kotor',
    'ME-11': 'Mojkovac',
    'ME-12': 'Nikšić',
    'ME-23': 'Petnjica',
    'ME-13': 'Plav',
    'ME-14': 'Pljevlja',
    'ME-15': 'Plužine',
    'ME-16': 'Podgorica',
    'ME-17': 'Rožaje',
    'ME-18': 'Šavnik',
    'ME-19': 'Tivat',
    'ME-20': 'Ulcinj',
    'ME-21': 'Žabljak',
}
globals().update(relief_only('montenegro', 'ME', 'Montenegro', _REGIONS,
                             'kein offenes Geländemodell gefunden (Geoportal nicht erreichbar)'))
