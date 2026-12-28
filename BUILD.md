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
