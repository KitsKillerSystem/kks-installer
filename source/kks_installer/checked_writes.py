"""Verified Game Pass and compatibility-mode moves with recoverable custody."""

import ctypes
from ctypes import wintypes
import hashlib
import re
import uuid

from .engine import demand, durable_json, file_hash, is_digest
from .packages import bounded_file, fields, strict_json
from .platforms import safe_path
from .storefront import windows_handle


class RenameInfo(ctypes.Structure):
    _fields_ = [
        ("replace", wintypes.DWORD),
        ("root", wintypes.HANDLE),
        ("length", wintypes.DWORD),
        ("name", wintypes.WCHAR * 1),
    ]


def move_verified(source, destination, expected):
    with windows_handle(source, 0x80010000) as (kernel, handle, stream):
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
        demand(actual == expected, f"File changed before protected move: {source.name}")
        name = str(destination).encode("utf-16-le")
        size = max(ctypes.sizeof(RenameInfo), RenameInfo.name.offset + len(name) + 2)
        buffer = ctypes.create_string_buffer(size)
        RenameInfo.from_buffer(buffer).length = len(name)
        ctypes.memmove(ctypes.addressof(buffer) + RenameInfo.name.offset, name, len(name))
        rename = kernel.SetFileInformationByHandle
        rename.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
        rename.restype = wintypes.BOOL
        if not rename(handle, 3, buffer, size):
            raise ctypes.WinError(ctypes.get_last_error())


class CheckedWrites:
    def __init__(self, root, state, check, event):
        self.root = root
        self.state = state
        self.check = check
        self.event = event

    @property
    def pending(self):
        return safe_path(self.state, "checked-move/pending.json", regular=True)

    def _target(self, relative):
        demand(
            isinstance(relative, str) and re.fullmatch(
                r"Data/(?:SeventySix - (?:Localization|Interface(?:_[a-zA-Z0-9-]+)?)\.ba2"
                r"|strings/seventysix_[a-zA-Z0-9-]+\.(?:strings|dlstrings|ilstrings))",
                relative,
            ),
            "Invalid protected move target",
        )
        return safe_path(self.root, relative, regular=True)

    def _custody(self, move_id):
        demand(isinstance(move_id, str) and re.fullmatch(r"[a-f0-9]{32}", move_id),
               "Invalid protected move identifier")
        return safe_path(self.state, f"checked-move/{move_id}.bin", regular=True)

    def _retire(self, custody, expected):
        if custody.exists():
            demand(file_hash(custody) == expected, "Protected recovery original changed")
        self.pending.unlink()
        if custody.exists():
            custody.unlink()

    def write(self, path, before, after, stage=None):
        self.check()
        demand(not self.pending.exists(), "Recover the unfinished protected move first")
        relative = path.relative_to(self.root).as_posix()
        path = self._target(relative)
        move_id = uuid.uuid4().hex
        custody = self._custody(move_id)
        custody.parent.mkdir(parents=True, exist_ok=True)
        durable_json(self.pending, {"id": move_id, "path": relative, "before": before, "after": after})
        self.event("checked_move_intent", {"path": relative})
        if before is not None:
            move_verified(path, custody, before)
            self.event("checked_move_custody", {"path": relative})
        self.check()
        if after is not None:
            move_verified(stage, path, after)
            self.event("checked_move_published", {"path": relative})
        demand(file_hash(path) == after, "Protected move target changed; recovery is required")
        self._retire(custody, before)

    def recover(self, entries, *, allow_reverse=False):
        if not self.pending.exists():
            return
        self.check()
        entry = strict_json(bounded_file(self.pending, 4096))
        fields(entry, "id path before after")
        path = self._target(entry["path"])
        custody = self._custody(entry["id"])
        before, after = entry["before"], entry["after"]
        demand(before != after and all(h is None or is_digest(h) for h in (before, after)),
               "Invalid protected move hashes")
        demand(
            any(move["path"] == entry["path"] and (
                (move["before"], move["after"]) == (before, after) or (
                    allow_reverse and (move["after"], move["before"]) == (before, after)
                )
            ) for move in entries),
            "The protected move is not part of the recorded transaction",
        )
        current = file_hash(path)
        captured = file_hash(custody)
        demand(captured in (None, before), "Protected recovery original changed")
        if current is None and before is not None and after is not None:
            demand(captured == before, "Missing protected recovery original")
            move_verified(custody, path, before)
        else:
            demand(current in (before, after), "Another program changed " + entry["path"] + "; its file was retained")
            demand(current == before or before is None or captured == before,
                   "Missing protected recovery original")
        self._retire(custody, before)
