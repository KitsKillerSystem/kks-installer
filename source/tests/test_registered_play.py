"""Validate storefront selection and fail closed without opening a game."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from kks_installer.i18n import LANGUAGE_NAMES, translate
from kks_installer.platforms import can_launch, launch_game, SafetyError
from kks_installer.storefront import XBOX_FAMILY, XBOX_EXE, MASTER


@unittest.skipUnless(os.name == "nt", "Windows storefronts")
class RegisteredPlayTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.steam = self.base / "steamapps/common/Fallout76"
        self.xbox = self.base / "XboxGames/Fallout 76/Content"
        for root in (self.steam, self.xbox):
            (root / "Data").mkdir(parents=True)
            (root / MASTER).write_bytes(b"fixture")
        self.manifest = self.steam.parent.parent / "appmanifest_1151340.acf"
        self.manifest.write_text('"appid" "1151340"\n"installdir" "Fallout76"\n"buildid" "27263464"\n"StateFlags" "4"')
        (self.steam / "Fallout76.exe").write_bytes(b"Steam")
        (self.xbox / XBOX_EXE).write_bytes(b"Xbox")
        (self.xbox / "GameLaunchHelper.exe").write_bytes(b"helper")
        self.package = XBOX_FAMILY.replace("_3275", "_1.0.176.0_x64__3275")
        self.reg = self.enterContext(patch("kks_installer.storefront.xbox_registration",
                                          return_value=(self.package, "1.0.176.0", self.xbox)))
        self.enterContext(patch("kks_installer.platforms.discover", return_value=[str(self.steam), str(self.xbox)]))
        self.running = self.enterContext(patch("kks_installer.platforms.game_running", return_value=False))
        self.launch = self.enterContext(patch("kks_installer.platforms.os.startfile"))

    def test_uses_selected_registered_target_and_no_other(self):
        launch_game(self.xbox, expected_storefront="xbox-pc", expected_build=self.package)
        self.launch.assert_called_once_with("shell:AppsFolder\\" + XBOX_FAMILY + "!Fallout76")
        self.launch.reset_mock()
        launch_game(self.steam, expected_storefront="steam", expected_build="27263464")
        self.launch.assert_called_once_with("steam://rungameid/1151340")

    def test_refuses_mismatch_drift_and_running_game(self):
        with self.assertRaises(SafetyError):
            launch_game(self.xbox, expected_storefront="steam")
        with self.assertRaises(SafetyError):
            launch_game(self.xbox, expected_build="changed")
        with self.assertRaises(SafetyError):
            launch_game(self.steam, expected_build="27263463")
        self.running.return_value = True
        for root in (self.steam, self.xbox):
            with self.assertRaises(SafetyError):
                launch_game(root)
        self.launch.assert_not_called()

    def test_refuses_mixed_folder_lookalike_and_unregistered_xbox(self):
        self.reg.return_value = (self.package, "1.0.176.0", self.steam)
        self.assertFalse(can_launch(self.xbox))
        self.reg.return_value = None
        self.assertFalse(can_launch(self.xbox))
        self.assertTrue(can_launch(self.steam))
        (self.steam / XBOX_EXE).write_bytes(b"mixed")
        with self.assertRaises(SafetyError):
            launch_game(self.steam)
        self.launch.assert_not_called()

    def test_refuses_updating_or_ambiguous_steam_installation(self):
        original = self.manifest.read_text()
        for bad in (original.replace('"4"', '"6"'), original + '\n"appid" "1151340"'):
            self.manifest.write_text(bad)
            with self.assertRaises(SafetyError):
                launch_game(self.steam)
        self.launch.assert_not_called()

    def test_no_fallback_to_steam_if_windows_rejects_activation(self):
        self.launch.side_effect = OSError("No registration")
        with self.assertRaisesRegex(SafetyError, "Windows could not start"):
            launch_game(self.xbox)
        self.launch.assert_called_once_with("shell:AppsFolder\\" + XBOX_FAMILY + "!Fallout76")

    def test_translated_launch_status_names_correct_store(self):
        for code in LANGUAGE_NAMES:
            for store in ("Xbox PC", "Steam"):
                message = f"Fallout 76 launch requested through {store}."
                self.assertIn(store, translate(message, code))
                if code != "en":
                    self.assertNotEqual(translate(message, code), message)
