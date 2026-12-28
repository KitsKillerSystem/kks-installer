# Installer privacy and recovery

KKSInstaller checks local installation paths, Windows application registration, running processes, package signatures and file hashes. The Windows version can query Xbox registration with a local PowerShell command. It can look for installations at startup. Use a local game and download folder. Accessing a mapped drive or synced location can involve that provider.

The installer does not send analytics, upload game files or automatically contact a KKS update server. When you choose Play, it asks Steam or Windows to start the selected game. [Steam](https://store.steampowered.com/privacy_agreement/), [Microsoft](https://privacy.microsoft.com/privacystatement) and the [game provider](https://www.zenimax.com/en/legal/privacy-policy) operate their own services. Normal Windows security checks may connect to Microsoft.

## Data on your PC

An explicit agreement saves the terms revision, SHA-256 and acceptance flag offline in KKS/runtime-terms.json beside the language setting. Removing this file prompts again on the next protected action. The installer stores its language setting under LocalAppData in KKS, with a home-directory fallback. Selecting or dropping a package can cache verified payloads and manifests before you install. The seasonal plate in the ZIP is excluded from that cache. The game directory’s .kks-manager folder holds package data, installation history, backups and recovery information. The Activity panel displays messages during the session. Command-line output and reports you choose to save may include paths, package identifiers, settings, error details and confirmation values. Review and redact these before sharing.

## Installing or removing KKS

Close the game and other managers, check the selected installation and review the planned changes. The installer can update the managed interface archive, localized strings and related resources. Confirm any detected overlap only if you recognize it. In Compatibility Mode, new items may lack KKS sorting or glyphs.

To remove managed changes, close the game, select the same installation and choose Restore Baseline. That restores the recorded earlier state of managed files, which can include another mod or an absent file. Restore retains backups and history. Some recovery operations can stop at the verified baseline and require you to reinstall the content. If recovery stops, keep the backups and manager records, leave the game closed and seek help. Removing the standalone installer alone leaves installed changes in place.
