# KKSInstaller for Fallout 76

Install, update or remove Kit’s Killer System on Windows. KKSInstaller checks your Steam or Xbox PC installation, verifies the selected content package and keeps backups so you can undo your changes. Check the release notes for supported game builds.

**[Get KKSInstaller 1.11.0 and read the security notes](https://github.com/KitsKillerSystem/kks-installer/releases/tag/v1.11.0)** · [KKS 1.3.4 content on Nexus Mods](https://www.nexusmods.com/fallout76/mods/4301)

**Before you download** — The 1.11.0 Windows executable is unsigned. Two scanners flagged it in the original VirusTotal analysis. The release page includes the investigation, checksums and any updates. If your security software blocks the installer, leave it blocked and keep protection on. [Code signing policy](CODE_SIGNING.md)

## Getting started

1. Review the [Microsoft runtime terms](https://github.com/KitsKillerSystem/kks-installer/releases/download/v1.11.0/MICROSOFT-RUNTIME-TERMS.txt). Download and extract **KKS_Installer_1.11.0.zip** from the release page. Keep the notices and terms with the executable.
2. Choose the **Main** KKS package for your game language on Nexus. Leave the content ZIP unopened. The installer verifies its signature before installing.
3. Close the game and other mod managers. Run **KKSInstaller.exe**, check the selected game folder and drop the content ZIP onto the window.
4. Review any conflicts and the planned changes before choosing **Install**. Keep the backups and the game folder’s `.kks-manager` directory. To undo managed changes, choose **Restore Baseline** for the same installation.

Use Compatibility Mode only after reading the warning. It cannot cover every game update. If you encounter a path warning, preserve existing backups and seek help before moving anything.

## Offline agreement

You can read `MICROSOFT-RUNTIME-TERMS.txt` beside the executable before opening it. Inside the installer, choose **Full terms and conditions** to read the same clauses, then **Back to summary** to return. Neither choice accepts the agreement. **I agree** applies to the full terms. The installer remembers your choice locally and asks again when the terms change. Changing content or interface language alone does not require renewed agreement. Decline or close to cancel the action. Check, Restore Baseline and recovery remain available.

For command-line review run `KKSInstaller.exe --terms --report terms.json`. The report includes summaries in `terms` and the complete numbered clauses in `full_terms` for all five interface languages. To agree, add `--accept-terms SHA256` to an install or repair command using the exact sha256 value from the reviewed file. Agreement is recorded before the operation and persists even if installation fails. Use a separate report path for results. Package verification and detection are available without agreement.

## Source and verification

This repository contains the standalone installer. Players supply game content separately. The [1.11.0 source](https://github.com/KitsKillerSystem/kks-installer/tree/v1.11.0) and [earlier review records](https://github.com/KitsKillerSystem/kks-installer/tree/ee632049aa194c1bd2326fab3e41dabea14e552b/review) remain available. Use the versioned release downloads for installation.

See [privacy and recovery](PRIVACY.md), [code signing policy](CODE_SIGNING.md), [build and test instructions](BUILD.md), [license scope](LICENSE-SCOPE.md) and [dependency notices](THIRD-PARTY-NOTICES.md).
