"""Commands sent to the page must never hand a page object back: Qt would copy the whole map (endless with MapLibre)."""
import unittest
from unittest.mock import MagicMock

from map_widget import MapWidget


class RunJs(unittest.TestCase):
    def test_result_is_dropped_without_callback(self):
        widget = MagicMock()
        MapWidget.run_js(widget, "window.setView(1, 2, 3);  // comment")
        script = widget.web_view.page().runJavaScript.call_args.args[0]
        self.assertTrue(script.endswith("\n;null;"))

    def test_callback_still_gets_its_value(self):
        widget, callback = MagicMock(), MagicMock()
        MapWidget.run_js(widget, "1 + 1", callback)
        widget.web_view.page().runJavaScript.assert_called_once_with("1 + 1", callback)


if __name__ == '__main__':
    unittest.main()
