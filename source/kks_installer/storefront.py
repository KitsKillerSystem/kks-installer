"""Storefront identity and write guards for signed KKS content."""

from contextlib import ExitStack, contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from .ba2 import hash_file
from .engine import demand
from .platforms import game_guard, game_running, safe_path


MASTER = "Data/SeventySix.esm"
STEAM_EXE = "Fallout76.exe"
XBOX_EXE = "Project76_GamePass.exe"
XBOX_FAMILY = "BethesdaSoftworks.Fallout76-PC_3275kfvn8vcwc"
XBOX_BASE_VERSION = "1.0.176.0"
DEC10_EXE = "60103965130f5efa35db6bc919316cc98b2e4de473f7bf90576e89812d0ff55b"
DEC10_MASTER = "d60b875c08cf37f4afcc6bb698581b2b1d475806e0e0de227a4bbe796af039ed"


def xbox_registration():
    if os.name != "nt":
        return None
    windows = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    powershell = windows / "System32/WindowsPowerShell/v1.0/powershell.exe"
    query = (
        "$ErrorActionPreference='Stop';"
        "[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
        "$p=@(Get-AppxPackage -Name 'BethesdaSoftworks.Fallout76-PC' | Where-Object "
        "{$_.PackageFamilyName -ceq '" + XBOX_FAMILY + "' -and "
        "$_.SignatureKind -eq 'Store' -and $_.Status -eq 'Ok' -and $_.Architecture -eq 'X64'});"
        "if($p.Count -ne 1){exit 2};"
        "$m=Get-AppxPackageManifest -Package $p[0].PackageFullName;"
        "$a=@($m.Package.Applications.Application | Where-Object "
        "{$_.Id -ceq 'Fallout76' -and $_.Executable -ceq 'GameLaunchHelper.exe'});"
        "if($a.Count -ne 1){exit 2};"
        "$p[0] | Select-Object PackageFullName,InstallLocation,Version | "
        "ConvertTo-Json -Compress"
    )
    try:
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-Command", query],
            capture_output=True, encoding="utf-8", errors="strict", timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if result.returncode:
            return None
        value = json.loads(result.stdout)
        full_name = value["PackageFullName"]
        match = re.fullmatch(r"BethesdaSoftworks\.Fallout76-PC_(\d+(?:\.\d+){3})_x64__3275kfvn8vcwc", full_name)
        if match and Path(value["InstallLocation"]).is_absolute():
            return full_name, match[1], Path(value["InstallLocation"])
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return None
    return None


def xbox_root_matches(root, registration):
    if registration is None:
        return False
    registered = registration[2]
    try:
        return all(
            os.path.samestat(safe_path(root, name, regular=True).stat(), (registered / name).stat())
            for name in (XBOX_EXE, "GameLaunchHelper.exe", MASTER)
        )
    except (OSError, RuntimeError):
        return False


def registered_steam_build(root):
    if root.parent.name.casefold() != "common":
        return None
    manifest = root.parent.parent / "appmanifest_1151340.acf"
    try:
        if manifest.stat().st_size > 1024 * 1024:
            return None
        text = manifest.read_text("utf-8")
    except (OSError, UnicodeError):
        return None
    entries = {}
    for key in ("appid", "installdir", "buildid", "StateFlags"):
        names = re.findall(r'"' + key + r'"\s*"([^"]+)"', text, re.IGNORECASE)
        if len(names) != 1:
            return None
        entries[key] = names[0]
    if (entries["appid"] == "1151340" and entries["installdir"].casefold() == root.name.casefold()
            and entries["StateFlags"] == "4" and re.fullmatch(r"[1-9][0-9]{0,12}", entries["buildid"])):
        return entries["buildid"]
    return None


class Storefront:
    def __init__(self, root, *, compatibility=False):
        self.root = root
        self.compatibility = compatibility
        self.active = None
        steam = (root / STEAM_EXE).is_file()
        xbox = (root / XBOX_EXE).is_file()
        demand(steam != xbox, "Choose an unambiguous Fallout 76 Steam or Xbox PC folder")
        self.name = "xbox-pc" if xbox else "steam"
        if xbox:
            demand(xbox_root_matches(root, xbox_registration()), "Choose the registered Xbox PC Fallout 76 Content folder")

    def current_build(self):
        if self.name == "steam":
            return registered_steam_build(self.root)
        registration = xbox_registration()
        demand(xbox_root_matches(self.root, registration), "Xbox registration or game install changed")
        return registration[0]

    def _steam_compatibility(self, release, build):
        if not self.compatibility or not build or not hasattr(release, "manifest"):
            return False
        baseline = release.manifest["game"]["baseline_id"]
        match = re.match(r"steam-([0-9]+)-", baseline)
        return bool(match and int(build) > int(match[1]))

    def pin(self, release):
        expected = {row["path"]: row["sha256"] for row in release.data["identity"]}
        build = self.current_build()
        if self.name == "steam":
            demand(build is not None, "Compatibility Mode needs a fully installed, registered Steam game")
            executable_hash = hash_file(safe_path(self.root, STEAM_EXE, regular=True))
            allowed = executable_hash == expected[STEAM_EXE]
            demand(allowed or self._steam_compatibility(release, build),
                   "Unsupported or changed game build: Fallout76.exe. Check Nexus for an updated package or enable Compatibility Mode.")
        else:
            executable_hash = None
            version = build.split("_")[1]
            demand(version == XBOX_BASE_VERSION or
                   (self.compatibility and tuple(map(int, version.split("."))) > (1, 0, 176, 0)),
                   "Xbox PC build changed. Check Nexus or enable Compatibility Mode.")
        master_hash = hash_file(safe_path(self.root, MASTER, regular=True))
        if master_hash != expected[MASTER]:
            known_patch = (
                self.compatibility and self.name == "steam" and build == "27263464"
                and executable_hash == DEC10_EXE and master_hash == DEC10_MASTER
                and release.manifest["game"]["baseline_id"].startswith("steam-27045264-")
            ) if hasattr(release, "manifest") else False
            demand(known_patch, "Unsupported or changed game build: " + MASTER)
        return {"platform": self.name, "build": build, "exe": executable_hash, "master": master_hash}

    def check_active(self):
        demand(not game_running(), "Fallout 76 started during installation; stop and recover")
        demand(self.active is not None and self.current_build() == self.active["build"],
               "The registered game build changed; recovery is held for the recorded build")

    @contextmanager
    def guard(self, release, expected_pin=None):
        pin = self.pin(release)
        demand(expected_pin is None or pin == expected_pin, "Recovery is held for the recorded game build")
        with ExitStack() as stack:
            if self.name == "steam":
                stack.enter_context(game_guard(safe_path(self.root, STEAM_EXE, regular=True), pin["exe"]))
            stack.enter_context(master_guard(safe_path(self.root, MASTER, regular=True), pin["master"]))
            self.active = pin
            try:
                self.check_active()
                yield pin
            finally:
                self.active = None


@contextmanager
def windows_handle(path, access):
    import msvcrt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = (
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    )
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    handle = kernel.CreateFileW(str(path), access, 0, None, 3, 0x80, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except Exception:
        kernel.CloseHandle(handle)
        raise
    with os.fdopen(fd, "rb") as stream:
        yield kernel, handle, stream


@contextmanager
def master_guard(path, sha):
    demand(not game_running(), "Close Fallout 76 before continuing")
    with windows_handle(path, 0x80000000) as (_, _, stream):
        demand(hashlib.file_digest(stream, "sha256").hexdigest() == sha, "The game master changed")
        yield
