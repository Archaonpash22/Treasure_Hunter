# This module contains the terrain layer definitions and geographical bounds for Ukraine.
# Checked 2026-12-28 (civil open data catalogues only): no open terrain model finer than Copernicus GLO-30.
# Borders: geoBoundaries ADM1 (OpenStreetMap 2017), ODbL; fitted to the neighbouring countries of the app.
from ._common import relief_only

_REGIONS = {
    'UA-63': 'Charkiw',
    'UA-65': 'Cherson',
    'UA-68': 'Chmelnyzkyj',
    'UA-12': 'Dnipropetrowsk',
    'UA-14': 'Donezk',
    'UA-26': 'Iwano-Frankiwsk',
    'UA-35': 'Kirowohrad',
    'UA-43': 'Krim',
    'UA-32': 'Kyjiw (Oblast)',
    'UA-30': 'Kyjiw (Stadt)',
    'UA-09': 'Luhansk',
    'UA-46': 'Lwiw (Lemberg)',
    'UA-48': 'Mykolajiw',
    'UA-51': 'Odessa',
    'UA-53': 'Poltawa',
    'UA-56': 'Riwne',
    'UA-23': 'Saporischschja',
    'UA-18': 'Schytomyr',
    'UA-40': 'Sewastopol',
    'UA-59': 'Sumy',
    'UA-61': 'Ternopil',
    'UA-21': 'Transkarpatien',
    'UA-71': 'Tscherkassy',
    'UA-74': 'Tschernihiw',
    'UA-77': 'Tscherniwzi (Czernowitz)',
    'UA-05': 'Winnyzja',
    'UA-07': 'Wolhynien',
}
globals().update(relief_only('ukraine', 'UA', 'Ukraine', _REGIONS,
                             'kein offenes Geländemodell'))
