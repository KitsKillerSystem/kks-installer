# Code signing policy

Kit’s Killer System distributes KKSInstaller from [KitsKillerSystem/kks-installer](https://github.com/KitsKillerSystem/kks-installer/releases). The independent [KKS content packages](https://www.nexusmods.com/fallout76/mods/4301) use a separate signature scheme. Windows publisher verification applies to the installer executable only. Check the relevant release notes before relying on a publisher identity. Earlier unsigned releases remain unsigned.

## Release responsibility

[KitsKillerSystem](https://github.com/KitsKillerSystem) maintains the source, reviews changes from other contributors and is the project's designated human signing approver. The maintainer reviews automated contributions and build changes. Each production signing request requires a human decision on its exact revision, artifact, test results and destination. Publishing a release is a separate decision.

## Current status

KKSInstaller 1.11.0 is unsigned. The [verification workflow](.github/workflows/installer.yml) builds and checks an unsigned executable from a reviewed revision on a GitHub-hosted Windows runner. It reports the results without signing or distributing the build. Signing would be limited to KKSInstaller.exe. Content archives, user-supplied files and separately supplied upstream binaries are outside that scope.

We are preparing for possible participation in the [SignPath Foundation program](https://signpath.org/). The project has no Foundation certificate or sponsorship. Report unexpected behavior privately to KitsKillerSystem through the [project page](https://www.nexusmods.com/fallout76/mods/4301). Include the release version and file hash, and remove private paths or identifiers.

See the [privacy and recovery policy](PRIVACY.md).
