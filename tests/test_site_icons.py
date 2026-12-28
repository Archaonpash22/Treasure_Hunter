import unittest
import xml.etree.ElementTree as ET

from assets import map_assets
from map_widget import embed_icon
from ui import icons, sites


class SiteIconTest(unittest.TestCase):
    def test_every_site_type_has_its_own_wellformed_glyph(self):
        self.assertEqual(set(icons.SITE_GLYPHS), set(sites.TYPES))
        self.assertEqual(len(set(icons.SITE_GLYPHS.values())), len(sites.TYPES))
        for key in sites.TYPES:
            ET.fromstring(icons.svg(f'site-{key}', '#ffffff'))

    def test_map_records_carry_the_type(self):
        rec = sites.for_map([{'name': 'x', 'lat': 1, 'lon': 2, 'epoch': ['roman'], 'type': 'road'}])[0]
        self.assertEqual(rec['y'], 'road')

    def test_map_icons_are_embedded(self):
        for key, icon in map_assets.icons.items():
            self.assertTrue(embed_icon(icon)['iconUrl'].startswith('data:image/svg+xml'), key)


if __name__ == '__main__':
    unittest.main()
