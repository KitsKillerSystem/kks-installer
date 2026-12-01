"""Authenticated, bounded content packages with fixed asset profiles; no hooks."""

from pathlib import Path
from copy import copy, deepcopy
import base64
import hashlib
import json
import os
import re
import stat
import struct
import uuid
import zipfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from ._application import (
    APP_VERSION,
    INSTALLER_API,
    PROFILE,
    WRITER,
    CAPABILITIES,
    TRUSTED_KEYS,
)
from ._application import TRANSLATION_PROFILE, TRANSLATION_CAPABILITIES
from ._application import LOCALIZATION_PROFILE, LOCALIZATION_CAPABILITIES
from ._application import GERMAN_PROFILE, GERMAN_CAPABILITIES
from ._application import RUSSIAN_PROFILE, FRENCH_PROFILE, LOCALIZED_PROFILES
from ._application import RUSSIAN_OPTIONAL_CAPABILITY, FR_DE_OPTIONAL_CAPABILITY
from ._application import PORTUGUESE_PROFILE, PORTUGUESE_OPTIONAL_CAPABILITY
from ._application import FONT_LANGUAGES, CONTENT_NAMES, NEW_CONTENT_LANGUAGES
from . import string_modes as modes
from .engine import demand, digest, is_digest, durable_bytes, sync_directory
from .ba2 import hash_file
from .platforms import SafetyError, safe_path
from .equipment import FULL, VANILLA, NAMING_PROFILES, CAPABILITY, CATEGORIES, reset_equipment
from .perks import ON, OFF, PERK_PROFILES, CAPABILITY as PERK_CAPABILITY, CATEGORIES as PERK_CATEGORIES, reset_perks

DOMAIN = b"KKS-CONTENT-MANIFEST-v1\0"
MAX_MANIFEST = 1024 * 1024
MAX_SIGNATURE = 16 * 1024
MAX_ASSET = 256 * 1024 * 1024
MAX_PACKAGE = 512 * 1024 * 1024
INSTALLER_PLATE = "presentation/plate.png"
MAX_INSTALLER_PLATE = 8 * 1024 * 1024
INSTALLER_PLATE_MIN_VERSION = (1, 10, 1)
MAX_FILE = 32 * 1024 * 1024 * 1024
FONT = "Data/SeventySix - Interface_en.ba2"
RUSSIAN_FONT = "Data/SeventySix - Interface_ru.ba2"
CONFIG = "Data/SeventySix - Interface.ba2"
LOCALIZATION = "Data/SeventySix - Localization.ba2"
ARCHIVES = {FONT: "interface/fonts_en.swf", CONFIG: "interface/fontconfig_en.txt"}
TRANSLATION = "interface/translate_en.txt"
TRANSLATION_PAYLOAD = "payload/" + TRANSLATION
MAX_TRANSLATION = 4 * 1024 * 1024
STRINGS = {f"Data/strings/seventysix_en.{ext}" for ext in ("strings", "dlstrings", "ilstrings")}
IDENTITIES = {
    "Fallout76.exe",
    "Data/SeventySix.esm",
    "Data/SeventySix - Localization.ba2",
}
PAYLOADS = {"payload/" + p for p in ARCHIVES.values()} | {"payload/" + p[5:] for p in STRINGS}
FILES = PAYLOADS | {"manifest.json", "manifest.sig.json"}
DIRECTORIES = {"payload/", "payload/interface/", "payload/strings/"}
PROFILES = (
    PROFILE,
    TRANSLATION_PROFILE,
    LOCALIZATION_PROFILE,
    *LOCALIZED_PROFILES.values(),
)


def profile_language(profile):
    demand(profile in PROFILES, "Unsupported asset profile")
    return next((lang for lang, value in LOCALIZED_PROFILES.items() if value == profile), "en")


def profile_strings(profile):
    language = profile_language(profile)
    return {
        f"Data/strings/seventysix_{language}.{ext}" for ext in ("strings", "dlstrings", "ilstrings")
    }


def archive_members(profile):
    """The application, never package-provided paths, controls both catalogs."""
    demand(profile in PROFILES, "Unsupported asset profile")
    result = {path: (name,) for path, name in ARCHIVES.items()}
    language = profile_language(profile)
    if FONT_LANGUAGES[language] != "en":
        font_language = FONT_LANGUAGES[language]
        result = {
            f"Data/SeventySix - Interface_{font_language}.ba2": (f"interface/fonts_{font_language}.swf",),
            CONFIG: (f"interface/fontconfig_{language}.txt",),
        }
    if profile in LOCALIZED_PROFILES.values():
        language = profile_language(profile)
        result[CONFIG] = (f"interface/fontconfig_{language}.txt",)
        result[LOCALIZATION] = (f"interface/translate_{language}.txt",)
    elif profile == TRANSLATION_PROFILE:
        result[CONFIG] += (TRANSLATION,)
    elif profile == LOCALIZATION_PROFILE:
        result[LOCALIZATION] = (TRANSLATION,)
    return result


def profile_payloads(profile):
    catalog = archive_members(profile)
    return {"payload/" + name for names in catalog.values() for name in names} | {
        "payload/" + p[5:] for p in profile_strings(profile)
    }


def profile_capabilities(profile):
    archive_members(profile)
    if profile in LOCALIZED_PROFILES.values():
        return [WRITER, f"localization-translate-{profile_language(profile)}-v1"]
    return (
        LOCALIZATION_CAPABILITIES
        if profile == LOCALIZATION_PROFILE
        else (TRANSLATION_CAPABILITIES if profile == TRANSLATION_PROFILE else CAPABILITIES)
    )


def strict_json(raw, limit=MAX_MANIFEST):
    demand(len(raw) <= limit, "JSON data exceeds the supported size")

    def pairs(items):
        result = {}
        for key, value in items:
            demand(key not in result, "Duplicate JSON field")
            result[key] = value
        return result

    def depth(value, level=0):
        demand(level <= 20, "JSON nesting exceeds the supported depth")
        if isinstance(value, dict):
            for x in value.values():
                depth(x, level + 1)
        elif isinstance(value, list):
            demand(len(value) <= 10000, "JSON array is too large")
            for x in value:
                depth(x, level + 1)

    def reject_constant(value):
        raise SafetyError("Invalid JSON number")

    try:
        result = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=pairs,
            parse_constant=reject_constant,
        )
        depth(result)
        return result
    except (UnicodeError, ValueError, RecursionError) as e:
        raise SafetyError("Invalid UTF-8 JSON data") from e


def fields(value, expected):
    demand(
        type(value) is dict and set(value) == set(expected.split()),
        "Unexpected or missing package/state fields",
    )


def integer(value, lower=0, upper=MAX_FILE):
    demand(type(value) is int and lower <= value <= upper, "Invalid integer or size")


def plain(value, limit=180):
    demand(
        type(value) is str and 0 < len(value) <= limit and all(32 <= ord(c) < 127 for c in value),
        "Invalid display text",
    )


def version(value):
    demand(
        type(value) is str
        and re.fullmatch(r"(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})", value),
        "Expected a numeric major.minor.patch version",
    )
    return tuple(map(int, value.split(".")))


def hash_size(value):
    fields(value, "sha256 size")
    demand(is_digest(value["sha256"]), "Invalid SHA-256 digest")
    integer(value["size"])


def plate_metadata(data):
    demand(
        33 <= len(data) <= MAX_INSTALLER_PLATE
        and data[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"
        and struct.unpack(">II", data[16:24]) == (1448, 1086),
        "Installer plate must be a 1448 × 1086 PNG within the size limit",
    )
    return {"sha256": digest(data), "size": len(data)}


def validate_manifest(m):
    schema = m.get("schema") if isinstance(m, dict) else None
    integer(schema, 1, 4)
    fields(
        m,
        "schema package_type product channel content_version package_revision release_sequence created_utc installer_api minimum_installer_version required_capabilities profile game files targets qa"
        + (" equipment_naming" if schema >= 2 else "")
        + (" perk_cards" if schema >= 3 else "")
        + (" string_modes" if schema == 4 else "")
        + (" installer_plate" if "installer_plate" in m else ""),
    )
    if "installer_plate" in m:
        hash_size(m["installer_plate"])
        integer(m["installer_plate"]["size"], 33, MAX_INSTALLER_PLATE)
        demand(version(m["minimum_installer_version"]) >= INSTALLER_PLATE_MIN_VERSION,
               "A package with an installer plate requires KKS Installer 1.10.1 or newer")
    integer(m["installer_api"], INSTALLER_API, INSTALLER_API)
    demand(
        (m["package_type"], m["product"], m["channel"]) == ("kks-content", "KKS", "release")
        and m["profile"] in PROFILES,
        "Unsupported product, channel or asset profile",
    )
    catalog = archive_members(m["profile"])
    permitted_payloads = profile_payloads(m["profile"])
    if schema == 4:
        permitted_payloads = permitted_payloads | {modes.PAYLOAD}
    capabilities = (profile_capabilities(m["profile"])
                    + ([CAPABILITY] if schema >= 2 else [])
                    + ([PERK_CAPABILITY] if schema >= 3 else [])
                    + ([RUSSIAN_OPTIONAL_CAPABILITY]
                       if schema >= 2 and m["profile"] == RUSSIAN_PROFILE else [])
                    + ([FR_DE_OPTIONAL_CAPABILITY]
                       if schema >= 2 and m["profile"] in (FRENCH_PROFILE, GERMAN_PROFILE) else [])
                    + ([PORTUGUESE_OPTIONAL_CAPABILITY]
                       if schema >= 2 and m["profile"] == PORTUGUESE_PROFILE else [])
                    + ([modes.CAPABILITY] if schema == 4 else []))
    strings = profile_strings(m["profile"])
    translation = f"interface/translate_{profile_language(m['profile'])}.txt"
    version(m["content_version"])
    if schema == 4 or profile_language(m["profile"]) in NEW_CONTENT_LANGUAGES:
        demand(version(m["minimum_installer_version"]) >= (1, 9, 0),
               "These content features require Installer 1.9.0 or newer")
    demand(
        version(m["minimum_installer_version"]) <= version(APP_VERSION),
        "This content package needs a newer KKS Installer",
    )
    integer(m["package_revision"], 1, 2**31 - 1)
    integer(m["release_sequence"], 1, 2**53 - 1)
    demand(
        m["required_capabilities"] == capabilities,
        "Unsupported archive writer or installer capability",
    )
    if m["profile"] == TRANSLATION_PROFILE:
        demand(
            version(m["minimum_installer_version"]) >= (1, 2, 0),
            "Translation packages require Installer 1.2.0 or newer",
        )
    if m["profile"] == LOCALIZATION_PROFILE:
        demand(
            version(m["minimum_installer_version"]) >= (1, 2, 1),
            "Localization packages require Installer 1.2.1 or newer",
        )
    if m["profile"] == GERMAN_PROFILE:
        demand(
            version(m["minimum_installer_version"]) >= (1, 3, 0),
            "German packages require Installer 1.3.0 or newer",
        )
    if m["profile"] == PORTUGUESE_PROFILE:
        demand(version(m["minimum_installer_version"]) >= (1, 8, 0),
               "Brazilian Portuguese packages require Installer 1.8.0 or newer")
    if m["profile"] in (RUSSIAN_PROFILE, FRENCH_PROFILE):
        demand(
            version(m["minimum_installer_version"]) >= (1, 3, 1),
            "Russian and French packages require Installer 1.3.1 or newer",
        )
    demand(
        type(m["created_utc"]) is str
        and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", m["created_utc"]),
        "Invalid package timestamp",
    )
    game = m["game"]
    fields(game, "id platform app_id language build_label baseline_id identity")
    demand(
        (game["id"], game["platform"], game["language"])
        == ("fallout76", "steam", profile_language(m["profile"])),
        "Content language must match the fixed Steam asset profile",
    )
    integer(game["app_id"], 1151340, 1151340)
    plain(game["build_label"])
    plain(game["baseline_id"], 100)
    demand(
        type(game["identity"]) is list and len(game["identity"]) == 3,
        "Exactly three game identity files are required",
    )
    for item in game["identity"]:
        fields(item, "path sha256 size")
        hash_size({k: item[k] for k in ("sha256", "size")})
    demand(
        {x["path"] for x in game["identity"]} == IDENTITIES,
        "Unexpected game identity path",
    )
    demand(
        type(m["files"]) is list and len(m["files"]) == len(permitted_payloads),
        "The selected asset profile requires its complete payload set",
    )
    payloads = {}
    for f in m["files"]:
        fields(f, "path sha256 size")
        demand(
            f["path"] in permitted_payloads and f["path"] not in payloads,
            "Unexpected or duplicate payload path",
        )
        hash_size({k: f[k] for k in ("sha256", "size")})
        integer(
            f["size"],
            1,
            modes.MAX_PATCH if f["path"] == modes.PAYLOAD else
            MAX_TRANSLATION if f["path"] == "payload/" + translation else MAX_ASSET,
        )
        payloads[f["path"]] = f
    demand(
        sum(f["size"] for f in payloads.values()) <= MAX_PACKAGE,
        "Payload exceeds the supported total size",
    )
    demand(
        type(m["targets"]) is list and len(m["targets"]) == len(catalog) + len(strings),
        "The selected profile requires its exact game targets",
    )
    seen = set()
    for t in m["targets"]:
        demand(
            type(t) is dict and type(t.get("path")) is str and t["path"] not in seen,
            "Duplicate or invalid target",
        )
        seen.add(t["path"])
        if t["path"] in catalog:
            fields(
                t,
                "path kind version type writer vanilla_sha256 vanilla_size after_sha256 after_size assets",
            )
            integer(t["version"], 1, 1)
            demand(
                (t["kind"], t["type"], t["writer"]) == ("archive", "GNRL", WRITER),
                "Unsupported archive operation",
            )
            demand(
                type(t["assets"]) is list and len(t["assets"]) == len(catalog[t["path"]]),
                "The selected profile requires its exact archive members",
            )
            demand(
                all(type(a) is dict for a in t["assets"])
                and [a.get("name") for a in t["assets"]] == list(catalog[t["path"]]),
                "Forbidden, missing, duplicate or reordered archive members",
            )
            for a in t["assets"]:
                fields(a, "name payload vanilla_sha256 vanilla_size sha256 size")
                demand(a["payload"] == "payload/" + a["name"], "Forbidden archive payload")
                demand(is_digest(a["vanilla_sha256"]), "Invalid original member digest")
                integer(
                    a["vanilla_size"],
                    1,
                    MAX_TRANSLATION if a["name"] == translation else MAX_ASSET,
                )
                demand(
                    {k: a[k] for k in ("sha256", "size")}
                    == {k: payloads[a["payload"]][k] for k in ("sha256", "size")},
                    "Archive member does not match payload",
                )
        else:
            fields(
                t,
                "path kind payload vanilla_sha256 vanilla_size after_sha256 after_size",
            )
            demand(
                t["path"] in strings
                and t["kind"] == "loose"
                and t["payload"] == "payload/" + t["path"][5:],
                "Forbidden loose-file operation",
            )
            demand(
                t["after_sha256"] == payloads[t["payload"]]["sha256"]
                and t["after_size"] == payloads[t["payload"]]["size"],
                "Loose target does not match payload",
            )
        demand(
            is_digest(t["vanilla_sha256"]) and is_digest(t["after_sha256"]),
            "Invalid target digest",
        )
        integer(t["vanilla_size"], 1)
        integer(t["after_size"], 1)
    demand(seen == set(catalog) | strings, "Unexpected target set")
    if LOCALIZATION in catalog:
        identity = next(i for i in game["identity"] if i["path"] == LOCALIZATION)
        target = next(t for t in m["targets"] if t["path"] == LOCALIZATION)
        demand(
            identity["sha256"] == target["vanilla_sha256"]
            and identity["size"] == target["vanilla_size"],
            "Localization target must retain the certified original game identity",
        )
    fields(m["qa"], "status report_id")
    demand(m["qa"]["status"] in ("candidate", "approved"), "Invalid QA status")
    plain(m["qa"]["report_id"])
    if schema >= 2:
        demand(m["profile"] in (LOCALIZATION_PROFILE, *LOCALIZED_PROFILES.values())
               and version(m["minimum_installer_version"]) >= (1, 4, 0),
               "Equipment naming requires a supported Localization profile and Installer 1.4.0")
        if m["profile"] == RUSSIAN_PROFILE:
            demand(version(m["minimum_installer_version"]) >= (1, 6, 0),
                   "Russian optional features require Installer 1.6.0 or newer")
        if m["profile"] in (FRENCH_PROFILE, GERMAN_PROFILE):
            demand(version(m["minimum_installer_version"]) >= (1, 7, 0),
                   "French and German optional features require Installer 1.7.0 or newer")
    if schema >= 3:
        demand(version(m["minimum_installer_version"]) >= (1, 5, 0),
               "Optional perk cards require Installer 1.5.0 or newer")
    options = [("equipment_naming", CAPABILITY, CATEGORIES)] if schema >= 2 else []
    if schema >= 3:
        options.append(("perk_cards", PERK_CAPABILITY, PERK_CATEGORIES))
    for key, capability, categories in options:
        option = m[key]
        fields(option, "algorithm categories sha256 size")
        demand(option["algorithm"] == capability, "Unknown optional feature algorithm")
        fields(option["categories"], " ".join(categories))
        seen_ids = set()
        for ids in option["categories"].values():
            demand(type(ids) is list and 0 < len(ids) <= 10000, "Invalid optional feature category size")
            for sid in ids:
                integer(sid, 1, 0xffffffff)
            demand(ids == sorted(set(ids)) and not seen_ids.intersection(ids),
                   "Duplicate, overlapping or unsorted feature IDs")
            seen_ids.update(ids)
        hash_size({k: option[k] for k in ("sha256", "size")})
        integer(option["size"], 8, MAX_ASSET)
    if schema == 4:
        option = m["string_modes"]
        fields(option, "algorithm payload outputs")
        demand(option["algorithm"] == modes.CAPABILITY and option["payload"] == modes.PAYLOAD,
               "Unknown string mode algorithm or payload")
        demand(type(option["outputs"]) is list and len(option["outputs"]) == 12,
               "String modes require all 12 equipment, food and junk combinations")
        expected = {(n, f, j) for n in NAMING_PROFILES for f in modes.FOOD_PROFILES for j in modes.JUNK_PROFILES}
        seen = set()
        for output in option["outputs"]:
            fields(output, "naming food junk sha256 size")
            key = (output["naming"], output["food"], output["junk"])
            demand(all(type(part) is str for part in key) and key in expected and key not in seen,
                   "Duplicate or unsupported string mode combination")
            seen.add(key)
            hash_size({k: output[k] for k in ("sha256", "size")})
            integer(output["size"], 8, MAX_ASSET)
            if key == (FULL, modes.FOOD_DEFAULT, modes.JUNK_DEFAULT):
                reference = payloads[f"payload/strings/seventysix_{game['language']}.strings"]
                demand(all(output[k] == reference[k] for k in ("sha256", "size")),
                       "Default string mode disagrees with canonical content")
            if key == (VANILLA, modes.FOOD_DEFAULT, modes.JUNK_DEFAULT):
                demand(all(output[k] == m["equipment_naming"][k] for k in ("sha256", "size")),
                       "Native equipment mode disagrees with equipment output")
    return m


class SignedRelease:
    def __init__(self, folder, raw, signature, keys=None):
        self.folder = Path(folder)
        envelope = strict_json(signature, MAX_SIGNATURE)
        fields(envelope, "schema algorithm key_id signature")
        integer(envelope["schema"], 1, 1)
        demand(envelope["algorithm"] == "Ed25519", "Unsupported signature algorithm")
        plain(envelope["key_id"], 100)
        keys = TRUSTED_KEYS if keys is None else keys
        demand(
            envelope["key_id"] in keys,
            "This package is not signed by a trusted KKS publisher",
        )
        demand(type(envelope["signature"]) is str, "Invalid signature encoding")
        demand(len(raw) <= MAX_MANIFEST, "Manifest is too large")
        try:
            sig = base64.b64decode(envelope["signature"], validate=True)
            demand(len(sig) == 64, "Invalid signature length")
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(keys[envelope["key_id"]])).verify(
                sig, DOMAIN + raw
            )
        except (ValueError, InvalidSignature) as e:
            raise SafetyError("The KKS package signature is invalid") from e
        self.manifest = validate_manifest(strict_json(raw))
        self.raw = raw
        self.signature = signature
        self.manifest_digest = digest(raw)
        self.installer_plate = None
        self.naming = FULL
        self.perks = ON
        self.food = modes.FOOD_DEFAULT
        self.junk = modes.JUNK_DEFAULT
        self.name = "KKS " + self.manifest["content_version"]
        language = self.manifest["game"]["language"]
        if language != "en":
            self.name += " " + CONTENT_NAMES[language]
        self.targets = self.manifest["targets"]
        self.by_path = {t["path"]: t for t in self.targets}
        self.files = {f["path"]: f for f in self.manifest["files"]}
        self.data = {
            "schema": 1,
            "release": self.name,
            "supported_build": self.manifest["game"]["build_label"],
            "identity": self.manifest["game"]["identity"],
            "targets": self.targets,
        }

    def with_naming(self, naming):
        return self.with_features(naming=naming)

    def with_perks(self, perks):
        return self.with_features(perks=perks)

    def with_features(self, *, naming=None, perks=None, food=None, junk=None):
        naming = self.naming if naming is None else naming
        perks = self.perks if perks is None else perks
        food = self.food if food is None else food
        junk = self.junk if junk is None else junk
        demand(food in modes.FOOD_PROFILES and junk in modes.JUNK_PROFILES, "Unknown food or junk mode")
        demand((food == modes.FOOD_DEFAULT and junk == modes.JUNK_DEFAULT) or "string_modes" in self.manifest,
               "This content package does not support food or junk choices")
        demand(naming in NAMING_PROFILES, "Unknown equipment naming profile")
        demand(perks in PERK_PROFILES, "Unknown perk card choice")
        demand(naming == FULL or "equipment_naming" in self.manifest,
               "This content package does not support Vanilla Equipment Naming")
        demand(perks == ON or "perk_cards" in self.manifest,
               "This content package does not support turning off KKS Perk Cards")
        if (naming, perks, food, junk) == (self.naming, self.perks, self.food, self.junk):
            return self
        result = copy(self)
        result.naming = naming
        result.perks = perks
        result.food, result.junk = food, junk
        # Always rebuild the view from authenticated canonical metadata.
        result.targets = deepcopy(self.manifest["targets"])
        result.files = {f["path"]: dict(f) for f in self.manifest["files"]}
        result.name = "KKS " + self.manifest["content_version"]
        language = profile_language(self.manifest["profile"])
        if language != "en":
            result.name += " " + CONTENT_NAMES[language]
        for key, extension, cache_path, transform in result._derived():
            option = self.manifest[key]
            target = next(t for t in result.targets if t["path"] == f"Data/strings/seventysix_{language}.{extension}")
            target.update(after_sha256=option["sha256"], after_size=option["size"])
            result.files[target["payload"]].update(sha256=option["sha256"], size=option["size"])
        if "string_modes" in self.manifest:
            option = result._mode_output()
            target = next(t for t in result.targets if t["path"] == f"Data/strings/seventysix_{language}.strings")
            target.update(after_sha256=option["sha256"], after_size=option["size"])
            result.files[target["payload"]].update(sha256=option["sha256"], size=option["size"])
        if naming == VANILLA:
            result.name += " — Vanilla Equipment Naming"
        if perks == OFF:
            result.name += " — Vanilla Perk Cards"
        if food != modes.FOOD_DEFAULT:
            result.name += " — " + modes.FOOD_LABELS[food]
        if junk != modes.JUNK_DEFAULT:
            result.name += " — Junk: " + modes.JUNK_LABELS[junk]
        result.by_path = {t["path"]: t for t in result.targets}
        result.data = dict(self.data, targets=result.targets, release=result.name)
        return result

    def _derived(self):
        if self.naming == VANILLA and "string_modes" not in self.manifest:
            yield "equipment_naming", "strings", "derived/vanilla-equipment.strings", reset_equipment
        if self.perks == OFF:
            yield "perk_cards", "dlstrings", "derived/vanilla-perks.dlstrings", reset_perks

    def _mode_output(self):
        return next(o for o in self.manifest["string_modes"]["outputs"]
                    if (o["naming"], o["food"], o["junk"]) == (self.naming, self.food, self.junk))

    def _mode_cache(self):
        if "string_modes" in self.manifest and (self.naming, self.food, self.junk) != (FULL, modes.FOOD_DEFAULT, modes.JUNK_DEFAULT):
            return f"derived/{self.naming}-{self.food}-{self.junk}.strings"

    def _patch(self):
        item = self.files[modes.PAYLOAD]
        raw = self.payload(modes.PAYLOAD, item["sha256"]).read_bytes()
        ids = set().union(*(set(v) for v in self.manifest["equipment_naming"]["categories"].values()))
        return modes.decode_patch(strict_json(raw, modes.MAX_PATCH), ids)

    def prepare_naming(self, game):
        self.prepare_features(game)

    def prepare_features(self, game):
        """Generate only in cache, before any game transaction; verify the signed output."""
        if self.naming == FULL and self.perks == ON and not self._mode_cache():
            return
        source = self.with_features(naming=FULL, perks=ON, food=modes.FOOD_DEFAULT, junk=modes.JUNK_DEFAULT)
        source.verify_payloads()
        from .ba2 import BA2
        archive = BA2(safe_path(Path(game), LOCALIZATION, regular=True))
        language = profile_language(self.manifest["profile"])
        for key, extension, cache_path, transform in self._derived():
            target = source.by_path[f"Data/strings/seventysix_{language}.{extension}"]
            vanilla = archive.extract(f"strings/seventysix_{language}.{extension}")
            demand(len(vanilla) == target["vanilla_size"] and digest(vanilla) == target["vanilla_sha256"],
                   "Optional features require the certified vanilla string baseline")
            canonical = source.payload(target["payload"], target["after_sha256"]).read_bytes()
            option = self.manifest[key]
            derived = transform(canonical, vanilla, option["categories"])
            demand(len(derived) == option["size"] and digest(derived) == option["sha256"],
                   "Derived feature output does not match its signed checksum")
            durable_bytes(safe_path(self.folder, cache_path, regular=True), derived)
        if self._mode_cache():
            target = source.by_path[f"Data/strings/seventysix_{language}.strings"]
            canonical = source.payload(target["payload"], target["after_sha256"]).read_bytes()
            derived = modes.apply_modes(canonical, source._patch(), self.food, self.junk)
            if self.naming == VANILLA:
                vanilla = archive.extract(f"strings/seventysix_{language}.strings")
                demand(len(vanilla) == target["vanilla_size"] and digest(vanilla) == target["vanilla_sha256"],
                       "Optional features require the certified vanilla string baseline")
                derived = reset_equipment(derived, vanilla, self.manifest["equipment_naming"]["categories"])
            option = self._mode_output()
            demand(len(derived) == option["size"] and digest(derived) == option["sha256"],
                   "Derived string mode output does not match its signed checksum")
            durable_bytes(safe_path(self.folder, self._mode_cache(), regular=True), derived)

    @classmethod
    def load(cls, folder, keys=None):
        folder = Path(folder)
        raw = bounded_file(safe_path(folder, "manifest.json", regular=True), MAX_MANIFEST)
        sig = bounded_file(safe_path(folder, "manifest.sig.json", regular=True), MAX_SIGNATURE)
        return cls(folder, raw, sig, keys)

    def payload(self, relative, expected):
        demand(
            relative in self.files and self.files[relative]["sha256"] == expected,
            "Unexpected payload request",
        )
        language = profile_language(self.manifest["profile"])
        cache_path = next((path for _, ext, path, _ in self._derived()
                           if relative == f"payload/strings/seventysix_{language}.{ext}"), relative)
        if self._mode_cache() and relative == f"payload/strings/seventysix_{language}.strings":
            cache_path = self._mode_cache()
        p = safe_path(self.folder, cache_path, regular=True)
        demand(
            p.is_file()
            and p.stat().st_size == self.files[relative]["size"]
            and hash_file(p) == expected,
            "A cached payload is missing or damaged. Select the same content ZIP again: "
            + relative,
        )
        return p

    def verify_payloads(self):
        if self.naming == VANILLA or self.perks == OFF or self._mode_cache():
            # Repairability depends on the canonical authenticated cache. Derived
            # bytes are regenerated before installation and checked by payload().
            self.with_features(naming=FULL, perks=ON, food=modes.FOOD_DEFAULT, junk=modes.JUNK_DEFAULT).verify_payloads()
            return
        for f in self.files.values():
            self.payload(f["path"], f["sha256"])
        if "string_modes" in self.manifest:
            from .string_tables import read_table
            patch = self._patch()
            language = profile_language(self.manifest["profile"])
            item = self.files[f"payload/strings/seventysix_{language}.strings"]
            ids = {sid for sid, _ in read_table(self.payload(item["path"], item["sha256"]).read_bytes(), "strings")}
            demand(all(set(values) <= ids for group in patch.values() for values in group.values()),
                   "String mode IDs are missing from content")


def bounded_file(path, limit):
    with Path(path).open("rb") as f:
        data = f.read(limit + 1)
    demand(len(data) <= limit, "Saved data exceeds the supported size")
    return data


def _container(file):
    file.seek(0, 2)
    size = file.tell()
    demand(
        22 <= size <= MAX_PACKAGE,
        "Content ZIP is incomplete or exceeds the supported size",
    )
    file.seek(0)
    demand(
        file.read(4) == b"PK\x03\x04",
        "Self-extracting or prefixed ZIP files are not supported",
    )
    # Small fixed entry count: bound the central directory before ZipFile allocates it.
    file.seek(size - 22)
    eocd = file.read(22)
    sig, disk, cd_disk, disk_n, n, cd_size, cd_offset, comment = struct.unpack("<4s4H2IH", eocd)
    demand(
        sig == b"PK\x05\x06"
        and disk == cd_disk == 0
        and disk_n == n
        and 7 <= n <= 13
        and comment == 0,
        "Unsupported, multipart, ZIP64, or malformed ZIP directory",
    )
    demand(
        cd_size <= 65536 and cd_offset + cd_size == size - 22,
        "Invalid ZIP directory bounds or trailing data",
    )
    z = zipfile.ZipFile(file)
    infos = z.infolist()
    demand(len(infos) == n, "ZIP directory count mismatch")
    seen = set()
    total = 0
    for i in infos:
        name = i.filename
        demand(
            name == i.orig_filename
            and name not in seen
            and name
            in set().union(*(profile_payloads(p) for p in PROFILES))
            | {"manifest.json", "manifest.sig.json"}
            | {modes.PAYLOAD, INSTALLER_PLATE}
            | DIRECTORIES,
            "Unexpected, duplicate or unsafe ZIP path",
        )
        seen.add(name)
        demand(
            i.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
            and not (i.flag_bits & ~0x808),
            "Unsupported ZIP flags or compression",
        )
        demand(i.volume == 0 and not i.extra and not i.comment, "Unsupported ZIP metadata")
        mode = i.external_attr >> 16
        demand(
            not stat.S_IFMT(mode)
            or stat.S_ISREG(mode)
            or (name in DIRECTORIES and stat.S_ISDIR(mode)),
            "Links and special files are forbidden",
        )
        if name == "manifest.json":
            limit = MAX_MANIFEST
        elif name == "manifest.sig.json":
            limit = MAX_SIGNATURE
        elif name == modes.PAYLOAD:
            limit = modes.MAX_PATCH
        elif name == INSTALLER_PLATE:
            limit = MAX_INSTALLER_PLATE
        elif name in DIRECTORIES:
            limit = 0
        elif name in {TRANSLATION_PAYLOAD} | {
            f"payload/interface/translate_{lang}.txt" for lang in LOCALIZED_PROFILES
        }:
            limit = MAX_TRANSLATION
        else:
            limit = MAX_ASSET
        demand(
            i.file_size <= limit and i.compress_size <= MAX_PACKAGE,
            "ZIP entry exceeds the supported size",
        )
        total += i.file_size
    demand(
        any(profile_payloads(p) | {"manifest.json", "manifest.sig.json"} <= seen for p in PROFILES)
        and (n <= 12 or INSTALLER_PLATE in seen)
        and total <= MAX_PACKAGE + MAX_MANIFEST + MAX_SIGNATURE,
        "Incomplete or oversized content package",
    )
    # Reject hidden data/local aliases and central/local size disagreement.
    ordered = sorted(infos, key=lambda i: i.header_offset)
    expected = 0
    for i in ordered:
        demand(i.header_offset == expected, "Overlapping or hidden ZIP entries")
        file.seek(i.header_offset)
        header = file.read(30)
        demand(len(header) == 30, "Truncated local ZIP header")
        h = struct.unpack("<4s5H3I2H", header)
        demand(
            h[0] == b"PK\x03\x04"
            and h[2] == i.flag_bits
            and h[3] == i.compress_type
            and h[10] == 0,
            "Local ZIP header mismatch",
        )
        name_bytes = file.read(h[9])
        demand(name_bytes == i.filename.encode("utf-8"), "Local ZIP filename mismatch")
        end = file.tell() + i.compress_size
        if i.flag_bits & 8:
            file.seek(end)
            descriptor = file.read(16)
            demand(
                len(descriptor) == 16
                and struct.unpack("<4sIII", descriptor)
                == (b"PK\x07\x08", i.CRC, i.compress_size, i.file_size),
                "Invalid ZIP data descriptor",
            )
            end += 16
        else:
            demand(
                h[6:9] == (i.CRC, i.compress_size, i.file_size),
                "Local ZIP sizes disagree",
            )
        expected = end
    demand(expected == cd_offset, "Hidden or truncated ZIP content")
    return z


def import_package(path, cache, keys=None):
    """Import into app state only, never the game targets; verify before publication."""
    path = Path(path)
    demand(path.suffix.lower() == ".zip", "Select a complete KKS content ZIP")
    cache = Path(cache)
    stage = safe_path(cache, "import-" + uuid.uuid4().hex)
    stage.mkdir(parents=True)
    try:
        with path.open("rb") as handle:
            with _container(handle) as z:
                raw = z.read("manifest.json")
                sig = z.read("manifest.sig.json")
                release = SignedRelease(stage, raw, sig, keys)
                plate = None
                expected = set(release.files) | {"manifest.json", "manifest.sig.json"}
                if "installer_plate" in release.manifest:
                    expected.add(INSTALLER_PLATE)
                demand(
                    {i.filename for i in z.infolist() if i.filename not in DIRECTORIES}
                    == expected,
                    "ZIP files do not match the signed asset profile",
                )
                if INSTALLER_PLATE in expected:
                    metadata = release.manifest["installer_plate"]
                    demand(z.getinfo(INSTALLER_PLATE).file_size == metadata["size"],
                           "Installer plate length disagrees with its signed manifest")
                    plate = z.read(INSTALLER_PLATE)
                    demand(plate_metadata(plate) == metadata, "Installer plate checksum failed")
                for f in release.files.values():
                    info = z.getinfo(f["path"])
                    demand(
                        info.file_size == f["size"],
                        "Payload length disagrees with its signed manifest",
                    )
                    p = safe_path(stage, f["path"], regular=True)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    h = hashlib.sha256()
                    count = 0
                    with z.open(info) as src, p.open("xb") as dst:
                        while block := src.read(min(1024 * 1024, f["size"] - count + 1)):
                            count += len(block)
                            demand(
                                count <= f["size"],
                                "Decompressed payload exceeds its signed size",
                            )
                            h.update(block)
                            dst.write(block)
                        dst.flush()
                        os.fsync(dst.fileno())
                    demand(
                        count == f["size"] and h.hexdigest() == f["sha256"],
                        "Payload checksum failed",
                    )
                durable_bytes(stage / "manifest.json", raw)
                durable_bytes(stage / "manifest.sig.json", sig)
        release.verify_payloads()
        destination = safe_path(cache, release.manifest_digest)
        if destination.exists():
            demand(destination.is_dir(), "Invalid package cache destination")
            # A fully verified reimport may repair this exact content-addressed cache,
            # including a corrupted descriptor. It cannot select another release.
            for f in release.files.values():
                target = safe_path(destination, f["path"], regular=True)
                target.parent.mkdir(parents=True, exist_ok=True)
                os.replace(safe_path(stage, f["path"], regular=True), target)
                sync_directory(target.parent)
            durable_bytes(safe_path(destination, "manifest.json", regular=True), raw)
            durable_bytes(safe_path(destination, "manifest.sig.json", regular=True), sig)
        else:
            os.replace(stage, destination)
            sync_directory(cache)
        result = SignedRelease.load(destination, keys)
        result.verify_payloads()
        # Artwork is used only by this selection in the UI, never cached or restored.
        result.installer_plate = plate
        return result
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError) as e:
        if isinstance(e, SafetyError):
            raise
        raise SafetyError("Could not verify this content ZIP: " + str(e)) from e
    # Failed staging is retained as untrusted import-* data, never used as a release.
