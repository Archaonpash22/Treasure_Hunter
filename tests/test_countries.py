"""Consistency of all country modules (no network): unique keys, regions, layers and borders fit together."""
import importlib
import json
import re
import unittest
from pathlib import Path

import numpy as np

import dem_shade

ROOT = Path(__file__).resolve().parent.parent
_MAIN = (ROOT / 'main.py').read_text(encoding='utf-8')
NAMES = re.findall(r"^    '(\w+)': \w+_assets,", _MAIN, re.M)


class CountryModules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = {n: importlib.import_module('assets.countries.europe.' + n) for n in NAMES}

    def test_all_are_registered(self):
        folder = ROOT / 'assets' / 'countries' / 'europe'
        files = {p.stem for p in folder.glob('*.py') if not p.stem.startswith('_')}
        self.assertEqual(files, set(NAMES))

    def test_keys_are_unique(self):
        layers, ids, outlines = [], [], []
        for m in self.modules.values():
            layers += list(m.terrain_layers)
            outlines += list(m.outlines)
            ids.append(m.country['id'] + ':country')
            ids += [r['id'] for r in m.regions]
        for keys in (layers, ids, outlines):
            self.assertEqual(sorted(keys), sorted(set(keys)))

    def test_regions_layers_and_borders_fit(self):
        for name, m in self.modules.items():
            with self.subTest(country=name):
                json.dumps(m.terrain_layers)
                self.assertIn(name, m.outlines)
                for region in m.regions:
                    self.assertIn(region['id'], m.outlines)
                    for key in region.get('layers', []):
                        # a layer may cover only a strip of a region, with an outline of its own (HU-GS-RAND)
                        self.assertTrue(any(c.startswith(region['id'])
                                            for c in m.terrain_layers[key]['options']['clipTo']), key)
                for key, info in m.terrain_layers.items():
                    self.assertTrue(set(info['options'].get('clipTo', [])) <= set(m.outlines), key)
                for steps in m.layer_logic.values():
                    for keys in steps.values():
                        self.assertTrue(set(keys if isinstance(keys, list) else [keys]) <= set(m.terrain_layers))


class MarginWithoutPosition(unittest.TestCase):
    def test_margin_is_cut_off(self):
        """An answer without position tags covers the tile plus its margin; the tile must be its middle."""
        import io
        from PIL import Image
        n, margin = 32, 4
        full = np.tile(np.arange(n + 2 * margin, dtype=np.float32), (n + 2 * margin, 1))
        buf = io.BytesIO()
        Image.fromarray(full).save(buf, 'TIFF')
        got = dem_shade._heights(buf.getvalue(), (0, 0, 320, 320), n, {'margin': margin})
        np.testing.assert_allclose(got[5], np.arange(margin, margin + n))


if __name__ == '__main__':
    unittest.main()
