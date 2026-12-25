# Buldinator / BUILDINATOR

[Русский README](README.ru.md) · [Download v1.0.0](https://github.com/ProstoDaniil/Buldinator/releases/tag/v1.0.0) · [GPL-3.0](LICENSE)

A Windows GUI utility for packaging Python scripts into standalone executables and, optionally, Inno Setup installers. BUILDINATOR brings dependency scanning, PyInstaller configuration, versioned builds and source snapshots into a single interface.

![Actual Buldinator v1.0.0 window](docs/screenshot-ru.png)

> The current application interface is in Russian. English documentation is provided here.

## Download and run

- [Buldinator.exe](https://github.com/ProstoDaniil/Buldinator/releases/download/v1.0.0/Buldinator.exe) (28.2 MiB): standalone Windows x64 executable.
- [Buldinator.7z](https://github.com/ProstoDaniil/Buldinator/releases/download/v1.0.0/Buldinator.7z): the same executable in a 7-Zip archive.
- [Buldinator.py](https://github.com/ProstoDaniil/Buldinator/releases/download/v1.0.0/Buldinator.py): matching source.

Download either the EXE **or** the 7z archive (not both). Extract the archive into a writable folder, then start `Buldinator.exe`. No separate Python installation or administrator privileges are required to open the builder. It is **unsigned**; verify the SHA-256 below and only run software you trust. SmartScreen may warn about an unfamiliar unsigned binary.

The first actual build (or the **Обновить Py** action) downloads the pinned portable CPython 3.11.9 runtime into a local `.py_portable` directory. It installs PyInstaller and needed packages using pip. Internet access, disk space, and a writable folder are required for first-time setup and uncached dependencies. There is no need to modify your system Python.

## Features

| Feature | What it does |
|---|---|
| Dependency scanner | Examines Python imports with AST, follows local sibling .py modules, and maps several import names to pip package names. Filters stdlib, local packages, and known native/.NET modules. |
| Build targets | Single-file EXE or folder-based build, console/windowed output, optional debug mode and custom PyInstaller flags. |
| Resources | Detects local DLLs; embeds selected files, directories, native libraries, and optional copies beside the EXE. |
| Metadata and icon | Version resource, author and description, plus original ICO or PNG/JPG/WEBP conversion. |
| Versioned outputs | Organizes builds as `Builds/<project>/<project>_vX.Y.Z/`; optional source snapshots and automatic patch bump. |
| Installer | Generates an Inno Setup .iss script and compiles it if Inno Setup 6's ISCC.exe is installed in a standard location. |
| Project workflow | Save/load local profiles, live logs, cancel build, test the result, open output folder, copy PyInstaller command, and select four visual themes. |

## How to make a build

1. On **Основное** (Main), select the Python entry script, output folder, optional icon, project name and version.
2. On **Файлы, DLL, Пакеты и Флаги** (Files, DLL, Packages and Flags), click **Сканировать** to inspect imports. Review the resulting package list; add required resources and hidden imports manually.
3. Choose one-file or folder-based mode, console/window, and other options. Leave **Права админа (--uac-admin)** unchecked unless your **generated application** actually needs elevation.
4. Click **Запустить сборщиконатор**. Follow the log and open the result folder. Use **Тест-запуск** only for code you trust.

If source snapshots are enabled, it saves the entry script, detected sibling Python modules, adjacent requirements.txt, the selected icon, and attached files in `Исходники/` inside the version folder. It is not a substitute for a version-control repository: nested packages and dynamically loaded modules may need manual inclusion.

### Practical notes

- AST scanning cannot reliably detect dynamic import paths, package-specific PyInstaller hooks, or every third-party dependency. Review package names and requirements before building; pip installs can execute code. Build only trusted projects, and avoid unreviewed custom flags.
- An adjacent `requirements.txt` is installed during a build if present. Check it even when automatic package downloading is turned off.
- Never attach credentials, .env files, private keys, or personal configuration to distributable apps. Local JSON profiles can contain full file paths.
- Non-standard .NET/DLL loading may require explicit PyInstaller resource paths; in one-file mode bundled data is unpacked into `sys._MEIPASS`.
- UPX and Inno Setup are optional external tools. If Inno Setup is unavailable, the .iss file is created but the installer is not compiled.
- For a clean build environment, use a new writable folder instead of mixing with existing local profiles or runtime folders. Version output paths should be unique to avoid replacing builds accidentally.

## Run from source

The source is identical to the v1.0.0 release. Python 3.11+ with Tkinter is required. Install the UI libraries separately:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Buldinator.py
```

The application uses its own portable Python for building target apps, independently of the environment used to launch the GUI.

## Verification and release integrity

The unchanged historical v1.0.0 EXE was launched from an isolated folder on Windows 11 x64, opened its GUI normally, and exited cleanly. Source-level tests covered sibling-module import scanning, DLL exclusion, package mappings, PyInstaller flags, version resource generation, icon conversion, and source snapshots. A first build downloading packages and Inno Setup compilation were **not** performed during this documentation refresh.

The original 7z archive was downloaded, integrity tested and extracted; its executable exactly matched both the direct published asset and the author's original local build. SHA-256 for current release assets:

| File | SHA-256 |
|---|---|
| Buldinator.exe | `bf389940287ad872bfce34509a53cf5eb07f2323c7881f0a7bb65abf4a6144d5` |
| Buldinator.7z | `fbd8db05dd0069160cf095c6f8a8b884c8857b7421b932fe8586bc3734b165b9` |
| Buldinator.py | `a31d18617637e5194cfa34905b3b0d63e063157302136875c07ceee488579459` |

## License

Buldinator source is licensed [GNU GPL version 3 only](LICENSE) with the author's approval. Independent third-party components keep their own licenses; see [Third-party notices](THIRD_PARTY.md). The original historical release files have not been modified or rebuilt.
