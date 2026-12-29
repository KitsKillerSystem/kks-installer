# Run in a dedicated PowerShell 7 process. All generated files stay outside the checkout.
#Requires -Version 7.3
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$ExpectedCommit,
    [Parameter(Mandatory)][string]$WorkRoot,
    [Parameter(Mandatory, ParameterSetName='Catalog')][string]$RuntimeArchive,
    [Parameter(Mandatory, ParameterSetName='Installed')][string]$Crt,
    [string]$Wheelhouse
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-StrictMode -Version Latest

function Confirm-KksInput([string]$Path, [string]$Digest) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ine $Digest) {
        throw "Unexpected SHA-256 for $([IO.Path]::GetFileName($Path)). Review the toolchain."
    }
    if ((Get-AuthenticodeSignature -LiteralPath $Path).Status -ne 'Valid') {
        throw "Windows could not validate the signature on $([IO.Path]::GetFileName($Path))."
    }
}

function Expand-KksRuntime([string]$Archive, [string]$Destination) {
    # Visual Studio 18.13.2 catalog, Microsoft.VC.14.52.CRT.Redist.X64.base 14.52.37029.
    # Only read the two approved release entries. Never install the VSIX.
    if ((Get-FileHash -LiteralPath $Archive).Hash -ine '40d09d7e3ee369b84c7fb47cb76e773c54f2614e24d72fbcbf38a3821f67f86b') {
        throw 'Unexpected Visual Studio redistributable archive.'
    }
    $zip = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $Archive).Path)
    try {
        $prefix = 'Contents/VC/Redist/MSVC/14.52.37025/x64/Microsoft.VC145.CRT/'
        New-Item -ItemType Directory -Path $Destination | Out-Null
        foreach ($name in 'vcruntime140.dll', 'vcruntime140_1.dll') {
            $entry = $zip.GetEntry($prefix + $name)
            if ($null -eq $entry) { throw "Missing $name in the approved runtime archive." }
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, (Join-Path $Destination $name))
        }
    } finally { $zip.Dispose() }
}

function Show-KksFailure([string]$Directory) {
    # Raw logs can contain paths, registry details or test data. Report test IDs only.
    $log = Join-Path $Directory 'tests.log'
    if (Test-Path -LiteralPath $log) {
        $failures = Select-String -LiteralPath $log -Pattern '^(FAIL|ERROR): (test_[A-Za-z0-9_]{1,140})\b' |
            Select-Object -First 12
        foreach ($line in $failures) { Write-Warning "Failed test $($line.Matches[0].Groups[2].Value)" }
    }
    if (Test-Path -LiteralPath (Join-Path $Directory 'build.log')) {
        Write-Warning 'Tests finished. Check packaging, bundled runtime verification and the source receipt locally.'
    }
}

function Read-KksReport([string]$Action) {
    $report = Join-Path $WorkRoot "$Action.json"
    $process = Start-Process -FilePath $exe -WindowStyle Hidden -WorkingDirectory $WorkRoot -PassThru -ArgumentList "--$Action --report $Action.json"
    if (-not $process.WaitForExit(90000)) {
        $process.Kill($true)
        throw "Timed out reading the $Action report."
    }
    if ($process.ExitCode -ne 0) { throw "Could not read the $Action report." }
    return Get-Content -LiteralPath $report -Raw -Encoding utf8 | ConvertFrom-Json
}

if (-not $IsWindows) { throw 'Use Windows x64.' }
$repo = (Resolve-Path -LiteralPath "$PSScriptRoot/../..").Path
$Python = (Resolve-Path -LiteralPath $Python).Path
$WorkRoot = [IO.Path]::GetFullPath($WorkRoot)
if ($ExpectedCommit -cnotmatch '\A[0-9a-f]{40}\z' -or
    (git -C $repo rev-parse HEAD) -cne $ExpectedCommit -or
    (git -C $repo status --porcelain --untracked-files=all)) {
    throw 'Build only the reviewed commit in a clean working tree.'
}
if ((Test-Path -LiteralPath $WorkRoot) -or $WorkRoot.StartsWith("$repo\", [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Choose a fresh work directory outside the repository.'
}
if (Test-Path -LiteralPath "$repo/source/release/payload") { throw 'Unexpected game payload.' }
Confirm-KksInput $Python '7c2fc2b303a4ee3cc14cc17b47bc6e8bca98c78792edd123b846a560da44b203'
$base = Split-Path -Parent $Python
Confirm-KksInput "$base/python313.dll" '26026530507a7389e7892ce130e7c1753b32a2df03ec3721d45ad8c1705d40eb'
Confirm-KksInput "$base/DLLs/libcrypto-3.dll" '75495fe0e079ab00d49be740d3c710a0b94e3f74f9648cb7cc9f768fc7f52319'

$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONNOUSERSITE = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = $null
$env:PYTHONHOME = $null
$env:TEMP = $env:TMP = Join-Path $WorkRoot 'tmp'
$env:LOCALAPPDATA = Join-Path $WorkRoot 'local'
$env:APPDATA = Join-Path $WorkRoot 'roaming'
$env:PYINSTALLER_CONFIG_DIR = Join-Path $WorkRoot 'pyinstaller'
New-Item -ItemType Directory -Path $WorkRoot | Out-Null
New-Item -ItemType Directory -Path $env:TEMP,$env:LOCALAPPDATA,$env:APPDATA | Out-Null
if ($PSCmdlet.ParameterSetName -eq 'Catalog') {
    $Crt = Join-Path $WorkRoot 'crt'
    Expand-KksRuntime $RuntimeArchive $Crt
}
Confirm-KksInput (Join-Path $Crt 'vcruntime140.dll') 'eb1ee979bf02324712346e5bdbfc59c785388bc50d18cc2688aae4b0734915a0'
Confirm-KksInput (Join-Path $Crt 'vcruntime140_1.dll') 'a14b4a42a2c6df04d6d53a8340816023d953406f7f3d94996c7cab30c414ff63'
$out = Join-Path $WorkRoot 'output'
$exe = Join-Path $out 'KKSInstaller.exe'
$venv = Join-Path $WorkRoot 'env'
Write-Host 'Creating a clean Python environment with the locked wheels.'
& $Python -I -B -m venv $venv
$venvPython = Join-Path $venv 'Scripts/python.exe'
$pipSource = @('--index-url', 'https://pypi.org/simple')
if ($Wheelhouse) { $pipSource = @('--no-index', '--find-links', (Resolve-Path -LiteralPath $Wheelhouse).Path) }
& $venvPython -I -B -m pip --isolated --disable-pip-version-check install --quiet --no-cache-dir --only-binary=:all: --require-hashes @pipSource -r "$repo/source/requirements-build.txt"
& $venvPython -I -B -m pip --isolated --disable-pip-version-check check
try {
    & $venvPython -B "$repo/source/review_build.py" --crt $Crt --destination $out --build-directory "$WorkRoot/build"
} catch {
    Show-KksFailure $out
    throw
}

$receipt = Get-Content -LiteralPath "$out/build-receipt.json" -Raw -Encoding utf8 | ConvertFrom-Json
$digest = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant()
$info = (Get-Item -LiteralPath $exe).VersionInfo
$tests = Get-Content -LiteralPath "$out/tests.log" -Raw -Encoding utf8
if ($tests -notmatch '(?m)^Ran (\d+) tests in [^\r\n]+\r?\n\r?\nOK\s*\z' -or [int]$Matches[1] -lt 296) {
    throw 'Expected the full installer test suite without skips.'
}
$count = [int]$Matches[1]
if ($receipt.source_commit -cne $ExpectedCommit -or $receipt.source_tree -cne (git -C $repo rev-parse 'HEAD^{tree}') -or
    $receipt.exe_sha256 -cne $digest -or $receipt.layout -cne 'onefile' -or
    $receipt.tcl_patchlevel -cne '8.6.15' -or
    (Get-FileHash -LiteralPath "$out/MICROSOFT-RUNTIME-TERMS.txt").Hash -ine 'ef69d49499d5f31f00c4f55761b1cfce7b1c0c44aea27044121c0aaa48660af3' -or
    $info.ProductName -cne 'KKSInstaller' -or $info.OriginalFilename -cne 'KKSInstaller.exe' -or
    $info.ProductVersion -cne '1.11.0.0' -or $info.FileVersion -cne $info.ProductVersion -or
    (Get-AuthenticodeSignature -LiteralPath $exe).Status -ne 'NotSigned') {
    throw 'Unexpected executable identity, build inputs or release terms.'
}
$version = Read-KksReport 'version'
$terms = Read-KksReport 'terms'
# Match the full five-language report from the unsigned release in a fresh profile.
if ($version.application_version -cne '1.11.0' -or $version.embedded_payload -ne $false -or
    $terms.revision -cne 'MS-4' -or $terms.accepted -ne $false -or
    (Get-FileHash -LiteralPath "$WorkRoot/terms.json").Hash -ine '9d7bfd69ce12607740e3aba301f01f15c249937182af3d87cb4a0bebe29c8d36' -or
    (git -C $repo rev-parse HEAD) -cne $ExpectedCommit -or (git -C $repo status --porcelain --untracked-files=all)) {
    throw 'Unexpected compiled reports or working tree change.'
}
# Only these reviewed fields go to the Actions summary. Keep raw logs and binaries local.
@"
## Unsigned KKSInstaller $($version.application_version) for Windows x64

* Source commit $ExpectedCommit
* Git tree $($receipt.source_tree)
* $count tests passed. Both bundled Microsoft runtimes matched their approved hashes.
* Compiled version, file metadata and offline terms checked in a fresh profile.
* EXE SHA-256 $digest

Verification build only. No installer was released.
"@ | Set-Content -LiteralPath "$WorkRoot/summary.md" -Encoding utf8
