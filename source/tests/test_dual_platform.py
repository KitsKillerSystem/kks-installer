"""Exercise signed package and installer journals with synthetic store identities."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from package_fixture import PackageFixture
from kks_installer.manager import Manager
from kks_installer.packages import LOCALIZATION
from kks_installer.platforms import SafetyError
from kks_installer.storefront import MASTER, XBOX_EXE, XBOX_FAMILY


class Interrupted(BaseException):
    pass


@unittest.skipUnless(os.name == "nt", "Windows checked-file moves")
class DualPlatformTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fx = PackageFixture(Path(temporary.name))
        self.package, _, _ = self.fx.build(
            3, translation_localization=True,
            mutate=lambda manifest: manifest["game"].update(baseline_id="steam-27045264-en-fixture"),
        )
        self.game = self.fx.game

    def manager(self, *, compatibility=False, event=None):
        return Manager(self.game, keys=self.fx.keys, legacy=self.fx.legacy,
                       compatibility=compatibility, event=event)

    def xbox(self):
        (self.game / "Fallout76.exe").rename(self.game / XBOX_EXE)
        (self.game / "GameLaunchHelper.exe").write_bytes(b"synthetic Store launcher")
        full_name = XBOX_FAMILY.replace("_3275", "_1.0.176.0_x64__3275")
        mocked = patch("kks_installer.storefront.xbox_registration",
                       return_value=(full_name, "1.0.176.0", self.game))
        self.addCleanup(mocked.stop)
        return mocked.start()

    def test_xbox_signed_install_repair_and_exact_restore(self):
        self.xbox()
        before = self.fx.snapshot()
        manager = self.manager()
        selected = manager.select(self.package)
        self.assertEqual(manager.inspect(selected)["storefront"], "xbox-pc")
        self.assertEqual(manager.run("install", selected)["status"], "installed")
        installed = self.fx.snapshot()
        loose = next(t["path"] for t in selected.targets if t["kind"] == "loose")
        (self.game / loose).unlink()
        self.assertEqual(manager.run("repair")["status"], "installed")
        self.assertEqual(self.fx.snapshot(), installed)
        self.assertEqual(manager.run("restore")["status"], "restored")
        self.assertEqual(self.fx.snapshot(), before)

    def test_xbox_custody_crash_recovers_temporarily_absent_localization(self):
        registration = self.xbox()
        before = self.fx.snapshot()

        def interrupt(phase, data):
            if phase == "checked_move_custody" and data["path"] == LOCALIZATION:
                raise Interrupted()

        manager = self.manager(event=interrupt)
        with self.assertRaises(Interrupted):
            manager.run("install", manager.select(self.package))
        self.assertFalse((self.game / LOCALIZATION).exists())
        self.assertTrue(manager.writer.pending.exists())
        earlier = registration.return_value
        registration.return_value = (
            earlier[0].replace("1.0.176.0", "1.0.177.0"), "1.0.177.0", self.game,
        )
        with self.assertRaisesRegex(SafetyError, "recorded game build"):
            self.manager().recover()
        registration.return_value = earlier
        self.assertEqual(self.manager().recover()["status"], "recovered")
        self.assertEqual(self.fx.snapshot(), before)

    def test_xbox_writer_in_custody_gap_preserves_foreign_archive(self):
        self.xbox()
        before = self.fx.snapshot()
        target = self.game / LOCALIZATION

        def update(phase, data):
            if phase == "checked_move_custody" and data["path"] == LOCALIZATION:
                target.write_bytes(b"external update during install")

        manager = self.manager(event=update)
        with self.assertRaisesRegex(SafetyError, "Recovery needs attention"):
            manager.run("install", manager.select(self.package))
        self.assertEqual(target.read_bytes(), b"external update during install")
        self.assertEqual(manager.inspect()["status"], "recovery_required")
        with self.assertRaisesRegex(SafetyError, "its file was retained"):
            self.manager().recover()
        target.rename(self.fx.base / "preserved-external.ba2")
        self.assertEqual(self.manager().recover()["status"], "recovered")
        self.assertEqual(self.fx.snapshot(), before)

    def test_recovery_refuses_a_move_outside_its_owning_journal(self):
        self.xbox()

        def interrupt(phase, data):
            if phase == "checked_move_custody" and data["path"] == LOCALIZATION:
                raise Interrupted()

        manager = self.manager(event=interrupt)
        with self.assertRaises(Interrupted):
            manager.run("install", manager.select(self.package))
        pending = manager.writer.pending
        genuine = pending.read_bytes()
        wrong = json.loads(genuine)
        wrong["before"], wrong["after"] = "1" * 64, "2" * 64
        pending.write_text(json.dumps(wrong), encoding="utf-8")
        snapshot = self.fx.snapshot()
        with self.assertRaisesRegex(SafetyError, "not part of the recorded transaction"):
            self.manager().recover()
        self.assertEqual(self.fx.snapshot(), snapshot)
        pending.write_bytes(genuine)
        self.assertEqual(self.manager().recover()["status"], "recovered")

    def test_xbox_rejects_a_lookalike_folder(self):
        mocked = self.xbox()
        full_name, version, _ = mocked.return_value
        mocked.return_value = full_name, version, self.fx.base / "other-install"
        with self.assertRaisesRegex(SafetyError, "registered Xbox PC"):
            self.manager()

    def test_unchecked_mode_does_not_inherit_orphaned_build_on_steam(self):
        (self.game / "Fallout76.exe").write_bytes(b"successor executable")
        with patch("kks_installer.storefront.registered_steam_build", return_value="28000000"):
            self._orphaned_build("Fallout76.exe")

    def test_unchecked_mode_does_not_inherit_orphaned_build_on_xbox(self):
        registration = self.xbox()
        full_name, _, root = registration.return_value
        registration.return_value = (full_name.replace("1.0.176.0", "1.0.177.0"), "1.0.177.0", root)
        self._orphaned_build("Xbox PC build changed")

    def _orphaned_build(self, error):
        before = self.fx.snapshot()
        approved = self.manager(compatibility=True)
        selected = approved.select(self.package)
        record = approved.saved("operation-build.json")
        record.write_text(json.dumps(approved.storefront.pin(selected)), encoding="utf8")
        pin = record.read_bytes()
        fresh = self.manager()
        self.assertFalse(fresh.storefront.compatibility)
        self.assertEqual(fresh.recover()["status"], "no_recovery_needed")
        with self.assertRaisesRegex(SafetyError, error):
            fresh.inspect(selected)
        with self.assertRaisesRegex(SafetyError, error):
            fresh.run("install", selected)
        self.assertEqual(record.read_bytes(), pin)
        self.assertEqual(self.fx.snapshot(), before)
        self.assertEqual(approved.run("install", selected)["status"], "installed")
        self.assertFalse(record.exists())
        approved.run("restore")
        self.assertEqual(self.fx.snapshot(), before)

    def test_compatibility_recovery_respects_pin_and_restores_unchecked_mode(self):
        (self.game / "Fallout76.exe").write_bytes(b"successor executable")
        before = self.fx.snapshot()

        def interrupt(phase, data):
            if phase == "checked_move_custody" and data["path"] == LOCALIZATION:
                raise Interrupted()

        with patch("kks_installer.storefront.registered_steam_build", return_value="28000000") as build:
            approved = self.manager(compatibility=True, event=interrupt)
            selected = approved.select(self.package)
            with self.assertRaises(Interrupted):
                approved.run("install", selected)
            fresh = self.manager()
            self.assertFalse(fresh.storefront.compatibility)
            record = fresh.saved("operation-build.json")
            original = record.read_bytes()
            record.write_bytes(b"null")
            with self.assertRaisesRegex(SafetyError, "recorded build identity"):
                fresh.recover()
            record.write_bytes(original)
            build.return_value = "28000001"
            with self.assertRaisesRegex(SafetyError, "recorded game build"):
                fresh.recover()
            self.assertFalse(fresh.storefront.compatibility)
            self.assertEqual(record.read_bytes(), original)
            build.return_value = "28000000"
            self.assertEqual(fresh.recover()["status"], "recovered")
            self.assertFalse(fresh.storefront.compatibility)
            self.assertEqual(self.fx.snapshot(), before)
            with self.assertRaisesRegex(SafetyError, "Fallout76.exe"):
                fresh.run("install", selected)

    def test_steam_compatibility_uses_signed_package_and_preserves_new_exe(self):
        (self.game / "Fallout76.exe").write_bytes(b"successor executable")
        before = self.fx.snapshot()
        with self.assertRaisesRegex(SafetyError, "Fallout76.exe"):
            manager = self.manager()
            manager.inspect(manager.select(self.package))
        with patch("kks_installer.storefront.registered_steam_build", return_value="28000000"):
            manager = self.manager(compatibility=True)
            selected = manager.select(self.package)
            self.assertTrue(manager.inspect(selected)["compatibility_mode"])
            self.assertEqual(manager.run("install", selected)["status"], "installed")
            manager.run("restore")
            self.assertEqual(self.fx.snapshot(), before)
            (self.game / MASTER).write_bytes(b"uncertified game master")
            with self.assertRaisesRegex(SafetyError, "SeventySix.esm"):
                manager.inspect(selected)


if __name__ == "__main__":
    unittest.main()
