from pathlib import Path
import argparse
import json
import sys
import tempfile
from kks_installer._application import APP_VERSION
from kks_installer import terms, dialog_copy
from kks_installer.manager import Manager
from kks_installer.packages import import_package
from kks_installer.platforms import discover
from kks_installer.equipment import NAMING_PROFILES, FULL
from kks_installer.perks import PERK_PROFILES, ON
from kks_installer.string_modes import FOOD_DEFAULT, JUNK_DEFAULT, FOOD_PROFILES, JUNK_PROFILES


def main():
    parser = argparse.ArgumentParser(
        description="KKS Installer " + APP_VERSION + " — independent offline content packages"
    )
    group = parser.add_mutually_exclusive_group()
    for name in (
        "check",
        "install",
        "repair",
        "restore",
        "recover",
        "detect",
        "verify-package",
        "version",
        "terms",
    ):
        group.add_argument("--" + name, action="store_true")
    parser.add_argument("--game", help="Fallout 76 Steam or Xbox PC Content folder")
    parser.add_argument("--compatibility-mode", action="store_true",
                        help="Explicitly allow a newer verified game build with the signed package")
    parser.add_argument("--package", help="Complete signed KKS content ZIP")
    parser.add_argument("--naming", choices=NAMING_PROFILES, default=FULL,
                        help="Equipment naming for check/install; repair preserves the installed choice")
    parser.add_argument("--perk-cards", choices=PERK_PROFILES, default=ON,
                        help="KKS perk cards for check/install; repair preserves the installed choice")
    parser.add_argument("--food", choices=FOOD_PROFILES, default=FOOD_DEFAULT,
                        help="Food presentation for check/install; repair preserves the installed choice")
    parser.add_argument("--junk", choices=JUNK_PROFILES, default=JUNK_DEFAULT,
                        help="Junk components for check/install; repair preserves the installed choice")
    parser.add_argument(
        "package_path", nargs="?", help="A ZIP dropped onto the application or supplied at launch"
    )
    parser.add_argument("--report", help="Write the result to this explicitly selected JSON path")
    parser.add_argument("--accept-modifications", metavar="CHECK_TOKEN",
                        help="Confirm overlapping modifications using the exact confirmation_token returned by --check")
    parser.add_argument("--accept-terms", metavar="SHA256",
                        help="Agree to the exact --terms digest with --install or --repair")
    args = parser.parse_args()
    missing = None
    try:
        package = args.package or args.package_path
        if args.package and args.package_path:
            raise ValueError("Select one content package at a time")
        if args.accept_terms is not None and not (args.install or args.repair):
            raise ValueError("Use --accept-terms only with --install or --repair. Remove it for other actions.")
        if args.terms:
            result = {"revision": terms.REVISION, "sha256": terms.digest(),
                      "terms": terms.AGREEMENT, "full_terms": terms.FULL_TERMS,
                      "accepted": terms.accepted()}
        elif args.version:
            result = {"application_version": APP_VERSION, "embedded_payload": False}
        elif args.detect:
            result = {"installations": discover()}
        elif args.verify_package:
            if not package:
                missing = dialog_copy.MISSING_PACKAGE
                raise ValueError(missing["en"][0] + ". " + missing["en"][2])
            with tempfile.TemporaryDirectory(prefix="kks-verify-") as cache:
                release = import_package(package, cache)
                result = {
                    "status": "verified",
                    "content": release.name,
                    "manifest": release.manifest_digest,
                    "supported_build": release.data["supported_build"],
                    "payload_files": len(release.files),
                    "equipment_naming_available": "equipment_naming" in release.manifest,
                    "perk_cards_available": "perk_cards" in release.manifest,
                    "string_modes_available": "string_modes" in release.manifest,
                }
        else:
            action = next(
                (
                    x
                    for x in ("check", "install", "repair", "restore", "recover")
                    if getattr(args, x)
                ),
                None,
            )
            if action is None:
                from kks_installer.ui import launch

                launch(package, args.game, naming=args.naming, perks=args.perk_cards, food=args.food, junk=args.junk,
                       compatibility=args.compatibility_mode)
                return 0
            if not args.game:
                missing = dialog_copy.MISSING_GAME
                raise ValueError(missing["en"][0] + ". " + missing["en"][2])
            if args.install or args.repair:
                if args.accept_terms is not None:
                    terms.remember(args.accept_terms)
                elif not terms.accepted():
                    raise ValueError("Review --terms --report terms.json and pass --accept-terms SHA256 to agree.")
            logs = []
            manager = Manager(args.game, logs.append, compatibility=args.compatibility_mode)
            if action == "check":
                # Check never creates a game-side cache or performs automatic recovery.
                if package:
                    with tempfile.TemporaryDirectory(prefix="kks-check-") as cache:
                        selected = import_package(package, cache)
                        result = manager.inspect(selected, naming=args.naming, perks=args.perk_cards, food=args.food, junk=args.junk)
                else:
                    result = manager.inspect()
            elif action == "recover":
                result = manager.recover()
            else:
                selected = manager.select(package) if package and action != "restore" else None
                result = manager.run(action, selected, naming=args.naming, perks=args.perk_cards, food=args.food, junk=args.junk,
                                     accept_modifications=args.accept_modifications)
            result["activity"] = logs
        code = 0
    except Exception as e:
        result = {"status": "blocked", "message": str(e)}
        code = 1
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.report:
        report = Path(args.report)
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(output + "\n", "utf8")
    if sys.stdout:
        # Redirected output can inherit a legacy Windows code page even in a
        # frozen windowed build. ASCII JSON escapes round-trip every language;
        # the explicit report above and the GUI retain readable Unicode.
        print(json.dumps(result, ensure_ascii=True, indent=2))
    elif not args.report and (args.terms or code):
        from kks_installer import dialogs
        from kks_installer.i18n import load_language, translate

        language = load_language()
        if code:
            if missing is not None:
                title, body, details = missing[language]
            else:
                title = translate("Needs attention before continuing", language)
                body = dialog_copy.error_description(result["message"], language)
                details = ""
            dialogs.standalone(language, "error", title, body, details=details)
        else:
            dialogs.standalone(language, "license", terms.LABELS[language][0], terms.AGREEMENT[language],
                               details="SHA-256  " + terms.digest(), revision=terms.REVISION,
                               full_terms=terms.FULL_TERMS[language])
    return code


if __name__ == "__main__":
    sys.exit(main())
