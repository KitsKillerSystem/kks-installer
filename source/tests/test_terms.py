import hashlib
import io
import json
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from kks_installer import terms, runtime_terms, dialog_copy
from kks_installer.i18n import LANGUAGE_NAMES


class AgreementTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, LOCALAPPDATA=folder))

    def test_changed_text_or_revision_requires_new_agreement(self):
        self.assertEqual(set(terms.AGREEMENT), set(LANGUAGE_NAMES))
        self.assertEqual(set(terms.LABELS), set(LANGUAGE_NAMES))
        token = terms.digest()
        terms.remember(token)
        with patch.dict(terms.AGREEMENT, fr="Updated"):
            self.assertFalse(terms.accepted())
            with self.assertRaises(ValueError):
                terms.remember(token)
        with patch.object(terms, "REVISION", "future"):
            self.assertFalse(terms.accepted())
        self.assertTrue(terms.accepted())

    def test_full_terms_tied_to_release_and_all_five_summaries(self):
        self.assertEqual(terms.REVISION, "MS-4")
        self.assertEqual(set(terms.FULL_TERMS), set(LANGUAGE_NAMES))
        self.assertEqual(set(dialog_copy.DISCLOSURE), set(LANGUAGE_NAMES))
        raw = runtime_terms.sidecar_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "ef69d49499d5f31f00c4f55761b1cfce7b1c0c44aea27044121c0aaa48660af3")
        document = " ".join(raw.decode("utf-8-sig").split())
        for lang, text in terms.FULL_TERMS.items():
            self.assertIn(" ".join(text.split()), document)
            self.assertIn("vcruntime140_1.dll", text)
            self.assertEqual(sum(p.startswith(("1. ", "2. ", "3. ")) for p in text.split("\n\n")), 3)
            with patch("kks_installer.dialogs.show", return_value=False) as prompt:
                self.assertFalse(terms.confirm(None, lang))
            self.assertEqual(prompt.call_args.kwargs["full_terms"], text)
            self.assertEqual(prompt.call_args.args[4], terms.AGREEMENT[lang])
        self.assertFalse(terms.receipt().exists())

    def test_previous_summary_only_receipt_and_changed_full_text(self):
        old = "aea6703a4c98d5cd7769748b5cb7fe4077b3c77612fcbbd1649f361ac74fe0d0"
        path = terms.receipt()
        path.parent.mkdir()
        prior = json.dumps({"accepted": True, "revision": "MS-2", "sha256": old}).encode("ascii")
        path.write_bytes(prior)
        self.assertFalse(terms.accepted())
        with self.assertRaises(ValueError):
            terms.remember(old)
        self.assertEqual(path.read_bytes(), prior)
        token = terms.digest()
        terms.remember(token)
        with patch.dict(terms.FULL_TERMS, de="Changed operative provision"):
            self.assertFalse(terms.accepted())
            with self.assertRaises(ValueError):
                terms.remember(token)
        self.assertTrue(terms.accepted())

    def test_review_command_reports_summary_and_complete_text_without_assent(self):
        import launcher
        with patch.object(sys, "argv", ["launcher", "--terms"]), patch.object(sys, "stdout", io.StringIO()) as out:
            self.assertEqual(launcher.main(), 0)
            result = json.loads(out.getvalue())
        self.assertEqual(result["terms"], terms.AGREEMENT)
        self.assertEqual(result["full_terms"], terms.FULL_TERMS)
        data = [result["revision"], result["terms"], result["full_terms"]]
        expected = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf8"))
        self.assertEqual(result["sha256"], expected.hexdigest())
        self.assertFalse(result["accepted"])
        self.assertFalse(terms.receipt().exists())

    @unittest.skipUnless(os.name == "nt", "Windows installer UI")
    def test_end_of_each_agreement_view_survives_language_specific_reflow(self):
        import tkinter as tk
        from kks_installer import dialogs

        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        plate = dialogs.default_plate(root)
        for lang in LANGUAGE_NAMES:
            with self.subTest(language=lang), patch.object(root, "winfo_screenheight", return_value=720):
                title, agree, decline, hint, _ = terms.LABELS[lang]
                safe = dialogs._agreement_layout(
                    root, plate, lang, title, terms.AGREEMENT[lang], terms.FULL_TERMS[lang], "", hint,
                    [(decline, root.destroy, False), (agree, self.fail, True)])
                root.deiconify()
                root.update()
                canvas = safe.master
                body, = [w for w in canvas.winfo_children() if isinstance(w, tk.Text)]
                button = canvas.children["disclosure"]
                for index in range(4):
                    text = (terms.AGREEMENT if index % 2 == 0 else terms.FULL_TERMS)[lang]
                    self.assertEqual(body.get("1.0", "end-1c"), text)
                    if index < 2:
                        body.yview_moveto(1)
                    root.update()
                    self.assertEqual(body.yview()[1], 1.0)
                    self.assertTrue(safe.winfo_ismapped())
                    button.invoke()
                    root.update()
                root.withdraw()
                canvas.destroy()
        self.assertFalse(terms.receipt().exists())

    def test_previous_agreement_is_reviewed_again(self):
        previous = "191790039359df92369bda4136182774854ef3843b18b8b346d315e4d0bb5c69"
        path = terms.receipt()
        path.parent.mkdir()
        path.write_text('{"accepted": true, "revision": "MS-1", "sha256": "' + previous + '"}')
        self.assertFalse(terms.accepted())
        with self.assertRaises(ValueError):
            terms.remember(previous)
        with patch("kks_installer.dialogs.show", return_value=False) as prompt:
            self.assertFalse(terms.confirm(None, "en"))
        self.assertEqual(prompt.call_args.args[4], terms.AGREEMENT["en"])
        self.assertIn(previous, path.read_text())

    def test_cli_missing_inputs_and_valid_game_folder_take_separate_paths(self):
        import launcher

        def invoke(*args):
            with patch.object(sys, "argv", ["launcher", *args]), patch.object(sys, "stdout", io.StringIO()) as out:
                code = launcher.main()
                return code, json.loads(out.getvalue())

        with patch.object(launcher, "Manager") as manager:
            for option, flag in (("--verify-package", "--package"), ("--install", "--game")):
                code, result = invoke(option)
                self.assertEqual((code, result["status"]), (1, "blocked"))
                self.assertIn(flag, result["message"])
            manager.assert_not_called()
            manager.return_value.run.return_value = {"status": "restored"}
            code, result = invoke("--restore", "--game", "fixture")
            self.assertEqual((code, result["status"]), (0, "restored"))
            self.assertEqual(manager.call_args.args[0], "fixture")
            manager.return_value.run.assert_called_once()
            self.assertFalse(terms.receipt().exists())

    def test_partial_record_and_failed_replace(self):
        path = terms.receipt()
        path.parent.mkdir()
        path.write_bytes(b'{"accepted": true}')
        self.assertFalse(terms.accepted())
        with patch.object(os, "replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                terms.remember(terms.digest())
        self.assertEqual(list(path.parent.iterdir()), [path])
        self.assertFalse(terms.accepted())
