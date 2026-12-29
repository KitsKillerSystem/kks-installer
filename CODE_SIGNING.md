# Code signing policy

Kit’s Killer System distributes KKSInstaller from [KitsKillerSystem/kks-installer](https://github.com/KitsKillerSystem/kks-installer/releases). The independent [KKS content packages](https://www.nexusmods.com/fallout76/mods/4301) use a separate signature scheme. Windows publisher verification applies to the installer executable only. Check the relevant release notes before relying on a publisher identity. Earlier unsigned releases remain unsigned.

## Release responsibility

[KitsKillerSystem](https://github.com/KitsKillerSystem) maintains the source, reviews changes from other contributors and is the project's designated human signing approver. The maintainer reviews automated contributions and build changes. Each production signing request requires a human decision on its exact revision, artifact, test results and destination. Publishing a release is a separate decision.

The intended build uses a reviewed revision, locked dependencies and a GitHub-hosted Windows runner. Signing is limited to KKSInstaller.exe from the approved workflow. A content archive, user-supplied file, or separately supplied upstream binary is outside that scope. No Foundation certificate has been granted to this project. Report unexpected behavior privately to KitsKillerSystem through the [project page](https://www.nexusmods.com/fallout76/mods/4301). Include the release version and file hash, and remove private paths or identifiers.

See the [privacy and recovery policy](PRIVACY.md).
