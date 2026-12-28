"""Ready-made tile caches in a national grid, redrawn as Web-Mercator tiles (layer type 'grid_tiles').

Some agencies publish their hillshade only as tiles in their own Transverse Mercator grid (Slovenia: EPSG:3794).
For one map tile the needed source tiles are fetched, put together and sampled at the position of every pixel.

Layer options: 'tm' (lat0, lon0, k, false easting, false northing; GRS80), 'gridOrigin' (x, y of the top-left corner),
'gridLevels' {level: metres per pixel}; the url has {z}, {x} (column) and {y} (row).
"""
import io
import math
from concurrent.futures import ThreadPoolExecutor

try:
    import numpy as np
    from PIL import Image
except ImportError:
    np = None
    Image = None

R = 6378137.0
GRS80_A, GRS80_F = 6378137.0, 1 / 298.257222101
SOURCE_SIZE = 256
_pool = ThreadPoolExecutor(max_workers=6, thread_name_prefix='grid-tiles')


def tm_from_lonlat(lon, lat, tm):
    """Transverse Mercator (Krueger series, below 1 mm error inside a zone); degrees in, metres out."""
    lat0, lon0, k0, fe, fn = tm
    n = GRS80_F / (2 - GRS80_F)
    a = GRS80_A / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64)
    alpha = (n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16, 13 * n ** 2 / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    e = 2 * math.sqrt(n) / (1 + n)

    def forward(phi, lam):
        t = np.sinh(np.arctanh(np.sin(phi)) - e * np.arctanh(e * np.sin(phi)))
        xi = np.arctan2(t, np.cos(lam))
        eta = np.arcsinh(np.sin(lam) / np.sqrt(t * t + np.cos(lam) ** 2))
        x = eta + sum(c * np.cos(2 * j * xi) * np.sinh(2 * j * eta) for j, c in enumerate(alpha, 1))
        y = xi + sum(c * np.sin(2 * j * xi) * np.cosh(2 * j * eta) for j, c in enumerate(alpha, 1))
        return a * x, a * y

    x, y = forward(np.radians(lat), np.radians(lon - lon0))
    y0 = forward(np.radians(np.float64(lat0)), np.float64(0.0))[1]
    return fe + k0 * x, fn + k0 * (y - y0)


def pixel_grid(bbox, size, tm):
    """Grid coordinates of the pixel centres of a size x size Web-Mercator tile."""
    minx, miny, maxx, maxy = bbox
    step = (maxx - minx) / size
    xs = minx + (np.arange(size) + 0.5) * step
    ys = maxy - (np.arange(size) + 0.5) * step
    lon = np.degrees(xs / R)[None, :]
    lat = np.degrees(2 * np.arctan(np.exp(ys / R)) - np.pi / 2)[:, None]
    lon, lat = np.broadcast_arrays(lon, lat)
    return tm_from_lonlat(lon, lat, tm)


def pick_level(levels, metres):
    """Coarsest level that still has at least the detail of the map pixels (else the finest)."""
    fine = [lv for lv, res in levels.items() if res <= metres * 1.15]
    return min(fine) if fine else max(levels)


def render(info, bbox, size, session):
    """PNG/JPEG bytes of one map tile, None where the source has nothing; raises on network errors."""
    opts = info['options']
    levels = {int(k): float(v) for k, v in opts['gridLevels'].items()}
    ox, oy = opts['gridOrigin']
    east, north = pixel_grid(bbox, size, opts['tm'])
    metres = abs(east[size // 2, -1] - east[size // 2, 0]) / (size - 1)
    level = pick_level(levels, metres)
    res = levels[level]
    cols, rows = (east - ox) / res - 0.5, (oy - north) / res - 0.5
    x0, x1 = int(cols.min() // SOURCE_SIZE), int((cols.max() + 1) // SOURCE_SIZE)
    y0, y1 = int(rows.min() // SOURCE_SIZE), int((rows.max() + 1) // SOURCE_SIZE)
    if (x1 - x0 + 1) * (y1 - y0 + 1) > 36:
        raise ValueError('zoom too small for this tile cache')

    def fetch(xy):
        url = info['url'].replace('{z}', str(level)).replace('{x}', str(xy[0])).replace('{y}', str(xy[1]))
        r = session.get(url, timeout=(10, 60))
        if r.status_code == 404:   # outside the covered area
            return xy, None
        if r.status_code != 200:
            raise ValueError(f'upstream {r.status_code}')
        if 'text/' in r.headers.get('Content-Type', ''):   # Albania: an HTML page for tiles it does not have
            return xy, None
        return xy, Image.open(io.BytesIO(r.content)).convert('LA')

    wanted = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    mosaic = Image.new('LA', ((x1 - x0 + 1) * SOURCE_SIZE, (y1 - y0 + 1) * SOURCE_SIZE), (0, 0))
    found = False
    for (x, y), img in _pool.map(fetch, wanted):
        if img is not None:
            mosaic.paste(img, ((x - x0) * SOURCE_SIZE, (y - y0) * SOURCE_SIZE))
            found = True
    if not found:
        return None
    a = np.asarray(mosaic, dtype=np.float32)
    alpha = a[..., 1] / 255
    grey = a[..., 0] * alpha
    cols, rows = cols - x0 * SOURCE_SIZE, rows - y0 * SOURCE_SIZE
    c0 = np.clip(np.floor(cols).astype(int), 0, a.shape[1] - 2)
    r0 = np.clip(np.floor(rows).astype(int), 0, a.shape[0] - 2)
    fc, fr = np.clip(cols - c0, 0, 1), np.clip(rows - r0, 0, 1)

    def sample(v):
        return ((v[r0, c0] * (1 - fc) + v[r0, c0 + 1] * fc) * (1 - fr)
                + (v[r0 + 1, c0] * (1 - fc) + v[r0 + 1, c0 + 1] * fc) * fr)

    cover = sample(alpha)
    value = np.where(cover > 0.01, sample(grey) / np.maximum(cover, 0.01), 0)
    out = Image.fromarray(np.clip(value + 0.5, 0, 255).astype(np.uint8), 'L')
    buf = io.BytesIO()
    if cover.min() > 0.99:
        out.save(buf, 'JPEG', quality=90)
    else:
        Image.merge('LA', (out, Image.fromarray(np.clip(cover * 255, 0, 255).astype(np.uint8), 'L'))).save(buf, 'PNG')
    return buf.getvalue()
