# Build and test on Windows x64

Use the standard 64-bit CPython 3.13.17 distribution with Tcl/Tk, Git and a clean checkout. Keep the environment, temporary workspace, build directory and output outside the checkout. In PowerShell from the repository root, choose new directories.

```powershell
python -m venv ..\installer-env
$python = (Resolve-Path ..\installer-env\Scripts\python.exe).Path
& $python -m pip install --only-binary=:all: --require-hashes -r source\requirements-build.txt
& $python -m pip check
$crt = 'C:\Program Files\Microsoft Visual Studio\18\Community\VC\Redist\MSVC\14.52.37025\x64\Microsoft.VC145.CRT'
& $python -B source\review_build.py --crt $crt --destination ..\installer-output --build-directory ..\installer-build
```

The build writes MICROSOFT-RUNTIME-TERMS.txt next to KKSInstaller.exe from the same embedded document. Include both files in the review package. The build checks package versions and the clean tree, runs test discovery, builds a Windows executable with the version resource and New Year plate, then checks the source again. It records the commit, inputs and artifact hashes. The build receipt may contain local paths. Keep it private or redact it before sharing. A success on one machine does not guarantee byte-identical output elsewhere.

The JSON restore descriptor stays in source for legacy recovery checks. Do not populate the historical release payload folder. Signed game content is supplied separately by the user. Distribute the applicable notices with any authorized binary. Code signing and publication require separate human approval.

## Automated verification

The maintainer can start [Verify the unsigned Windows installer](.github/workflows/installer.yml) from GitHub Actions on protected `main`. Review the workflow, build inputs and full source revision first. Enter that exact 40-character lowercase commit ID when starting the run. A different revision, repository, account or unprotected branch stops the job before checkout. Review the actual protection rules separately. The presence of a rule alone does not establish its strength.

The job uses read-only repository access, a fresh environment and the [Windows build script](.github/scripts/build-windows.ps1). It verifies the pinned Python runtime files and both Visual C++ redistributables against their expected hashes and signatures. It runs the installer tests and checks the compiled program’s identity, bundled runtimes, version report and offline terms. The run summary records the source, test count and EXE hash. There is no signing request, binary upload or release step.

The workflow downloads the exact x64 release package listed in Microsoft’s Visual Studio 18.13.2 catalog. It checks the package hash, extracts only the two required DLLs and verifies them again inside the executable. The package is never installed. Use these components only under the applicable [Visual Studio license and redistribution terms](https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution).

To exercise the same script locally, start a fresh PowerShell 7.3 or later from the clean repository root. Pass the base Python executable from the standard Windows distribution. Choose an unused short directory outside the checkout for all outputs. An optional `-Wheelhouse` directory allows offline use of the same hash-locked wheels.

```powershell
$revision = git rev-parse HEAD
$python = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
$crt = 'C:\Program Files\Microsoft Visual Studio\18\Community\VC\Redist\MSVC\14.52.37025\x64\Microsoft.VC145.CRT'
pwsh -NoProfile -File .github/scripts/build-windows.ps1 -Python $python -Crt $crt -ExpectedCommit $revision -WorkRoot C:\kks-check
```

Use `-Crt` for your licensed Visual Studio release directory or `-RuntimeArchive` for the matching catalog package. If a runner image changes and a check fails, review the new inputs and applicable licenses before updating the pinned versions. For a new release, review the version resource, application version, agreement, checksums, metadata assertions, notices and test expectations together.
