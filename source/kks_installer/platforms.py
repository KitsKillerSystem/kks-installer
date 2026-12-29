"""Installation discovery and Windows safety guards (no registry writes)."""

from contextlib import contextmanager
from pathlib import Path
import ctypes, os, re, hashlib


class SafetyError(RuntimeError):
    pass


PATH_LIMIT = "The game folder path is too long for Windows. Keep the backups and use a shorter library path."


def _units(path):
    return len(str(path).encode("utf-16-le", "surrogatepass")) // 2


def check_game_path(path):
    # Store clients and pre-existing records use ordinary paths. Do not
    # interpret an inaccessible target as a file that used to be absent.
    if os.name == "nt" and _units(path) >= 260:
        raise SafetyError(PATH_LIMIT)


def _state_root(root, parts):
    # Only internal state is eligible for extended-length local paths. Apply
    # the prefix before walking any components, so checks and writes use the
    # same namespace. The root kept in the receipts stays unchanged.
    if os.name != "nt":
        return root
    if parts[0] not in (".kks-manager", ".kks-installer-1.0.0"):
        # An inaccessible historical receipt or pending journal must never
        # look absent. Unknown namespaces do not receive extended access.
        if parts[0].casefold().startswith(".kks-"):
            check_game_path(root.joinpath(*parts))
        return root
    if _units(root) < 96:
        return root
    if not re.fullmatch("[A-Za-z]:", root.drive) or not root.is_absolute():
        raise SafetyError(PATH_LIMIT)
    if any(p.endswith((" ", ".")) or os.path.isreserved(p) for p in (*root.parts[1:], *parts)):
        raise SafetyError("Unsafe managed path")
    return Path("\\\\?\\" + str(root))


def safe_path(root, relative, *, regular=False):
    root = Path(root).resolve()
    if (
        not isinstance(relative, str)
        or "\\" in relative
        or ":" in relative
        or relative.startswith("/")
    ):
        raise SafetyError("Invalid managed path")
    parts = relative.split("/")
    if not parts or any(p in ("", ".", "..") for p in parts):
        raise SafetyError("Unsafe managed path")
    if parts[0].lower() == "data":
        check_game_path(root.joinpath(*parts))
    path = _state_root(root, parts)
    for part in parts:
        path /= part
        if path.exists() or path.is_symlink():
            info = path.lstat()
            if path.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                raise SafetyError(f"Reparse points are not supported: {relative}")
            if path.is_file() and info.st_nlink > 1:
                raise SafetyError(f"Hard-linked files are not supported: {relative}")
    if regular and path.exists() and not path.is_file():
        raise SafetyError(f"Expected a regular file: {relative}")
    return path


def game_running():
    if os.name != "nt":
        return False
    from ctypes import wintypes as w

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", w.DWORD),
            ("cntUsage", w.DWORD),
            ("th32ProcessID", w.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", w.DWORD),
            ("cntThreads", w.DWORD),
            ("th32ParentProcessID", w.DWORD),
            ("pcPriClassBase", w.LONG),
            ("dwFlags", w.DWORD),
            ("szExeFile", w.WCHAR * 260),
        ]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]
    k.CreateToolhelp32Snapshot.restype = w.HANDLE
    k.Process32FirstW.argtypes = [w.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    k.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    k.CloseHandle.argtypes = [w.HANDLE]
    handle = k.CreateToolhelp32Snapshot(2, 0)
    if handle == ctypes.c_void_p(-1).value:
        raise SafetyError("Unable to check whether Fallout 76 is running")
    try:
        p = PROCESSENTRY32W()
        p.dwSize = ctypes.sizeof(p)
        ok = k.Process32FirstW(handle, ctypes.byref(p))
        if not ok:
            raise SafetyError("Unable to enumerate running programs")
        while ok:
            if p.szExeFile.lower() in ("fallout76.exe", "project76_gamepass.exe", "project76.exe"):
                return True
            ok = k.Process32NextW(handle, ctypes.byref(p))
        return False
    finally:
        k.CloseHandle(handle)


@contextmanager
def game_guard(executable, expected_hash=None):
    """Deny opens of the verified executable during a modifying transaction."""
    if game_running():
        raise SafetyError("Close Fallout 76 before continuing")
    if os.name != "nt":
        yield
        return
    from ctypes import wintypes as w

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [
        w.LPCWSTR,
        w.DWORD,
        w.DWORD,
        ctypes.c_void_p,
        w.DWORD,
        w.DWORD,
        w.HANDLE,
    ]
    k.CreateFileW.restype = w.HANDLE
    k.CloseHandle.argtypes = [w.HANDLE]
    handle = k.CreateFileW(str(executable), 0x80000000, 0, None, 3, 0x80, None)
    if handle == ctypes.c_void_p(-1).value:
        raise SafetyError("The game executable is in use. Close the game and pause game updates")
    try:
        if expected_hash is not None:
            k.ReadFile.argtypes = [
                w.HANDLE,
                ctypes.c_void_p,
                w.DWORD,
                ctypes.POINTER(w.DWORD),
                ctypes.c_void_p,
            ]
            buffer = ctypes.create_string_buffer(1024 * 1024)
            count = w.DWORD()
            h = hashlib.sha256()
            while True:
                if not k.ReadFile(handle, buffer, len(buffer), ctypes.byref(count), None):
                    raise SafetyError("Unable to verify the locked game executable")
                if not count.value:
                    break
                h.update(buffer.raw[: count.value])
            if h.hexdigest() != expected_hash:
                raise SafetyError("Game executable changed before the write lock was acquired")
        yield
    finally:
        k.CloseHandle(handle)


@contextmanager
def operation_lock(path):
    """OS lock releases on process death; the harmless lock file is retained."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as f:
        if f.tell() == 0:
            f.write(b"\0")
            f.flush()
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as e:
            raise SafetyError("Another KKS operation is already running") from e
        try:
            yield
        finally:
            f.seek(0)
            if os.name == "nt":
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def discover():
    candidates = []
    steam = []
    if os.name == "nt":
        import winreg

        for hive, key, value in [
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
        ]:
            try:
                with winreg.OpenKey(hive, key) as k:
                    steam.append(Path(winreg.QueryValueEx(k, value)[0]))
            except OSError:
                pass
        for hive in [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]:
            for key in [
                r"SOFTWARE\Bethesda Softworks\Fallout76",
                r"SOFTWARE\WOW6432Node\Bethesda Softworks\Fallout76",
            ]:
                try:
                    with winreg.OpenKey(hive, key) as k:
                        candidates.append(Path(winreg.QueryValueEx(k, "Installed Path")[0]))
                except OSError:
                    pass
    steam += [Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Steam"]
    for base in list(steam):
        file = base / "steamapps/libraryfolders.vdf"
        if file.is_file():
            text = file.read_text("utf8", errors="replace")
            steam += [
                Path(x.replace("\\\\", "\\")) for x in re.findall(r'"path"\s*"([^"]+)"', text)
            ]
    for base in steam:
        manifest = base / "steamapps/appmanifest_1151340.acf"
        if manifest.is_file():
            match = re.search(
                r'"installdir"\s*"([^"]+)"', manifest.read_text("utf8", errors="replace")
            )
            if match and "/" not in match[1] and "\\" not in match[1]:
                candidates.append(base / "steamapps/common" / match[1])
        candidates.append(base / "steamapps/common/Fallout76")
    if os.name == "nt":
        for drive in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            for name in ("Fallout 76", "Fallout76"):
                candidates.extend(
                    [
                        Path(f"{drive}:/XboxGames") / name / "Content",
                        Path(f"{drive}:/XboxGames") / name,
                    ]
                )
    found = []
    seen = set()
    xbox_candidates = [path for path in candidates if (path / "Project76_GamePass.exe").is_file()]
    from .storefront import xbox_registration, xbox_root_matches
    registration = xbox_registration() if xbox_candidates else None
    for path in candidates:
        if ((path / "Data").is_dir() and (
                (path / "Fallout76.exe").is_file() or
                (path in xbox_candidates and xbox_root_matches(path, registration)))):
            resolved = path.resolve()
            key = str(resolved).casefold()
            if key not in seen:
                found.append(str(resolved))
                seen.add(key)
    return found


def launch_identity(game):
    """Return a single registered platform and build, or no safe launch target."""
    if os.name != "nt":
        return None
    from .storefront import STEAM_EXE, XBOX_EXE, registered_steam_build, xbox_registration, xbox_root_matches

    try:
        root = Path(game).resolve(strict=True)
        steam = safe_path(root, STEAM_EXE, regular=True).is_file()
        xbox = safe_path(root, XBOX_EXE, regular=True).is_file()
        if steam == xbox:
            return None
        if xbox:
            # The signed registration validates the family, application ID and
            # launcher. Match the selected Content folder to the mounted files.
            registration = xbox_registration()
            if xbox_root_matches(root, registration):
                return "xbox-pc", registration[0]
            return None

        build = registered_steam_build(root)
        if build is None:
            return None
        # The Steam URI has no directory argument. Refuse ambiguous copies.
        registered = {
            Path(folder).resolve() for folder in discover()
            if (Path(folder) / STEAM_EXE).is_file() and registered_steam_build(Path(folder))
        }
        if registered == {root}:
            return "steam", build
    except (OSError, RuntimeError, UnicodeError, ValueError):
        return None
    return None


def can_launch(game):
    return launch_identity(game) is not None


def launch_game(game, *, expected_storefront=None, expected_build=None):
    """Only request a fixed storefront target. Never run a file from the game folder."""
    from .storefront import XBOX_FAMILY

    target = launch_identity(game)
    if (not target or (expected_storefront is not None and target[0] != expected_storefront)
            or (expected_build is not None and target[1] != expected_build)):
        raise SafetyError("The selected installation changed. Check the game folder before launching.")
    if game_running():
        raise SafetyError("Fallout 76 is already running")
    try:
        if target[0] == "xbox-pc":
            os.startfile("shell:AppsFolder\\" + XBOX_FAMILY + "!Fallout76")
        else:
            os.startfile("steam://rungameid/1151340")
    except OSError as error:
        raise SafetyError("Windows could not start Fallout 76. Open the selected store and try again.") from error
