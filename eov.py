"""Hungarian national grid EOV (EPSG:23700) for heights that are only served well in that grid.

The WCS of Lechner Tudásközpont answers fast and undistorted only in EOV; dem_shade.py asks for the EOV box
around a tile and samples the answer at the tile's pixels.
"""
import math

import numpy as np

R_MERC = 6378137.0


def _ecef_shifted(lon, lat):
    """WGS84 degrees -> geocentric coordinates on the Hungarian datum HD72 (3-parameter shift)."""
    a, f = 6378137.0, 1 / 298.257223563
    e2 = f * (2 - f)
    lo, la = np.radians(lon), np.radians(lat)
    n = a / np.sqrt(1 - e2 * np.sin(la) ** 2)
    return (n * np.cos(la) * np.cos(lo) - 52.17, n * np.cos(la) * np.sin(lo) + 71.82,
            n * (1 - e2) * np.sin(la) + 14.9)


def from_lonlat(lon, lat):
    """(east, north) in EOV metres for arrays of WGS84 degrees (good to a few metres)."""
    x, y, z = _ecef_shifted(lon, lat)
    a, f = 6378160.0, 1 / 298.247167427   # GRS67
    e2 = f * (2 - f)
    e = math.sqrt(e2)
    p, lo = np.hypot(x, y), np.arctan2(y, x)
    la = np.arctan2(z, p * (1 - e2))
    for _ in range(5):
        n = a / np.sqrt(1 - e2 * np.sin(la) ** 2)
        la = np.arctan2(z + e2 * n * np.sin(la), p)
    # Oblique cylinder on the Gaussian sphere (the "Swiss" oblique Mercator).
    lon0, lat0, k0 = math.radians(19.0485718), math.radians(47.1443937), 0.99993
    s = math.sin(lat0)
    alpha = math.sqrt(1 + e2 * math.cos(lat0) ** 4 / (1 - e2))
    b0 = math.asin(s / alpha)
    radius = k0 * a * math.sqrt(1 - e2) / (1 - e2 * s * s)

    def iso(phi):
        return np.log(np.tan(np.pi / 4 + phi / 2)) - e / 2 * np.log((1 + e * np.sin(phi)) / (1 - e * np.sin(phi)))

    k = math.log(math.tan(math.pi / 4 + b0 / 2)) - alpha * iso(lat0)
    b = 2 * np.arctan(np.exp(alpha * iso(la) + k)) - np.pi / 2
    dl = alpha * (lo - lon0)
    bb = np.arcsin(math.cos(b0) * np.sin(b) - math.sin(b0) * np.cos(b) * np.cos(dl))
    ll = np.arcsin(np.cos(b) * np.sin(dl) / np.cos(bb))
    return 650000 + radius * ll, 200000 + radius * np.log(np.tan(np.pi / 4 + bb / 2))


def pixel_grid(bbox, n):
    """(east, north) of the pixel centres of an n x n tile with the Web-Mercator bbox."""
    minx, miny, maxx, maxy = bbox
    centres = (np.arange(n) + 0.5) * (maxx - minx) / n
    lon = np.degrees((minx + centres) / R_MERC)
    lat = np.degrees(2 * np.arctan(np.exp((maxy - centres) / R_MERC)) - np.pi / 2)
    return from_lonlat(*np.meshgrid(lon, lat))
