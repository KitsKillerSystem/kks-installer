# KKSInstaller dependency notices

Keep the Notices directory and this index together. The license for the original application is in [LICENSE](LICENSE). Component rights remain with their respective authors. The inventory includes notices for the wider Python distribution so that omitting optional modules from a build does not discard their notices.

| Component | Terms and attribution |
| --- | --- |
| Python 3.13.17 for Windows, Tcl and Tk 8.6.15, incorporated software and linked libraries | [Python distribution index](Notices/python-3.13.17/INDEX.md) and [original Windows license](Notices/python-3.13.17/CPython-3.13.17-Windows.txt), including the Microsoft conditions and OpenSSL 3.5.9 |
| cryptography 51.0.1, its Rust dependencies and separate static OpenSSL 4.1.1 | [Wheel and upstream notices](Notices/cryptography-51.0.1/INDEX.md). The Apache 2.0 option is used where available. The individual terms in the index apply to the other components. |
| CFFI 2.1.1 compiled backend | [License and exceptions](Notices/cffi-2.1.1-LICENSE.txt) |
| PyInstaller 6.22.3 bootloader and runtime hooks | [COPYING and bootloader exception](Notices/pyinstaller-6.22.3-COPYING.txt) and [Apache 2.0](Notices/Apache-2.0.txt) |
| pyinstaller-hooks-contrib 2026.8 | [License and exceptions](Notices/pyinstaller-hooks-contrib-2026.8-LICENSE.txt) and [Apache 2.0](Notices/Apache-2.0.txt) |

The standalone x64 vcruntime140.dll and vcruntime140_1.dll are version 14.52.37029.0 from Visual Studio Community 2026, Microsoft.VC145.CRT. Microsoft runtime components are copyright Microsoft Corporation. Their downstream distribution and use are subject to the [additional Windows conditions](Notices/python-3.13.17/CPython-3.13.17-Windows.txt) and applicable Microsoft terms. Preserve all rights notices, use Microsoft components only on permitted Microsoft platforms, avoid implied endorsement and never include them in malicious, deceptive or unlawful software. Redistributors must establish the required downstream agreements and rights before distributing these components.

The build uses upstream Python and package binaries without source modifications. Packaging selects runtime files and adds the application. No private signing material or game data is needed to build the executable.
