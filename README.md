# KKSInstaller

KKSInstaller manages signed Kit’s Killer System content packages for Fallout 76 on Windows. It supports Steam and Xbox PC installations. Download the installer and the [content ZIP for your game language](https://www.nexusmods.com/fallout76/mods/4301) separately.

## Offline agreement

Before running KKSInstaller, open [MICROSOFT-RUNTIME-TERMS.txt](MICROSOFT-RUNTIME-TERMS.txt) beside the executable. Inside the installer, choose **Full terms and conditions** to read the same clauses, then **Back to summary** to return. Neither choice accepts the agreement. **I agree** applies to the full terms. Revision MS-4 replaces MS-3, MS-2 and MS-1. The installer asks again when the agreement changes. Decline or close to cancel the action. Check, Restore Baseline and recovery remain available. Changing content or interface language alone does not require renewed agreement.

For command-line review run `KKSInstaller.exe --terms --report terms.json`. The report includes summaries in `terms` and the complete numbered clauses in `full_terms` for all five interface languages. To agree, add `--accept-terms SHA256` to an install or repair command using the exact sha256 value from the reviewed file. Agreement is recorded before the operation and persists even if installation fails. Use a separate report path for results. Package verification and detection are available without agreement.

## Installation

1. Close the game and any other installation managers. Keep the game client from updating during installation.
2. Select the correct game directory and check it. Drop the complete signed ZIP on the window or use Choose package.
3. Review the detected build and any changes to existing files. Use Compatibility Mode only after reading the warning. It cannot cover every game update.
4. Install and keep the recovery folder with that game. To undo changes, select the same installation and use Restore Baseline. If you encounter a path warning, preserve existing backups and seek help before moving anything.

See [privacy and recovery](PRIVACY.md), [code signing policy](CODE_SIGNING.md), [build and test instructions](BUILD.md), [license scope](LICENSE-SCOPE.md) and [dependency notices](THIRD-PARTY-NOTICES.md).
