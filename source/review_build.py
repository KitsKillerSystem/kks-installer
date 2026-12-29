"""Developer-only clean-source build and provenance receipt; never bundled."""

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tkinter


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", required=True, type=Path)
    parser.add_argument("--build-directory", required=True, type=Path)
    parser.add_argument(
        "--layout", choices=("onefile", "onedir"), default="onefile",
        help="Keep runtime beside the EXE with onedir; default preserves released onefile packaging.",
    )
    parser.add_argument("--crt", type=Path, required=True, help="Licensed Microsoft x64 release CRT directory")
    args = parser.parse_args()
    pins = {
        "vcruntime140.dll": "eb1ee979bf02324712346e5bdbfc59c785388bc50d18cc2688aae4b0734915a0",
        "vcruntime140_1.dll": "a14b4a42a2c6df04d6d53a8340816023d953406f7f3d94996c7cab30c414ff63",
    }
    runtime_options = []
    for name, expected in pins.items():
        library = args.crt.resolve() / name
        if sha256(library) != expected:
            raise SystemExit("Incorrect Microsoft runtime: " + name)
        runtime_options.extend(["--add-binary", str(library) + ";."])
    source = Path(__file__).resolve().parent
    repository = source.parent

    def git(*arguments):
        return subprocess.check_output(["git", "-C", str(repository), *arguments]).decode().strip()

    if os.name != "nt" or platform.machine().lower() not in ("amd64", "x86_64"):
        raise SystemExit("Build on Windows x64 with Python 3.13.17 and Tk/Tcl.")
    if platform.python_version() != "3.13.17":
        raise SystemExit("This release toolchain requires Python 3.13.17.")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise SystemExit("Commit source changes and use a clean checkout before building.")
    commit = git("rev-parse", "HEAD")
    epoch = git("show", "-s", "--format=%ct", "HEAD")
    for line in (source / "requirements-build.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            name, expected = line.split()[0].split("==")
            if importlib.metadata.version(name) != expected:
                raise SystemExit("Install the locked build requirements first: " + name)

    destination = args.destination.resolve()
    build = args.build_directory.resolve()
    # A fresh directory prevents a failed build from looking like an earlier success.
    if destination.exists() or build.exists():
        raise SystemExit("Choose new destination and build directories; neither may exist.")
    destination.mkdir(parents=True)
    build.mkdir(parents=True)
    environment = os.environ.copy()
    environment.update(PYTHONHASHSEED="1", SOURCE_DATE_EPOCH=epoch, PYTHONUTF8="1")
    environment.pop("PYTHONPATH", None)
    environment.pop("PYTHONHOME", None)
    # Keep unrelated applications' private DLLs out of dependency discovery.
    windows = Path(os.environ["SystemRoot"])
    environment["PATH"] = os.pathsep.join(map(str, (
        Path(sys.executable).parent, Path(sys.base_prefix), windows / "System32", windows,
    )))
    source_files = {name: sha256(repository / name) for name in git("ls-files").splitlines()}
    build_command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--noupx",
        "--" + args.layout,
        "--windowed",
        "--name",
        "KKSInstaller",
        "--version-file",
        str(source / "windows-version.txt"),
        "--distpath",
        str(destination),
        "--workpath",
        str(build / "pyinstaller"),
        "--specpath",
        str(build),
        "--add-data",
        str(source / "kks_installer/assets/new-year-plate.png") + ";kks_installer/assets",
        *runtime_options,
        "launcher.py",
    ]
    for name, command in (
        ("tests.log", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
        ("build.log", build_command),
    ):
        print("Running " + name, flush=True)
        with (destination / name).open("wb") as log:
            subprocess.run(
                command,
                cwd=source,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
    if git("rev-parse", "HEAD") != commit or git("status", "--porcelain", "--untracked-files=all"):
        raise SystemExit("Source changed during build; output is not accepted.")
    if any(sha256(repository / name) != digest for name, digest in source_files.items()):
        raise SystemExit("Source bytes changed during build; output is not accepted.")
    bundle = destination / "KKSInstaller" if args.layout == "onedir" else destination
    executable = bundle / "KKSInstaller.exe"
    # Write the exact embedded, localized document for pre-launch reading.
    from kks_installer.runtime_terms import FILENAME, sidecar_bytes

    sidecar = bundle / FILENAME
    with sidecar.open("xb") as stream:
        stream.write(sidecar_bytes())
    if sidecar.read_bytes() != sidecar_bytes():
        raise SystemExit("Could not reproduce the embedded runtime terms")
    bundle_files = (
        sorted(p for p in bundle.rglob("*") if p.is_file())
        if args.layout == "onedir" else [executable, sidecar]
    )
    if args.layout == "onefile":
        from PyInstaller.archive.readers import CArchiveReader
        archive = CArchiveReader(str(executable))
        members = list(archive.toc)
        found = {name: hashlib.sha256(archive.extract(entry)).hexdigest()
                 for entry in archive.toc if (name := entry.lower()) in pins}
    else:
        members = [p.relative_to(bundle / "_internal").as_posix()
                   for p in (bundle / "_internal").rglob("*.dll")]
        found = {name: sha256(bundle / "_internal" / name) for name in pins}
    names = [Path(entry).name.lower() for entry in members]
    runtimes = sorted(name for name in names if name.startswith("vcruntime"))
    if any(name == "ucrtbase.dll" or name.startswith("api-ms-win-") for name in names):
        raise SystemExit("Unexpected Universal CRT files in the bundle")
    if found != pins or runtimes != sorted(pins):
        raise SystemExit("Bundled runtime does not match the pinned Microsoft files")
    receipt = {
        "microsoft_x64": found,
        "layout": args.layout,
        "bundle_files_sha256": {p.relative_to(bundle).as_posix(): sha256(p) for p in bundle_files},
        "source_commit": commit,
        "source_tree": git("rev-parse", "HEAD^{tree}"),
        "source_files_sha256": source_files,
        "python": sys.version,
        "python_executable": sys.executable,
        "python_base": sys.base_prefix,
        "windows": platform.platform(),
        "tcl_patchlevel": tkinter.Tcl().eval("info patchlevel"),
        "installed_distributions": {
            dist.metadata["Name"]: dist.version for dist in importlib.metadata.distributions()
        },
        "environment": {
            name: environment[name]
            for name in ("PYTHONHASHSEED", "SOURCE_DATE_EPOCH", "PYTHONUTF8", "PATH")
        },
        "build_command": build_command,
        "terms_file_sha256": sha256(sidecar),
        "exe_sha256": sha256(executable),
        "exe_size": executable.stat().st_size,
        "tests_sha256": sha256(destination / "tests.log"),
        "build_log_sha256": sha256(destination / "build.log"),
    }
    (destination / "build-receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    print("Built " + commit + ": " + receipt["exe_sha256"], flush=True)


if __name__ == "__main__":
    main()
