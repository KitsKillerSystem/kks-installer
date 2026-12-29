"""Strict profile-bound state reader around the file transaction engine."""

import re
from .engine import Installer, demand, digest
from .ba2 import BA2, hash_file
from .packages import (
    bounded_file,
    strict_json,
    fields,
    integer,
    ARCHIVES,
    STRINGS,
    IDENTITIES,
    MAX_MANIFEST,
    archive_members,
    profile_strings,
    profile_language,
    LOCALIZATION,
)
from ._application import PROFILE, GERMAN_PROFILE
from .platforms import SafetyError
from . import _legacy
from .migration import BaselineRelease, inspect_original
from . import string_modes as modes

LEGACY_STATE = ".kks-installer-1.0.0"


class LegacyDescriptor:
    def __init__(self, raw=None, pin=None):
        raw = _legacy.MANIFEST_BYTES if raw is None else raw
        pin = _legacy.MANIFEST_SHA256 if pin is None else pin
        demand(digest(raw) == pin, "The built-in 1.0.0 restoration descriptor is damaged")
        self.data = strict_json(raw)
        self.manifest_digest = pin
        self.name = self.data["release"]
        self.targets = self.data["targets"]
        self.by_path = {t["path"]: t for t in self.targets}
        demand(
            set(self.by_path) == set(ARCHIVES) | STRINGS,
            "Invalid legacy target catalog",
        )

    def verify_payloads(self):
        raise SafetyError("The legacy descriptor permits restoration and recovery only")

    def payload(self, *args):
        raise SafetyError("Legacy content is not bundled. Select a signed content package")


class ManagedEngine(Installer):
    def __init__(self, game, release, log=None, *, state_name, event=None, storefront=None, writer=None):
        profile = getattr(release, "manifest", {}).get("profile", PROFILE)
        catalog = archive_members(profile)
        self.strings = profile_strings(profile)
        self.interface_overrides = {"Data/" + n for names in catalog.values() for n in names}
        self.interface_overrides.add("Data/interface/fontconfig.txt")
        # Historical EN profiles also refuse a loose translation override.
        if profile_language(profile) == "en":
            self.interface_overrides.add("Data/interface/translate_en.txt")
        demand(
            set(release.by_path) == set(catalog) | self.strings,
            "Invalid managed target set",
        )
        demand(
            {i["path"] for i in release.data["identity"]} == IDENTITIES,
            "Invalid managed game identity",
        )
        for path, names in catalog.items():
            t = release.by_path[path]
            demand(
                t["kind"] == "archive" and [a["name"] for a in t["assets"]] == list(names),
                "Forbidden archive operation",
            )
        self.event = event or (lambda *args: None)
        super().__init__(game, release, log, state_name=state_name)
        self.storefront = storefront
        self.writer = writer
        self.certified = release
        context = self.state_path("baseline-context.json")
        self.baseline_context = None
        if context.exists():
            demand(not isinstance(release, LegacyDescriptor), "Legacy state cannot use a migrated baseline")
            data = strict_json(bounded_file(context, MAX_MANIFEST))
            demand(data.get("root") == str(self.root), "Baseline context belongs to another game")
            self.release = BaselineRelease(release, data, self._backup_path)
            self.baseline_context = data

    def migration_info(self, *, ignore_loose=False, restored_archives=None):
        originals, projected_archives, overlaps = {}, {}, []
        modified = False
        for target in self.certified.targets:
            path = target["path"]
            current = self.current(path)
            originals[path] = current
            demand(current is not None or target["kind"] == "loose", "Required archive is missing: " + path)
            if ignore_loose and target["kind"] == "loose":
                continue
            if current is not None:
                source = (restored_archives or {}).get(path)
                if source is None:
                    source = self.target(path)
                    original = current
                else:
                    original = hash_file(source)
                    projected_archives[path] = original
                if self.storefront and self.storefront.compatibility and target["kind"] == "archive":
                    demand(original == target["vanilla_sha256"],
                           "Compatibility Mode needs the signed original archive: " + path)
                overlaps.extend(inspect_original(source, target))
                modified |= original != target["vanilla_sha256"]
        return {"originals": originals, "projected_archives": projected_archives,
                "overlaps": sorted(overlaps), "modified": modified}

    def _validate_current(self, receipt):
        if isinstance(self.release, LegacyDescriptor):
            return super()._validate_current(receipt)
        if not receipt and self.baseline_context is None:
            info = self.migration_info()
            return [{"path": p, "sha256": h, "state": "absent" if h is None else
                     "vanilla" if h == self.certified.by_path[p]["vanilla_sha256"] else "baseline"}
                    for p, h in info["originals"].items()]
        result = []
        for target in self.release.targets:
            path = target["path"]
            native = self.certified.by_path[path]
            current = self.current(path)
            permitted = {target["vanilla_sha256"], native["vanilla_sha256"]}
            if target["kind"] == "loose":
                permitted.add(None)
            installed = bool(receipt and receipt["status"] == "installed")
            if installed:
                permitted.add(target["after_sha256"])
            demand(current in permitted, "A managed file changed outside KKS: " + path)
            if target["kind"] == "archive":
                archive = BA2(self.target(path))
                for asset in target["assets"]:
                    expected = asset["sha256"] if installed and current == target["after_sha256"] else (
                        next(a["vanilla_sha256"] for a in native["assets"] if a["name"] == asset["name"])
                        if current == native["vanilla_sha256"] else asset["vanilla_sha256"])
                    demand(digest(archive.extract(asset["name"])) == expected, "Unexpected embedded asset: " + asset["name"])
            result.append({"path": path, "sha256": current, "state": "installed" if installed and
                           current == target["after_sha256"] else "absent" if current is None else "baseline"})
        return result

    def _identity(self, *, skip_exe=False, retained_localization=None):
        self.log("Verifying the supported game build…")
        pin = None
        if self.storefront is not None:
            if self.storefront.active is not None:
                self.storefront.check_active()
                pin = self.storefront.active
            else:
                pin = self.storefront.pin(self.certified)
        for item in self.release.data["identity"]:
            if (skip_exe or pin) and item["path"] == "Fallout76.exe":
                continue
            if pin and item["path"] == "Data/SeventySix.esm":
                continue
            path = self.target(item["path"])
            permitted = {item["sha256"]: item.get("size")}
            # Localization remains a baseline identity. Only the authenticated
            # v3 profile can additionally recognize its own exact patched bytes.
            # Receipt/current-target checks still enforce ownership separately.
            if item["path"] == LOCALIZATION and LOCALIZATION in self.release.by_path:
                target = self.release.by_path[LOCALIZATION]
                permitted[target["after_sha256"]] = target["after_size"]
                if retained_localization is not None:
                    previous_hash, previous_size = retained_localization
                    permitted[previous_hash] = previous_size
            current = hash_file(path) if path.is_file() else None
            demand(
                current in permitted,
                "Unsupported or changed game build: " + item["path"],
            )
            if "size" in item:
                demand(
                    path.stat().st_size == permitted[current],
                    "Game identity size changed",
                )
        for path in sorted(self.interface_overrides):
            demand(
                not self.target(path).exists(),
                "A loose interface override conflicts with KKS: " + path,
            )

    def _receipt(self):
        if not self.receipt_path.exists():
            return None
        return self._validate_receipt(strict_json(bounded_file(self.receipt_path, MAX_MANIFEST)))

    def _validate_receipt(self, value):
        fields(value, "schema manifest root status release files")
        integer(value["schema"], 1, 1)
        demand(type(value["files"]) is dict, "Invalid saved target records")
        for record in value["files"].values():
            fields(record, "before after")
        names = {self.release.name}
        if (getattr(self.release, "manifest", {}).get("schema") == 4
                and self.release.food == "family-food"):
            # Historical receipts persisted the display caption. Accept only
            # the two shipped captions for this authenticated feature view;
            # the manifest, root, target set and every hash still validate below.
            caption = " — " + modes.FOOD_LABELS["family-food"]
            for historical in ("Family Food", "Abby's Style"):
                names.add(self.release.name.replace(caption, " — " + historical, 1))
        demand(
            type(value["release"]) is str and value["release"] in names,
            "Saved content identity is inconsistent",
        )
        return super()._validate_receipt(value)

    def _read_journal(self):
        j = strict_json(bounded_file(self.journal_path, MAX_MANIFEST))
        fields(j, "schema manifest root operation transaction entries receipt_before")
        integer(j["schema"], 1, 1)
        demand(
            j["manifest"] == self.release.manifest_digest and j["root"] == str(self.root),
            "Recovery belongs to a different installation",
        )
        demand(
            j["operation"] in ("install", "repair", "restore")
            and type(j["transaction"]) is str
            and re.fullmatch("[0-9a-f]{32}", j["transaction"]),
            "Invalid recovery operation",
        )
        receipt = j["receipt_before"]
        if receipt is not None:
            self._validate_receipt(receipt)
        installed = bool(receipt and receipt["status"] == "installed")
        demand(
            j["operation"] == "install" or installed,
            "Recovery has no prior managed installation",
        )
        demand(
            type(j["entries"]) is list and len(j["entries"]) == len(self.release.targets),
            "Invalid recovery entries",
        )
        seen = set()
        for entry in j["entries"]:
            fields(entry, "path before after")
            path = entry["path"]
            demand(
                type(path) is str and path in self.release.by_path and path not in seen,
                "Invalid recovery path",
            )
            seen.add(path)
            target = self.release.by_path[path]
            permitted = {target["vanilla_sha256"]}
            permitted.add(self.certified.by_path[path]["vanilla_sha256"])
            if path in self.strings:
                permitted.add(None)
            if installed:
                permitted.add(target["after_sha256"])
            demand(entry["before"] in permitted, "Unknown pre-transaction file version")
            expected = (
                receipt["files"][path]["before"]
                if j["operation"] == "restore"
                else target["after_sha256"]
            )
            demand(
                entry["after"] == expected,
                "Recovery destination is not authorized by the saved operation",
            )
            if entry["before"] is not None:
                self._backup_path(entry["before"])
        return j

    def _run_locked(self, operation):
        demand(
            not isinstance(self.release, LegacyDescriptor) or operation == "restore",
            "Legacy state is restore-only",
        )
        if self.baseline_context is not None and operation == "install" and self._receipt() is None:
            demand(all(self.current(p) == r["before"] for p, r in self.baseline_context["files"].items()),
                   "The captured baseline changed before installation")
        return super()._run_locked(operation)

    def _after_replace(self, index, entry):
        self.event("file_replaced", {"state": self.state_name, "index": index, "entry": entry})

    def _checkpoint(self, name):
        self.event("engine_" + name, {"state": self.state_name})
