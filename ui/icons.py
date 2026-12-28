"""Line icons (24x24, stroke only), tinted at runtime."""
from PyQt6.QtCore import QByteArray, QRectF, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

_PATHS = {
    'terrain': '<path d="M2.5 19.5 9 8.5l3.6 6.1L15 10.5l6.5 9z"/><path d="M7.1 11.8 9 13l1.4-1"/>',
    'map': '<path d="M9 4.5 3.5 6.8v13l5.5-2.3 6 2.3 5.5-2.3v-13L15 6.8z"/><path d="M9 4.5v13M15 6.8v13"/>',
    'sites': '<path d="M3 20.5h18M5 17.5h14M6.5 17.5v-7M10 17.5v-7M14 17.5v-7M17.5 17.5v-7M4 10.5h16L12 4.5z"/>',
    'pin': '<path d="M12 21s-6.5-5.7-6.5-11a6.5 6.5 0 0 1 13 0c0 5.3-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    'offline': '<path d="M12 3.5v10.5M7.5 9.5 12 14l4.5-4.5"/><path d="M4 15.5v3.5h16v-3.5"/>',
    'search': '<circle cx="10.8" cy="10.8" r="6.3"/><path d="m15.5 15.5 5 5"/>',
    'locate': '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
    'log': '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="m7.5 9.5 3 2.5-3 2.5M12.5 15h4"/>',
    'check': '<path d="m5.5 12.5 4 4L18.5 7.5"/>',
    'dash': '<path d="M6.5 12h11"/>',
    'chevron-right': '<path d="m9.5 6 6 6-6 6"/>',
    'chevron-down': '<path d="m6 9.5 6 6 6-6"/>',
    'trash': '<path d="M4.5 6.5h15M9.5 6.5V4.5h5v2M6.5 6.5l1 13h9l1-13M10.5 10v6M13.5 10v6"/>',
    'route': '<path d="M3.5 11 20.5 3.5 13 20.5l-2-7.5z"/>',
    'focus': '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
    'folder': '<path d="M3.5 6.5v12h17v-10h-8l-2-2.5h-7z"/>',
    'info': '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8v.2"/>',
    'close': '<path d="m6.5 6.5 11 11M17.5 6.5l-11 11"/>',
    'layers': '<path d="m12 4 8.5 4.5L12 13 3.5 8.5z"/><path d="m3.5 12.5 8.5 4.5 8.5-4.5"/><path d="m3.5 16.5 8.5 4.5 8.5-4.5"/>',
    'monument': '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6z"/><path d="M12 8v5M12 16.2v.2"/>',
    'analysis': '<path d="M3.5 18.5c2.5 0 3-3 5.5-3s3 3 5.5 3 3-3 5.5-3"/><path d="M3.5 12.5c2.5 0 3-3 5.5-3s3 3 5.5 3 3-3 5.5-3"/><circle cx="16.5" cy="5.5" r="2"/>',
    'more': '<circle cx="5.5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="18.5" cy="12" r="1.2"/>',
    'compass': '<circle cx="12" cy="12" r="9"/><path d="m15.6 8.4-2.2 5-5 2.2 2.2-5z"/>',
}

# Glyphs of the site types (keys of ui/sites.py TYPES): on the map in a badge coloured by epoch, in the
# site list tinted with the same colour.
SITE_GLYPHS = {
    'tumulus': '<path d="M2.5 18.5h19M4.5 18.5c1-6.5 4-10 7.5-10s6.5 3.5 7.5 10"/><path d="M10 18.5v-3.5h4v3.5"/>',
    'megalith': '<path d="M3.5 9.5 5.5 5.5h13l2 4z"/><path d="M7 9.5V19M17 9.5V19M3.5 19h17"/>',
    'cemetery': '<path d="M7 20V9.5a5 5 0 0 1 10 0V20M3.5 20h17M12 9v6M9.8 11.2h4.4"/>',
    'viereckschanze': '<path d="M9.5 20H4V4h16v16h-5.5"/><path d="M9.5 16H8V8h8v8h-1.5"/>',
    'oppidum': '<path d="M9 20.5 3.5 16 3 9l5-5.5h8L21 9l-.5 7-5.5 4.5"/><path d="M8.5 15.5v-4L12 8.5l3.5 3v4z"/>',
    'hillfort': '<path d="M9 20a8.5 8.5 0 1 1 6 0"/><path d="M10.5 15.7a4 4 0 1 1 3 0"/>',
    'castle_site': '<path d="M2.5 19.5c4 0 4-6.5 7-6.5h5c3 0 3 6.5 7 6.5z"/><path stroke-dasharray="2.4 2.6" d="M9 12.5V4.5h6v8"/>',
    'castle': '<path d="M5 20V5h3.2v2.8h2.2V5h3.2v2.8h2.2V5H19v15z"/><path d="M10 20v-4a2 2 0 0 1 4 0v4"/>',
    'roman_fort': '<rect x="3" y="5.5" width="18" height="13" rx="3.5"/><path d="M12 5.5v13M3 12h18"/>',
    'villa_rustica': '<path d="M3 11 12 4.5 21 11M5 10v9.5h14V10"/><path d="M9.5 19.5v-6M14.5 19.5v-6M9.5 13.5h5"/>',
    'road': '<path d="M5 20.5 9.5 3.5M19 20.5 14.5 3.5M12 4.5v2.5M12 10.5v3M12 17v3.5"/>',
    'settlement': '<path d="M2.5 19.5v-7l4.7-4 4.8 4v7z"/><path d="M11 8.5 15.7 4.5l5.8 5v10H12"/>',
    'sanctuary': '<path d="M3.5 9.5 12 4l8.5 5.5zM6.5 9.5V18M12 9.5V18M17.5 9.5V18M3.5 20h17"/>',
    'deserted_village': '<path stroke-dasharray="3 3" d="M5 19.5V11l7-6.5 7 6.5v8.5z"/><path d="m9.5 12.5 5 5M14.5 12.5l-5 5"/>',
    'mining': '<path d="M5 20 15.5 9.5M19 20 8.5 9.5"/><path d="m12.5 6.5 6 6M11.5 6.5l-6 6" stroke-width="3.6"/>',
    'hoard': '<path d="M7.5 11h9M8.5 11c-5 3.5-4 9.5 0 9.5h7c4 0 5-6 0-9.5"/><circle cx="9.2" cy="6.5" r="1.7"/><circle cx="14.8" cy="6.5" r="1.7"/><circle cx="12" cy="3.7" r="1.2"/>',
    'coin_find': '<circle cx="12" cy="12" r="8.5"/><path d="M14.8 8.8a4.2 4.2 0 1 0 0 6.4"/>',
    'sconce': '<path d="M3 3l5.5 2.5h7L21 3l-2.5 5.5v7L21 21l-5.5-2.5h-7L3 21l2.5-5.5v-7z"/>',
    'landwehr': '<path d="M3.5 20V8l2-3.5 2 3.5v12M10 20V8l2-3.5L14 8v12M16.5 20V8l2-3.5 2 3.5v12M2.5 14h19"/>',
    'hollow_way': '<path d="M2 7.5h3.5C9 7.5 8.5 18 12 18s3-10.5 6.5-10.5H22"/><path d="M12 4v2.5M12 10v2.5"/>',
    'battlefield': '<path d="M4.5 3.5 17 16M19.5 3.5 7 16M13.5 18.5l5-5M10.5 18.5l-5-5M16.5 16l4 4.5M7.5 16l-4 4.5"/>',
    'bunker': '<path d="M2.5 18.5V14c0-4.5 4-8 9.5-8s9.5 3.5 9.5 8v4.5z"/><path d="M7.5 13.5h9" stroke-width="3"/>',
    'archaeological_site': '<path d="M3.5 20.5 6.5 10l7.5 7.5z"/><path d="M10.2 13.8 13.5 10.5 13 8l3.5-3.5"/><path d="m16 5 4-1.5" stroke-width="3"/>',
}
_PATHS.update({f'site-{key}': glyph for key, glyph in SITE_GLYPHS.items()})


def svg(name, color, stroke=1.7):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">'
            f'{_PATHS[name]}</svg>')


def pixmap(name, color, size=18, stroke=1.7, ratio=2.0):
    renderer = QSvgRenderer(QByteArray(svg(name, color, stroke).encode()))
    pm = QPixmap(int(size * ratio), int(size * ratio))
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    renderer.render(painter, QRectF(0, 0, pm.width(), pm.height()))
    painter.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def icon(name, color, active_color=None, size=18, stroke=1.7):
    """Icon in `color`; `active_color` is used when the button is checked."""
    ic = QIcon()
    ic.addPixmap(pixmap(name, color, size, stroke), QIcon.Mode.Normal, QIcon.State.Off)
    ic.addPixmap(pixmap(name, active_color or color, size, stroke), QIcon.Mode.Normal, QIcon.State.On)
    return ic


def write_svg_files(folder, colors):
    """SVG files for stylesheet images (checkbox marks, tree arrows); returns {name: path}."""
    import os
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for key, (name, color, stroke) in colors.items():
        path = os.path.join(folder, key + '.svg')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(svg(name, color, stroke))
        paths[key] = path.replace('\\', '/')
    return paths
