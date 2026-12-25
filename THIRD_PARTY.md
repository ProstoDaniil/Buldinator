# Third-party notice

The author's Buldinator source is now licensed GPL-3.0-only. The v1.0.0 binary and other historical release assets were left intact. This documentation does not grant additional rights to third-party components or automatically license a third-party icon.

## Source and historical binary dependencies

Versions verified in the original v1.0.0 executable where possible:

| Component | Version | License / source |
|---|---|---|
| CPython | 3.11.9 | [PSF license and source](https://www.python.org/downloads/release/python-3119/); portable runtime source and release at [python-build-standalone 20240415](https://github.com/indygreg/python-build-standalone/releases/tag/20240415) |
| Tcl/Tk | Bundled with Python 3.11.9 | [Tcl/Tk source](https://www.tcl.tk/software/tcltk/); original Tk license included in [licenses/](licenses/) |
| CustomTkinter | 6.0.0 | [Source and original MIT license](https://pypi.org/project/customtkinter/6.0.0/#files); the wheel's metadata license classifier differs, the original license within the executable is MIT |
| Pillow | 13.0.0 | [Source](https://pypi.org/project/pillow/13.0.0/#files); MIT-CMU and bundled component terms, license copied from matching installed version |
| NumPy (bundled optional dependency) | 2.4.6 | [Source](https://pypi.org/project/numpy/2.4.6/#files); BSD-3-Clause and bundled component terms, all original archived license texts included |
| darkdetect | 0.8.0 | [Source and license](https://pypi.org/project/darkdetect/0.8.0/#files) |
| psutil (bundled optional dependency) | 7.2.2 | [Source and license](https://pypi.org/project/psutil/7.2.2/#files) |
| packaging | 26.4 | [Source and license](https://pypi.org/project/packaging/26.4/#files) (Apache-2.0 OR BSD-2-Clause) |
| PyInstaller | Historical build, exact version not recorded | [Source and GPL bootloader exception](https://github.com/pyinstaller/pyinstaller) |

The original binary also includes Windows runtime libraries and Tcl/Tk data supplied by its dependencies. Any optional dependencies included in the frozen EXE keep their respective upstream licenses. PyInstaller, Inno Setup and UPX are separate build tools; the target application may install other packages selected by its author. Review and comply with those packages' licenses when redistributing builds.

The archived original build has an externally sourced icon with unverified reuse terms. No separate icon file is republished in this update, and the historical binary is not repacked. The GPL license in this repository covers the author's source; unrelated third-party artwork is not licensed by it.

For the corresponding Buldinator source, use Buldinator.py in this repository or the matching source file at [v1.0.0](https://github.com/ProstoDaniil/Buldinator/releases/tag/v1.0.0). It is byte-identical to the original release source. The launch dependencies are pinned in requirements.txt. The archived executable's exact PyInstaller version was not recoverable, so a byte-for-byte identical rebuild is not claimed.
