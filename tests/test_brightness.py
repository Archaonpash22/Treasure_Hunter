"""Brightness slider: main list and analysis tab stay in step; the page dims nothing on its own any more."""
import os
import unittest
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import PyQt6.QtWebEngineWidgets  # noqa: F401  (must come before the QApplication)
from PyQt6.QtWidgets import QApplication

from ui.panels import BrightnessRow

APP = QApplication.instance() or QApplication([])


class Brightness(unittest.TestCase):
    def test_two_sliders_follow_each_other(self):
        a, b, seen = BrightnessRow(100), BrightnessRow(100), []
        a.changed.connect(b.slider.setValue)
        b.changed.connect(a.slider.setValue)
        a.changed.connect(seen.append)
        b.slider.setValue(180)
        self.assertEqual((a.slider.value(), a.label.text(), seen), (180, '180 %', [180]))

    def test_map_container_is_not_filtered(self):
        source = (Path(__file__).resolve().parent.parent / 'map_widget.py').read_text(encoding='utf-8')
        self.assertNotIn('mapContainer.style.filter', source)


if __name__ == '__main__':
    unittest.main()
