"""Boundaries for local Windows storage. Fixtures never contain real game files."""
from pathlib import Path
import os
import shutil
import tempfile
import unittest

from kks_installer.engine import durable_bytes, _temporary_sibling
from kks_installer.platforms import SafetyError, check_game_path, safe_path, _units


@unittest.skipUnless(os.name == "nt", "Windows storage rules")
class WindowsRecoveryPaths(unittest.TestCase):
    def setUp(self):
        folder = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, Path("\\\\?\\" + str(folder)))
        self.game = folder / ("g" * (201 - _units(folder)))
        self.game.mkdir()
        self.assertEqual(_units(self.game), 202)

    def test_ordinary_targets_keep_windows_limits(self):
        check_game_path("a" * 257 + "\U0001F332")
        with self.assertRaises(SafetyError):
            check_game_path("a" * 258 + "\U0001F332")
        with self.assertRaises(SafetyError):
            safe_path(self.game, "Data/" + "g" * 52)

    def test_unknown_old_state_must_be_readable(self):
        old = ".kks-" + "z" * 44
        folder = Path("\\\\?\\" + str(self.game)) / old
        folder.mkdir()
        for name in ("pending.json", "receipt.json"):
            (folder / name).write_bytes(b"{}")
            with self.assertRaises(SafetyError):
                safe_path(self.game, old + "/" + name)
            self.assertEqual((folder / name).read_bytes(), b"{}")

    def test_durable_replacement_and_hardlink_guard(self):
        relative = ".kks-manager/installs/" + "1" * 32 + "/backups/" + "a" * 64 + ".bin"
        target = safe_path(self.game, relative, regular=True)
        self.assertGreater(_units(target), 300)
        temporary = _temporary_sibling(target)
        self.assertEqual(temporary.parent, target.parent)
        self.assertRegex(temporary.name, r"^[a-f0-9]{32}\.tmp$")
        for content in (b"first", b"replacement"):
            durable_bytes(target, content)
            self.assertEqual(safe_path(self.game, relative).read_bytes(), content)
            self.assertEqual(list(target.parent.glob("*.tmp")), [])
        os.link(target, target.with_name("alias"))
        with self.assertRaises(SafetyError):
            safe_path(self.game, relative, regular=True)

    def test_reserved_and_ambiguous_paths_refused(self):
        for invalid in ("..", "aux", "a.", "a ", "d:e"):
            with self.assertRaises(SafetyError):
                safe_path(self.game, ".kks-manager/" + invalid + "/receipt.json")
