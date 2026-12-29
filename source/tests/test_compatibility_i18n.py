"""Compatibility Mode is a translated UI option, independent of the content locale."""

import os
import unittest
from unittest.mock import patch

from kks_installer.i18n import CONTENT_HINTS, LANGUAGE_NAMES, STOREFRONT_TEXT, translate
from kks_installer.ui import App, GAME_FOLDER_PROMPT
from kks_installer.dialog_copy import CAPTIONS, COMPATIBILITY


TITLES = {
    "en": "Compatibility Mode",
    "de": "Kompatibilitätsmodus",
    "fr": "Mode de compatibilité",
    "ru": "Режим совместимости",
    "ptbr": "Modo de compatibilidade",
}
VERIFIED = "Compatibility Mode verified the selected signed package and required game files."
STEAM_ERROR = ("Unsupported or changed game build: Fallout76.exe. "
               "Check Nexus for an updated package or enable Compatibility Mode.")
XBOX_ERROR = "Xbox PC build changed. Check Nexus or enable Compatibility Mode."


class CompatibilityTranslations(unittest.TestCase):
    def test_catalog_and_signed_package_consent(self):
        self.assertEqual(set(LANGUAGE_NAMES), set(TITLES))
        for text, entries in STOREFRONT_TEXT.items():
            self.assertEqual(set(entries), set(TITLES) - {"en"})
            self.assertEqual(translate(text, "en"), text)
            for code, translated in entries.items():
                with self.subTest(code=code, text=text):
                    self.assertTrue(translated.strip())
                    self.assertNotEqual(translated, text)
                    self.assertEqual(translate(text, code), translated)
        for code, title in TITLES.items():
            with self.subTest(code=code):
                self.assertEqual(translate("Compatibility Mode", code), title)
                prompt, nexus, explanation, warning, action = COMPATIBILITY[code]
                self.assertIn("Nexus", nexus)
                self.assertIn("KKS", explanation)
                self.assertIn("?", prompt)
                self.assertIn("KKS", warning)
                self.assertTrue(action)
                self.assertIn({"en": "signed", "de": "signierte", "fr": "signé",
                               "ru": "подписанный", "ptbr": "assinado"}[code], explanation)
                if code != "en":
                    for original, localized in zip(COMPATIBILITY["en"], COMPATIBILITY[code]):
                        self.assertNotEqual(original, localized)

    def test_storefront_failures_and_variable_paths(self):
        path = r"C:\Jeux\Русский\The game master changed\Data\SeventySix - Interface.ba2"
        for code in set(TITLES) - {"en"}:
            with self.subTest(code=code):
                for error, token in ((STEAM_ERROR, "Fallout76.exe"), (XBOX_ERROR, "Xbox PC")):
                    rendered = translate(error, code)
                    self.assertIn(token, rendered)
                    self.assertIn("Nexus", rendered)
                    self.assertNotIn("Compatibility Mode", rendered)
                    self.assertNotIn("Check Nexus", rendered)
                for error in ("Compatibility Mode needs a fully installed, registered Steam game",
                              "Choose the registered Xbox PC Fallout 76 Content folder",
                              "Recovery is held for the recorded game build",
                              "The registered game build changed; recovery is held for the recorded build",
                              "Fallout 76 started during installation; stop and recover", GAME_FOLDER_PROMPT):
                    self.assertNotEqual(error, translate(error, code))
                for prefix in ("Compatibility Mode needs the signed original archive: ",
                               "File changed before protected move: ", "Required archive is missing: "):
                    value = translate(prefix + path, code)
                    self.assertNotIn(prefix, value)
                    self.assertTrue(value.endswith(path))
                changed = translate("Another program changed " + path + "; its file was retained", code)
                self.assertIn(path, changed)
                self.assertNotIn("Another program", changed)
                self.assertNotIn("its file was retained", changed)
                master = translate("Unsupported or changed game build: Data/SeventySix.esm", code)
                self.assertNotIn("Unsupported", master)
                self.assertTrue(master.endswith("Data/SeventySix.esm"))

    def test_engine_rollback_and_nested_recovery_keep_paths_and_warnings(self):
        path = r"Data\Русский\The game master changed\SeventySix - Localization.ba2"
        failure = ("Recovery stopped because another program changed " + path
                   + ". Backups and the journal are retained.")
        cause = "A target changed during installation"
        warning = "Do not launch the game until recovery succeeds."
        interrupted = f"Operation interrupted: {cause}. Recovery needs attention: {failure}. {warning}"
        nested = (f"Operation stopped: {interrupted}. Recovery needs attention: "
                  "Target changed during recovery. Backups and journals are retained.")
        self.assertEqual(translate(nested, "en"), nested)
        for code in set(TITLES) - {"en"}:
            with self.subTest(code=code):
                direct = translate(failure, code)
                self.assertIn(path, direct)
                self.assertNotIn("Recovery stopped", direct)
                self.assertNotIn("Backups and the journal", direct)
                for message in (interrupted, nested):
                    rendered = translate(message, code)
                    self.assertIn(direct, rendered)
                    self.assertIn(translate(warning, code), rendered)
                    self.assertIn(translate(cause, code), rendered)
                    self.assertNotIn("..", rendered)
                    for fragment in ("Operation stopped", "Operation interrupted", "Recovery needs attention",
                                     cause, warning, "Target changed during recovery", "Backups and journals"):
                        self.assertNotIn(fragment, rendered)
                for problem in ("Target changed during recovery", "Recovery verification failed",
                                "A required restoration backup is missing or damaged"):
                    message = interrupted.replace(failure, problem)
                    self.assertNotIn(problem, translate(message, code))
                    self.assertIn(translate(problem, code), translate(message, code))
                for problem in (cause, "Target changed immediately before replacement",
                                "Post-write file hash mismatch", "Post-write embedded asset validation failed"):
                    message = "Operation failed and was rolled back: " + problem
                    self.assertNotIn("Operation failed", translate(message, code))
                    self.assertNotIn(problem, translate(message, code))

    def test_composed_status_recovery_and_all_content_hints(self):
        self.assertEqual(len(CONTENT_HINTS), 13)
        for code in set(TITLES) - {"en"}:
            with self.subTest(code=code):
                package = "KKS 1.3.2 日本語"
                status = translate(VERIFIED + " Selected: " + package + ".", code)
                self.assertTrue(status.startswith(translate(VERIFIED, code)))
                self.assertTrue(status.endswith(package + "."))
                self.assertNotIn("Selected:", status)
                self.assertNotIn("Compatibility Mode", status)
                for hint in CONTENT_HINTS.values():
                    caption = translate(package + " · signature and all 7 files verified\n" + hint, code)
                    self.assertTrue(caption.startswith(package))
                    self.assertTrue(caption.endswith("\n" + translate(hint, code)))
                    self.assertNotIn("Content language:", caption)
                    self.assertNotIn("Steam", caption)
                message = ("Operation stopped: The game master changed. Recovery needs attention: "
                           "Another program changed Data/SeventySix - Localization.ba2; "
                           "its file was retained. Backups and journals are retained.")
                translated = translate(message, code)
                self.assertIn("Data/SeventySix - Localization.ba2", translated)
                for fragment in ("Operation stopped", "master changed", "Recovery needs attention",
                                 "Another program", "its file was retained", "Backups and journals"):
                    self.assertNotIn(fragment, translated)
                update = ("The new game baseline is verified. Install will retire 3 old KKS string "
                          "overrides, preserve the old backups, and install this complete package. "
                          "Retained KKS archives with unchanged native identity will return to their "
                          "recorded pre-KKS state first.")
                translated = translate(update, code)
                self.assertIn("3", translated)
                for fragment in ("Install will retire", "old KKS", "old backups", "Retained KKS"):
                    self.assertNotIn(fragment, translated)


@unittest.skipUnless(os.name == "nt", "Windows installer UI")
class CompatibilityUi(unittest.TestCase):
    def setUp(self):
        self.start = self.enterContext(patch.object(App, "start"))
        self.enterContext(patch("kks_installer.ui.save_language"))
        self.app = App(game=r"C:\KKS fixture only", language="en")
        self.addCleanup(self.app.close)
        self.app.root.geometry("900x700")
        self.app.root.update()

    def test_switching_language_refreshes_checkbox_consent_status_and_activity(self):
        app = self.app
        app.events.put(("selected", ("digest", "KKS 1.3.2 日本語", 7, "ja", True, True, True)))
        app.events.put(("success", {"status": "ready", "message": VERIFIED,
                                    "selected_content": "KKS 1.3.2 日本語"}))
        app.pump()
        app.naming_box.current(1)
        app.food_box.current(1)
        app.configuration_changed()
        selection = app.pending_selected_configuration
        for code in ("de", "fr", "ru", "ptbr", "en"):
            with self.subTest(code=code):
                app.language_value.set(LANGUAGE_NAMES[code])
                app.change_language()
                app.root.update()
                help_label = next(label for label in app.poster.labels
                                  if label.text_key.startswith("Returns KKS-managed"))
                box = help_label.bbox(help_label.text_item)
                self.assertLessEqual(box[2], help_label.winfo_width())
                self.assertLessEqual(box[3], help_label.winfo_height())
                checkbox = app.compatibility_toggle
                self.assertEqual(checkbox["text"], TITLES[code])
                self.assertTrue(checkbox.winfo_ismapped())
                self.assertGreaterEqual(checkbox.winfo_width(), checkbox.winfo_reqwidth())
                self.assertEqual(app.status_title["text"], translate("Ready to install.", code))
                self.assertIn(translate(VERIFIED, code), app.status_message.get("1.0", "end-1c"))
                self.assertIn(translate(VERIFIED, code), app.log.get("1.0", "end-1c"))
                self.start.reset_mock()
                with patch("kks_installer.ui.dialogs.show", return_value=False) as ask:
                    checkbox.invoke()
                    prompt, *paragraphs, action = COMPATIBILITY[code]
                    ask.assert_called_once_with(app.root, code, "update", prompt, "\n\n".join(paragraphs),
                                                accept=action, cancel=CAPTIONS[code]["cancel"])
                self.assertFalse(app.compatibility.get())
                self.start.assert_not_called()
                with patch("kks_installer.ui.dialogs.show", return_value=True) as ask:
                    checkbox.invoke()
                    self.assertTrue(app.compatibility.get())
                    self.start.assert_called_once_with("check")
                    self.start.reset_mock()
                    checkbox.invoke()
                    self.assertFalse(app.compatibility.get())
                    self.start.assert_called_once_with("check")
                    ask.assert_called_once()
                self.assertEqual(app.selected, "digest")
                self.assertEqual(app.path.get(), r"C:\KKS fixture only")
                self.assertEqual(app.read_configuration(), selection)

    def test_both_game_folder_prompts_and_previous_errors_follow_language(self):
        app = self.app
        app.path.set("")
        app.events.put(("error", XBOX_ERROR))
        app.pump()
        for code in TITLES:
            with self.subTest(code=code), patch("kks_installer.ui.filedialog.askdirectory",
                                               return_value="") as choose:
                app.language_value.set(LANGUAGE_NAMES[code])
                app.change_language()
                app.choose_game()
                app.select_package("fixture.zip")
                self.assertEqual(choose.call_count, 2)
                for invocation in choose.call_args_list:
                    self.assertEqual(invocation.kwargs["title"], translate(GAME_FOLDER_PROMPT, code))
                self.assertEqual(app.path.get(), "")
                self.assertEqual(app.status_message.get("1.0", "end-1c"), translate(XBOX_ERROR, code))
                self.assertIn(translate(XBOX_ERROR, code), app.log.get("1.0", "end-1c"))
