"""Offline Microsoft component agreement, shared by the GUI and CLI."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

from .i18n import preference_path
from .dialog_copy import AGREEMENT, LABELS
from .runtime_terms import FULL_TERMS, REVISION


def digest():
    document = json.dumps([REVISION, AGREEMENT, FULL_TERMS], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(document.encode("utf8")).hexdigest()


def receipt():
    return preference_path().with_name("runtime-terms.json")


def record():
    return json.dumps({"accepted": True, "revision": REVISION, "sha256": digest()}).encode("ascii")


def accepted():
    try:
        expected = record()
        with receipt().open("rb") as stream:
            return stream.read(len(expected) + 1) == expected
    except OSError:
        return False


def remember(token):
    if token != digest():
        raise ValueError("Review the current agreement with --terms before using --accept-terms.")
    path = receipt()
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(record())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def confirm(root, language):
    if accepted():
        return True
    from . import dialogs

    title, agree, decline, hint, error = LABELS[language]
    if not dialogs.show(root, language, "license", title, AGREEMENT[language],
                        accept=agree, cancel=decline, hint=hint, revision=REVISION,
                        full_terms=FULL_TERMS[language]):
        return False
    try:
        remember(digest())
    except OSError:
        dialogs.show(root, language, "error", title, error)
        return False
    return True
