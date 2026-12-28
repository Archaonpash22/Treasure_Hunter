"""Registered sites: which countries are shown, and the loader's conversion, cache and fallback."""
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock

import monuments


class Monuments(unittest.TestCase):
    def test_follows_the_lidar_ticks(self):
        self.assertEqual(monuments.countries_of(['HR-18', 'DE-BY']), ['HR'])
        self.assertEqual(monuments.countries_of(['SI:base', 'HR:base']), ['HR', 'SI'])
        self.assertEqual(monuments.countries_of(['HU-GS']), [])

    def test_dating_in_german(self):
        self.assertEqual(monuments._dating_de('4. st. p.n.e. - 5. st. n.e.'), '4. Jh. v. Chr. - 5. Jh. n. Chr.')

    def test_croatia_is_converted_and_kept_when_the_service_fails(self):
        answer = {'features': [{'properties': {'naziv': 'Gradina', 'datacija': '1. st. n.e.', 'registarski_broj': 'Z-1'},
                                'geometry': {'type': 'MultiPolygon', 'coordinates': [[[[1531907.0, 5670000.0]] * 4]]}}]}
        session = MagicMock()
        session.get.return_value.json.return_value = answer
        with tempfile.TemporaryDirectory() as d:
            feature = json.loads(monuments.load('HR', d, session))['features'][0]
            lon, lat = feature['geometry']['coordinates'][0][0][0]
            self.assertAlmostEqual(lon, 13.7613, 3)
            self.assertTrue(45 < lat < 46)
            self.assertEqual(feature['properties']['number'], 'Z-1')
            os.utime(os.path.join(d, '_monuments', 'HR.json'), (0, 0))   # too old: asks again, service is down
            session.get.side_effect = OSError('down')
            self.assertIn(b'Gradina', monuments.load('HR', d, session))


if __name__ == '__main__':
    unittest.main()
