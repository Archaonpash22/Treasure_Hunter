"""The label switches: panel and page script know the same groups, 'Alles' switches all of them."""
import os
import re
import unittest
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import PyQt6.QtWebEngineWidgets  # noqa: F401  (must come before the QApplication, other tests need it)
from PyQt6.QtWidgets import QApplication

from ui.panels import BASE_MAPS, LABEL_GROUPS, SATELLITE_MAP, LabelSection

ROOT = Path(__file__).resolve().parent.parent
APP = QApplication.instance() or QApplication([])


class SatelliteLabels(unittest.TestCase):
    def test_groups_match_the_script(self):
        script = (ROOT / 'assets/js/satellite_labels.js').read_text(encoding='utf-8')
        block = script.split('const GROUPS = {')[1].split('};')[0]
        self.assertEqual(re.findall(r'^\s+(\w+): \[', block, re.M), [k for k, _ in LABEL_GROUPS])
        drawn = set(re.findall(r"(?:line|label)\('([\w-]+)'", script))
        self.assertEqual(drawn, set(re.findall(r"'([\w-]+)'", block)))

    def test_base_map_exists(self):
        self.assertIn(SATELLITE_MAP, [n for n, _ in BASE_MAPS])
        self.assertIn(f"baseLayers['{SATELLITE_MAP}']", (ROOT / 'map_widget.py').read_text(encoding='utf-8'))

    def test_switches(self):
        s, seen = LabelSection(['peaks']), []
        s.hidden_changed.connect(seen.append)
        self.assertEqual(s.hidden(), ['peaks'])
        s.all.click()
        self.assertEqual(seen[-1], [])
        self.assertTrue(s.all.isChecked())
        s.all.click()
        self.assertEqual(len(seen[-1]), len(LABEL_GROUPS))
        s.boxes['countries'].click()
        self.assertNotIn('countries', seen[-1])


if __name__ == '__main__':
    unittest.main()
