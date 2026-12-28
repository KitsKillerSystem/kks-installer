# Python runtime notices

These notices accompany the Windows x64 runtime components selected from CPython 3.13.17. The installer packages a subset of the interpreter, standard library and related libraries with the application. The notices also cover optional components in that Python distribution. Inclusion here does not mean a particular DLL, module or tool is shipped. The software retains its respective terms and copyright notices.

## Python for Windows

- [Original Windows license](CPython-3.13.17-Windows.txt) includes the PSF and historical terms, **Additional Conditions for this Windows binary build**, and bundled notices. Copyright (c) 2001-2024 Python Software Foundation; All Rights Reserved.
- [Acknowledgements](CPython-3.13.17-acknowledgements.txt) preserves the incorporated-software section of [Python’s license documentation](https://docs.python.org/release/3.13.17/license.html#otherlicenses) in plain text, including the Unicode, mimalloc, hashing, decimal, networking, numeric conversion and other notices.
- Microsoft Distributable Code in the Windows build remains subject to the Microsoft conditions reproduced in the original Windows license. Microsoft Visual C++ runtime files are © Microsoft Corporation. All rights reserved. Preserve those notices and the applicable Microsoft terms on redistribution. No project software license extends to Microsoft code.

## Library notices

| Library covered by these notices | Terms and attribution |
| --- | --- |
| Tcl and Tk 8.6.15 | [Tcl](Tcl-8.6.15.txt) and [Tk](Tk-8.6.15.txt). Copyright © 1987-2022 Regents of the University of California and other parties. |
| libffi 3.4.4 | [libffi](libffi-3.4.4.txt) |
| bzip2 1.0.8 | [bzip2](bzip2-1.0.8.txt) |
| XZ Utils 5.2.5 | [XZ Utils](xz-5.2.5.txt). The LZMA component uses liblzma from [XZ Utils](https://tukaani.org/xz/). |
| zlib 1.3.1 | [zlib](zlib-1.3.1.txt) |
| mpdecimal | The Python [acknowledgements](CPython-3.13.17-acknowledgements.txt) cover the bundled libmpdec notice. The Windows inventory also identifies [mpdecimal 4.0.0](mpdecimal-4.0.0.txt). |
| HACL* | [Distribution license](HACL-star-distribution.txt) and [project license](HACL-star.txt) for revision bb3d0dc8d9d15a5cd51094d5b69e70aa09005ff0. |
| libb2 0.98.1 | [libb2](libb2-0.98.1.txt) |
| Expat 2.8.5 | [Expat](expat-2.8.5.txt) |
| OpenSSL in Python’s Windows distribution, version 3.5.9 | [OpenSSL](OpenSSL-3.5.9.txt). Copyright 1998-2026 The OpenSSL Authors. All rights reserved. |

The [Windows distribution inventory](https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.exe.spdx.json) describes the complete Python input. Other Python packages, separate OpenSSL builds and the application’s packaging tools carry their own notices.
