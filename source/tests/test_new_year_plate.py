"""Verify the accepted plate on startup and on fallback without touching a game."""
import hashlib
from pathlib import Path
import os
import unittest
from unittest.mock import patch

from kks_installer.packages import plate_metadata

NEW_YEAR_SHA256 = "478db1bdda8018476f2dcf7cadf2948ebcee905a5e7a9418eb320dc6bb266d7c"


class NewYearPlateTests(unittest.TestCase):
    def setUp(self):
        base = Path(__file__).resolve().parents[1] / "kks_installer/assets"
        self.data = (base / "new-year-plate.png").read_bytes()

    def test_approved_installer_and_content_plate(self):
        self.assertEqual(hashlib.sha256(self.data).hexdigest(), NEW_YEAR_SHA256)
        self.assertEqual(plate_metadata(self.data),
                         {"sha256": NEW_YEAR_SHA256, "size": 2007721})

    @unittest.skipUnless(os.name == "nt", "Windows installer")
    def test_default_signed_and_legacy_plate(self):
        import tkinter as tk
        from kks_installer.ui import App

        with patch("kks_installer.ui.discover", return_value=[]), \
             patch("kks_installer.ui.enable_file_drop", return_value=None), \
             patch("kks_installer.ui.Manager") as manager, patch.object(App, "start"):
            app = App(language="en")
            self.addCleanup(app.close)
            app.root.update_idletasks()
            app.root.withdraw()
            source = tk.PhotoImage(master=app.root, data=self.data, format="png")
            rendered = app.poster
            default = rendered.default
            self.assertIs(rendered.base, default)
            for plate in (None, self.data, b"invalid", self.data, None):
                rendered.show_plate(plate)
                self.assertEqual(rendered.base is default, plate != self.data)
                for x, y in ((33, 105), (120, 470), (90, 537), (208, 604), (870, 45)):
                    self.assertEqual(rendered.base.get(x, y), source.get(x*3//2, y*3//2))
            manager.assert_not_called()
