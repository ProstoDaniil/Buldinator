import ast
import json
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.request
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

try:
    import winsound
except ImportError:
    winsound = None

ctk.set_appearance_mode("dark")

# --- ТЕМЫ ОФОРМЛЕНИЯ ---
THEMES = {
    "Монохром": {
        "bg_main": "#111113",
        "bg_card": "#18181B",
        "bg_input": "#222226",
        "bg_sub": "#141417",
        "bg_log": "#0D0D0F",
        "border": "#2E2E34",
        "accent": "#D4D4D8",
        "accent_hover": "#A1A1AA",
        "accent_text": "#111113",
        "secondary": "#3F3F46",
        "secondary_hover": "#52525B",
        "build_btn": "#E4E4E7",
        "build_hover": "#C4C4CC",
        "build_text": "#09090B",
        "danger": "#991B1B",
        "danger_hover": "#B91C1C",
        "text_main": "#ECECEF",
        "text_dim": "#8E8E98",
        "log_text": "#D4D4D8",
    },
    "Неон": {
        "bg_main": "#090B10",
        "bg_card": "#111622",
        "bg_input": "#181F30",
        "bg_sub": "#0D111A",
        "bg_log": "#07090D",
        "border": "#1F2B42",
        "accent": "#00F0FF",
        "accent_hover": "#00B8CC",
        "accent_text": "#051014",
        "secondary": "#B026FF",
        "secondary_hover": "#8A1ACC",
        "build_btn": "#00FF9D",
        "build_hover": "#00CC7D",
        "build_text": "#05140C",
        "danger": "#FF2A6D",
        "danger_hover": "#CC2257",
        "text_main": "#E6F1FF",
        "text_dim": "#7A8CA8",
        "log_text": "#A8F9FF",
    },
    "Янтарь": {
        "bg_main": "#12100E",
        "bg_card": "#1A1714",
        "bg_input": "#24201B",
        "bg_sub": "#151210",
        "bg_log": "#0E0C0A",
        "border": "#332B22",
        "accent": "#F59E0B",
        "accent_hover": "#D97706",
        "accent_text": "#140E05",
        "secondary": "#78350F",
        "secondary_hover": "#92400E",
        "build_btn": "#FBBF24",
        "build_hover": "#F59E0B",
        "build_text": "#140E05",
        "danger": "#991B1B",
        "danger_hover": "#B91C1C",
        "text_main": "#F3ECE1",
        "text_dim": "#9C8F7E",
        "log_text": "#FDE68A",
    },
    "Изумруд": {
        "bg_main": "#0C110F",
        "bg_card": "#121A17",
        "bg_input": "#1A2621",
        "bg_sub": "#0F1613",
        "bg_log": "#080C0A",
        "border": "#22332C",
        "accent": "#10B981",
        "accent_hover": "#059669",
        "accent_text": "#05140E",
        "secondary": "#1F4B3C",
        "secondary_hover": "#28614E",
        "build_btn": "#34D399",
        "build_hover": "#10B981",
        "build_text": "#05140E",
        "danger": "#991B1B",
        "danger_hover": "#B91C1C",
        "text_main": "#E4F2EC",
        "text_dim": "#7C998D",
        "log_text": "#A7F3D0",
    },
}

IMPORT_TO_PIP = {
    "PIL": "pillow",
    "cv2": "opencv-python",
    "serial": "pyserial",
    "yaml": "pyyaml",
    "bs4": "beautifulsoup4",
    "sklearn": "scikit-learn",
    "dotenv": "python-dotenv",
    "Crypto": "pycryptodome",
    "clr": "pythonnet",
    "win32api": "pywin32",
    "win32con": "pywin32",
    "win32gui": "pywin32",
    "win32com": "pywin32",
    "pythoncom": "pywin32",
    "pywintypes": "pywin32",
    "pystray": "pystray",
    "customtkinter": "customtkinter",
    "soundcard": "soundcard",
    "psutil": "psutil",
    "requests": "requests",
    "numpy": "numpy",
    "PyQt5": "PyQt5",
    "PyQt6": "PyQt6",
    "PySide6": "PySide6",
    "ttkbootstrap": "ttkbootstrap",
    "keyboard": "keyboard",
    "mouse": "mouse",
    "pyautogui": "pyautogui",
    "pynput": "pynput",
    "telegram": "python-telegram-bot",
    "aiogram": "aiogram",
    "discord": "discord.py",
}

IGNORED_IMPORTS = {
    "System",
    "Microsoft",
    "Windows",
    "LibreHardwareMonitor",
    "OpenHardwareMonitor",
}

COLLECT_ALL_LIBS = {"customtkinter", "soundcard", "ttkbootstrap", "tkinterdnd2"}

AUTO_HIDDEN_IMPORTS = {
    "clr": ["clr", "pythonnet"],
    "pystray": ["pystray._win32"],
    "PIL": ["PIL._tkinter_finder"],
    "serial": ["serial.tools.list_ports"],
    "tkinter": ["tkinter", "tkinter.ttk", "tkinter.colorchooser"],
}

PORTABLE_PY_URL = (
    "https://github.com/indygreg/python-build-standalone/releases/download/"
    "20240415/cpython-3.11.9+20240415-x86_64-pc-windows-msvc-shared-install_only.tar.gz"
)


class BuildinatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("BUILDINATOR // Сборщиконатор")
        self.geometry("1000x890")
        self.minsize(900, 770)

        self.base_dir = Path(os.path.dirname(os.path.abspath(sys.argv[0])))
        self.portable_dir = self.base_dir / ".py_portable"
        self.config_file = self.base_dir / "buildinator_profiles.json"
        self.settings_file = self.base_dir / "buildinator_settings.json"

        self.profiles = self._load_json(self.config_file, {})
        self.settings = self._load_json(self.settings_file, {"theme": "Монохром"})
        self.current_theme_name = self.settings.get("theme", "Монохром")
        if self.current_theme_name not in THEMES:
            self.current_theme_name = "Монохром"

        self.is_building = False
        self.cancel_requested = False
        self.current_process: subprocess.Popen | None = None
        self.last_output_dir: Path | None = None
        self.last_exe_path: Path | None = None
        self.extra_data_items: list[str] = []

        self._cards = []
        self._subframes = []
        self._entries = []
        self._dim_labels = []
        self._sec_buttons = []
        self._checkboxes = []

        self._build_ui()
        self.apply_theme(self.current_theme_name, save=False)
        self._refresh_profile_menu()

    # --- JSON ---
    def _load_json(self, path: Path, default):
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return default
        return default

    def _save_json(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            self.log(f"[WARN] Ошибка сохранения {path.name}: {e}")

    def _refresh_profile_menu(self):
        names = ["— Новый проект —"] + sorted(self.profiles.keys())
        self.profile_menu.configure(values=names)

    # --- ПОСТРОЕНИЕ UI ---
    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # === ШАПКА ===
        self.header = ctk.CTkFrame(self, border_width=1, corner_radius=12)
        self.header.grid(row=0, column=0, padx=14, pady=(14, 6), sticky="ew")
        self.header.grid_columnconfigure(1, weight=1)
        self._cards.append(self.header)

        self.title_lbl = ctk.CTkLabel(
            self.header, text="BUILDINATOR", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold")
        )
        self.title_lbl.grid(row=0, column=0, padx=(16, 6), pady=12, sticky="w")

        self.sub_lbl = ctk.CTkLabel(
            self.header, text="// СБОРЩИКОНАТОР", font=ctk.CTkFont(size=11, weight="bold")
        )
        self.sub_lbl.grid(row=0, column=1, padx=4, pady=12, sticky="w")

        self.theme_var = ctk.StringVar(value=self.current_theme_name)
        self.theme_menu = ctk.CTkOptionMenu(
            self.header,
            variable=self.theme_var,
            values=list(THEMES.keys()),
            width=125,
            command=lambda t: self.apply_theme(t, save=True),
        )
        self.theme_menu.grid(row=0, column=2, padx=6, pady=12)

        self.profile_var = ctk.StringVar(value="— Новый проект —")
        self.profile_menu = ctk.CTkOptionMenu(
            self.header,
            variable=self.profile_var,
            values=["— Новый проект —"],
            width=195,
            command=self.load_selected_profile,
        )
        self.profile_menu.grid(row=0, column=3, padx=6, pady=12)

        self.btn_save_prof = ctk.CTkButton(self.header, text="💾", width=34, command=self.save_current_profile)
        self.btn_save_prof.grid(row=0, column=4, padx=2, pady=12)
        self._sec_buttons.append(self.btn_save_prof)

        self.btn_del_prof = ctk.CTkButton(self.header, text="🗑", width=34, command=self.delete_current_profile)
        self.btn_del_prof.grid(row=0, column=5, padx=2, pady=12)

        self.btn_upd_py = ctk.CTkButton(self.header, text="🛠 Обновить Py", width=110, command=self.update_portable_env)
        self.btn_upd_py.grid(row=0, column=6, padx=(8, 14), pady=12)
        self._sec_buttons.append(self.btn_upd_py)

        # === ВКЛАДКИ ===
        self.tabs = ctk.CTkTabview(self, border_width=1, corner_radius=12)
        self.tabs.grid(row=1, column=0, padx=14, pady=6, sticky="ew")

        tab_main = self.tabs.add("⚙ Основное")
        tab_extra = self.tabs.add("📦 Файлы, DLL, Пакеты и Флаги")

        self._build_tab_main(tab_main)
        self._build_tab_extra(tab_extra)

        # === ТЕРМИНАЛ ЛОГОВ ===
        self.log_frame = ctk.CTkFrame(self, border_width=1, corner_radius=12)
        self.log_frame.grid(row=2, column=0, padx=14, pady=6, sticky="nsew")
        self.log_frame.grid_columnconfigure(0, weight=1)
        self.log_frame.grid_rowconfigure(1, weight=1)
        self._cards.append(self.log_frame)

        log_top = ctk.CTkFrame(self.log_frame, fg_color="transparent")
        log_top.grid(row=0, column=0, padx=10, pady=(8, 2), sticky="ew")
        log_top.grid_columnconfigure(0, weight=1)

        self.lbl_status = ctk.CTkLabel(log_top, text="Готов к сборке", font=ctk.CTkFont(size=12))
        self.lbl_status.grid(row=0, column=0, sticky="w")
        self._dim_labels.append(self.lbl_status)

        self.btn_copy_cmd = ctk.CTkButton(log_top, text="📋 Команда", width=95, height=24, command=self.copy_pyinstaller_cmd)
        self.btn_copy_cmd.grid(row=0, column=1, padx=4)
        self._sec_buttons.append(self.btn_copy_cmd)

        self.btn_clear_log = ctk.CTkButton(log_top, text="Очистить", width=80, height=24, command=lambda: self.textbox_log.delete("1.0", "end"))
        self.btn_clear_log.grid(row=0, column=2, padx=(4, 0))
        self._sec_buttons.append(self.btn_clear_log)

        self.textbox_log = ctk.CTkTextbox(self.log_frame, font=("Consolas", 12), corner_radius=8)
        self.textbox_log.grid(row=1, column=0, padx=10, pady=(4, 8), sticky="nsew")

        self.progressbar = ctk.CTkProgressBar(self.log_frame, height=6, mode="indeterminate")
        self.progressbar.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.progressbar.set(0)

        self.log("BUILDINATOR готов. Выбери .py файл или профиль сверху.")

        # === ПАНЕЛЬ ДЕЙСТВИЙ ===
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=3, column=0, padx=14, pady=(6, 14), sticky="ew")
        actions.grid_columnconfigure(0, weight=1)

        self.btn_build = ctk.CTkButton(
            actions,
            text="🚀 ЗАПУСТИТЬ СБОРЩИКОНАТОР",
            height=44,
            font=ctk.CTkFont(size=14, weight="bold"),
            corner_radius=10,
            command=self.start_build,
        )
        self.btn_build.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.btn_stop = ctk.CTkButton(
            actions,
            text="⏹ Стоп",
            height=44,
            width=95,
            font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled",
            corner_radius=10,
            command=self.cancel_build,
        )
        self.btn_stop.grid(row=0, column=1, padx=(0, 8))

        self.btn_test = ctk.CTkButton(
            actions,
            text="▶ Тест-запуск",
            height=44,
            width=140,
            font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled",
            corner_radius=10,
            command=self.test_run_exe,
        )
        self.btn_test.grid(row=0, column=2, padx=(0, 8))
        self._sec_buttons.append(self.btn_test)

        self.btn_open = ctk.CTkButton(
            actions,
            text="📂 Папка сборки",
            height=44,
            width=145,
            font=ctk.CTkFont(size=13, weight="bold"),
            state="disabled",
            corner_radius=10,
            command=self.open_last_output,
        )
        self.btn_open.grid(row=0, column=3)
        self._sec_buttons.append(self.btn_open)

    def _build_tab_main(self, parent):
        parent.grid_columnconfigure(1, weight=1)

        def _lbl(text, r, c, **kw):
            l = ctk.CTkLabel(parent, text=text)
            l.grid(row=r, column=c, **kw)
            self._dim_labels.append(l)
            return l

        _lbl("Скрипт (.py):", 0, 0, padx=10, pady=6, sticky="w")
        self.entry_script = ctk.CTkEntry(parent, placeholder_text="Главный .py файл...")
        self.entry_script.grid(row=0, column=1, columnspan=4, padx=6, pady=6, sticky="ew")
        self._entries.append(self.entry_script)
        self.btn_pick_script = ctk.CTkButton(parent, text="Обзор", width=85, command=self.pick_script)
        self.btn_pick_script.grid(row=0, column=5, padx=10, pady=6)

        _lbl("Папка сборок:", 1, 0, padx=10, pady=6, sticky="w")
        self.entry_outdir = ctk.CTkEntry(parent)
        self.entry_outdir.insert(0, str(self.base_dir / "Builds"))
        self.entry_outdir.grid(row=1, column=1, columnspan=4, padx=6, pady=6, sticky="ew")
        self._entries.append(self.entry_outdir)
        b_out = ctk.CTkButton(parent, text="Обзор", width=85, command=self.pick_outdir)
        b_out.grid(row=1, column=5, padx=10, pady=6)
        self._sec_buttons.append(b_out)

        _lbl("Иконка:", 2, 0, padx=10, pady=6, sticky="w")
        self.entry_icon = ctk.CTkEntry(parent, placeholder_text=".ico, .png, .jpg (автоконвертация)")
        self.entry_icon.grid(row=2, column=1, columnspan=4, padx=6, pady=6, sticky="ew")
        self._entries.append(self.entry_icon)
        b_ico = ctk.CTkButton(parent, text="Обзор", width=85, command=self.pick_icon)
        b_ico.grid(row=2, column=5, padx=10, pady=6)
        self._sec_buttons.append(b_ico)

        _lbl("Имя проекта:", 3, 0, padx=10, pady=8, sticky="w")
        self.entry_name = ctk.CTkEntry(parent, placeholder_text="MyApp")
        self.entry_name.grid(row=3, column=1, padx=6, pady=8, sticky="ew")
        self._entries.append(self.entry_name)

        _lbl("Версия:", 3, 2, padx=(12, 4), pady=8, sticky="e")
        self.entry_version = ctk.CTkEntry(parent, width=90)
        self.entry_version.insert(0, "1.0.0")
        self.entry_version.grid(row=3, column=3, padx=4, pady=8)
        self._entries.append(self.entry_version)

        b_v1 = ctk.CTkButton(parent, text="+0.0.1", width=65, command=lambda: self.bump_version(2))
        b_v1.grid(row=3, column=4, padx=3, pady=8)
        self._sec_buttons.append(b_v1)

        b_v2 = ctk.CTkButton(parent, text="+0.1.0", width=65, command=lambda: self.bump_version(1))
        b_v2.grid(row=3, column=5, padx=(3, 10), pady=8)
        self._sec_buttons.append(b_v2)

        opts = ctk.CTkFrame(parent, corner_radius=8)
        opts.grid(row=4, column=0, columnspan=6, padx=10, pady=(6, 10), sticky="ew")
        self._subframes.append(opts)

        self.var_onefile = ctk.BooleanVar(value=True)
        self.var_console = ctk.BooleanVar(value=False)
        self.var_debug = ctk.BooleanVar(value=False)
        self.var_uac = ctk.BooleanVar(value=False)
        self.var_autodeps = ctk.BooleanVar(value=True)
        self.var_upx = ctk.BooleanVar(value=False)
        self.var_installer = ctk.BooleanVar(value=False)
        self.var_autobump = ctk.BooleanVar(value=False)
        self.var_save_sources = ctk.BooleanVar(value=True)

        cbs = [
            ("Один файл (--onefile)", self.var_onefile, 0, 0, None),
            ("Консоль (--console)", self.var_console, 0, 1, None),
            ("Режим DEBUG (логи + spec)", self.var_debug, 0, 2, self._on_debug_toggle),
            ("Права админа (--uac-admin)", self.var_uac, 0, 3, None),
            ("Автопоиск и докачка библиотек", self.var_autodeps, 1, 0, None),
            ("Сжатие UPX (меньше вес)", self.var_upx, 1, 1, None),
            ("Установщик (Inno Setup)", self.var_installer, 1, 2, None),
            ("Авто +0.0.1 после сборки", self.var_autobump, 1, 3, None),
            ("Сохранять исходники в папку версии", self.var_save_sources, 2, 0, None),
        ]
        for text, var, r, c, cmd in cbs:
            cb = ctk.CTkCheckBox(opts, text=text, variable=var, command=cmd)
            cb.grid(row=r, column=c, columnspan=2 if r == 2 else 1, padx=12, pady=6 if r > 0 else (8, 6), sticky="w")
            self._checkboxes.append(cb)

    def _build_tab_extra(self, parent):
        parent.grid_columnconfigure(1, weight=1)

        def _lbl(text, r, c, **kw):
            l = ctk.CTkLabel(parent, text=text)
            l.grid(row=r, column=c, **kw)
            self._dim_labels.append(l)

        _lbl("Пакеты pip:", 0, 0, padx=10, pady=6, sticky="w")
        self.entry_deps = ctk.CTkEntry(parent, placeholder_text="Рекурсивный AST-сканер заполнит автоматически...")
        self.entry_deps.grid(row=0, column=1, columnspan=2, padx=6, pady=6, sticky="ew")
        self._entries.append(self.entry_deps)
        self.btn_scan = ctk.CTkButton(parent, text="🔍 Сканировать", width=120, command=self.scan_dependencies_ui)
        self.btn_scan.grid(row=0, column=3, padx=10, pady=6)

        _lbl("Свои флаги:", 1, 0, padx=10, pady=6, sticky="w")
        self.entry_flags = ctk.CTkEntry(parent, placeholder_text="Например: --exclude-module matplotlib --splash img.png")
        self.entry_flags.grid(row=1, column=1, columnspan=3, padx=(6, 10), pady=6, sticky="ew")
        self._entries.append(self.entry_flags)

        _lbl("Автор (EXE):", 2, 0, padx=10, pady=6, sticky="w")
        self.entry_author = ctk.CTkEntry(parent, placeholder_text="Например: Evilcat")
        self.entry_author.grid(row=2, column=1, padx=6, pady=6, sticky="ew")
        self._entries.append(self.entry_author)

        _lbl("Описание:", 2, 2, padx=(10, 4), pady=6, sticky="e")
        self.entry_desc = ctk.CTkEntry(parent, placeholder_text="Краткое описание программы")
        self.entry_desc.grid(row=2, column=3, padx=(4, 10), pady=6, sticky="ew")
        self._entries.append(self.entry_desc)

        _lbl("Доп. файлы / DLL:", 3, 0, padx=10, pady=(8, 4), sticky="nw")
        data_box = ctk.CTkFrame(parent, corner_radius=8)
        data_box.grid(row=3, column=1, columnspan=2, padx=6, pady=(8, 4), sticky="ew")
        data_box.grid_columnconfigure(0, weight=1)
        self._subframes.append(data_box)

        self.lbl_data_list = ctk.CTkTextbox(data_box, height=74, font=("Consolas", 11))
        self.lbl_data_list.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        self.lbl_data_list.configure(state="disabled")

        self.var_copy_beside = ctk.BooleanVar(value=False)
        cb_copy = ctk.CTkCheckBox(
            parent,
            text="Также копировать эти файлы рядом с .exe (в папку сборки)",
            variable=self.var_copy_beside,
        )
        cb_copy.grid(row=4, column=1, columnspan=2, padx=6, pady=(0, 8), sticky="w")
        self._checkboxes.append(cb_copy)

        data_btns = ctk.CTkFrame(parent, fg_color="transparent")
        data_btns.grid(row=3, column=3, rowspan=2, padx=10, pady=(8, 8), sticky="n")

        for text, cmd in [
            ("+ Файл / DLL", self.add_data_file),
            ("+ Папка", self.add_data_folder),
            ("🔍 Найти .dll", self.find_local_dlls),
            ("Очистить", self.clear_data_items),
        ]:
            b = ctk.CTkButton(data_btns, text=text, width=120, height=24, command=cmd)
            b.pack(pady=2)
            self._sec_buttons.append(b)

    # --- ПРИМЕНЕНИЕ ТЕМЫ ---
    def apply_theme(self, theme_name: str, save: bool = True):
        t = THEMES.get(theme_name, THEMES["Монохром"])
        self.current_theme_name = theme_name

        self.configure(fg_color=t["bg_main"])
        for c in self._cards:
            c.configure(fg_color=t["bg_card"], border_color=t["border"])
        for sf in self._subframes:
            sf.configure(fg_color=t["bg_sub"])
        for e in self._entries:
            e.configure(fg_color=t["bg_input"], border_color=t["border"], text_color=t["text_main"])
        for l in self._dim_labels:
            l.configure(text_color=t["text_dim"])
        for b in self._sec_buttons:
            b.configure(fg_color=t["bg_input"], hover_color=t["secondary_hover"], text_color=t["text_main"], border_width=1, border_color=t["border"])
        for cb in self._checkboxes:
            cb.configure(fg_color=t["accent"], hover_color=t["accent_hover"], checkmark_color=t["accent_text"], text_color=t["text_main"])

        self.title_lbl.configure(text_color=t["accent"])
        self.sub_lbl.configure(text_color=t["text_dim"])

        for menu in (self.theme_menu, self.profile_menu):
            menu.configure(fg_color=t["bg_input"], button_color=t["secondary"], button_hover_color=t["secondary_hover"], text_color=t["text_main"])

        self.tabs.configure(
            fg_color=t["bg_card"],
            border_color=t["border"],
            segmented_button_fg_color=t["bg_input"],
            segmented_button_selected_color=t["secondary"],
            segmented_button_selected_hover_color=t["secondary_hover"],
            segmented_button_unselected_color=t["bg_input"],
        )

        self.btn_pick_script.configure(fg_color=t["accent"], hover_color=t["accent_hover"], text_color=t["accent_text"])
        self.btn_scan.configure(fg_color=t["secondary"], hover_color=t["secondary_hover"], text_color=t["text_main"])
        self.btn_build.configure(fg_color=t["build_btn"], hover_color=t["build_hover"], text_color=t["build_text"])
        self.btn_stop.configure(fg_color=t["danger"], hover_color=t["danger_hover"], text_color="#FFFFFF")
        self.btn_del_prof.configure(fg_color=t["bg_input"], hover_color=t["danger"], text_color=t["text_main"])

        self.textbox_log.configure(fg_color=t["bg_log"], text_color=t["log_text"])
        self.lbl_data_list.configure(fg_color=t["bg_log"], text_color=t["text_main"])
        self.progressbar.configure(fg_color=t["bg_input"], progress_color=t["accent"])

        if save:
            self.settings["theme"] = theme_name
            self._save_json(self.settings_file, self.settings)

    # --- УТИЛИТЫ UI ---
    def _on_debug_toggle(self):
        if self.var_debug.get():
            self.var_console.set(True)

    def log(self, text: str):
        def _append():
            self.textbox_log.insert("end", text + "\n")
            self.textbox_log.see("end")
        self.after(0, _append)

    def set_status(self, text: str):
        self.after(0, lambda: self.lbl_status.configure(text=text))

    def _update_data_textbox(self):
        self.lbl_data_list.configure(state="normal")
        self.lbl_data_list.delete("1.0", "end")
        self.lbl_data_list.insert("end", "\n".join(self.extra_data_items) if self.extra_data_items else "(нет прикреплённых файлов/DLL)")
        self.lbl_data_list.configure(state="disabled")

    def add_data_file(self):
        paths = filedialog.askopenfilenames()
        for path in paths:
            if path and path not in self.extra_data_items:
                self.extra_data_items.append(path)
        self._update_data_textbox()

    def add_data_folder(self):
        path = filedialog.askdirectory()
        if path and path not in self.extra_data_items:
            self.extra_data_items.append(path)
            self._update_data_textbox()

    def find_local_dlls(self):
        script_str = self.entry_script.get().strip()
        if not script_str or not os.path.exists(script_str):
            return
        folder = Path(script_str).parent
        found = [str(p) for p in folder.glob("*.dll")]
        added = 0
        for f in found:
            if f not in self.extra_data_items:
                self.extra_data_items.append(f)
                added += 1
        self._update_data_textbox()
        if added > 0:
            self.log(f"[DLL] Автоматически найдено и добавлено библиотек: {added}")

    def clear_data_items(self):
        self.extra_data_items.clear()
        self._update_data_textbox()

    def pick_script(self):
        path = filedialog.askopenfilename(filetypes=[("Python scripts", "*.py")])
        if not path:
            return
        self.entry_script.delete(0, "end")
        self.entry_script.insert(0, path)

        app_name = Path(path).stem
        self.entry_name.delete(0, "end")
        self.entry_name.insert(0, app_name)

        if app_name in self.profiles:
            self.profile_var.set(app_name)
            self.load_selected_profile(app_name)
        else:
            self.scan_dependencies_ui()
            self.find_local_dlls()

    def pick_outdir(self):
        path = filedialog.askdirectory()
        if path:
            self.entry_outdir.delete(0, "end")
            self.entry_outdir.insert(0, path)

    def pick_icon(self):
        path = filedialog.askopenfilename(filetypes=[("Images & Icons", "*.ico *.png *.jpg *.jpeg *.webp")])
        if path:
            self.entry_icon.delete(0, "end")
            self.entry_icon.insert(0, path)

    def bump_version(self, index: int):
        parts = self.entry_version.get().strip().split(".")
        while len(parts) < 3:
            parts.append("0")
        try:
            nums = [int(p) for p in parts[:3]]
            nums[index] += 1
            if index == 1:
                nums[2] = 0
            self.entry_version.delete(0, "end")
            self.entry_version.insert(0, ".".join(map(str, nums)))
        except ValueError:
            self.entry_version.delete(0, "end")
            self.entry_version.insert(0, "1.0.0")

    # --- ПРОФИЛИ ---
    def save_current_profile(self, silent=False):
        name = self.entry_name.get().strip()
        if not name:
            if not silent:
                messagebox.showwarning("Профиль", "Сначала укажи имя проекта.")
            return
        self.profiles[name] = {
            "script": self.entry_script.get().strip(),
            "outdir": self.entry_outdir.get().strip(),
            "icon": self.entry_icon.get().strip(),
            "version": self.entry_version.get().strip(),
            "author": self.entry_author.get().strip(),
            "desc": self.entry_desc.get().strip(),
            "deps": self.entry_deps.get().strip(),
            "flags": self.entry_flags.get().strip(),
            "extra_data": self.extra_data_items,
            "copy_beside": self.var_copy_beside.get(),
            "onefile": self.var_onefile.get(),
            "console": self.var_console.get(),
            "debug": self.var_debug.get(),
            "uac": self.var_uac.get(),
            "autodeps": self.var_autodeps.get(),
            "upx": self.var_upx.get(),
            "installer": self.var_installer.get(),
            "autobump": self.var_autobump.get(),
            "save_sources": self.var_save_sources.get(),
        }
        self._save_json(self.config_file, self.profiles)
        self._refresh_profile_menu()
        self.profile_var.set(name)
        if not silent:
            self.log(f"[Профиль] Сохранён '{name}' (v{self.entry_version.get().strip()})")

    def load_selected_profile(self, name: str):
        if name not in self.profiles:
            return
        p = self.profiles[name]
        for entry, key, default in [
            (self.entry_script, "script", ""),
            (self.entry_outdir, "outdir", str(self.base_dir / "Builds")),
            (self.entry_icon, "icon", ""),
            (self.entry_version, "version", "1.0.0"),
            (self.entry_author, "author", ""),
            (self.entry_desc, "desc", ""),
            (self.entry_deps, "deps", ""),
            (self.entry_flags, "flags", ""),
        ]:
            entry.delete(0, "end")
            entry.insert(0, p.get(key, default))

        self.entry_name.delete(0, "end")
        self.entry_name.insert(0, name)

        self.extra_data_items = list(p.get("extra_data", []))
        self._update_data_textbox()

        for var, key, default in [
            (self.var_copy_beside, "copy_beside", False),
            (self.var_onefile, "onefile", True),
            (self.var_console, "console", False),
            (self.var_debug, "debug", False),
            (self.var_uac, "uac", False),
            (self.var_autodeps, "autodeps", True),
            (self.var_upx, "upx", False),
            (self.var_installer, "installer", False),
            (self.var_autobump, "autobump", False),
            (self.var_save_sources, "save_sources", True),
        ]:
            var.set(p.get(key, default))
        self.log(f"[Профиль] Загружен '{name}' (v{p.get('version', '1.0.0')})")

    def delete_current_profile(self):
        name = self.profile_var.get()
        if name in self.profiles:
            del self.profiles[name]
            self._save_json(self.config_file, self.profiles)
            self._refresh_profile_menu()
            self.profile_var.set("— Новый проект —")
            self.log(f"[Профиль] Удалён '{name}'")

    # --- РЕКУРСИВНЫЙ AST-СКАНЕР ---
    def scan_imports_recursive(self, entry_script: Path) -> tuple[set[str], set[str], set[Path]]:
        visited: set[Path] = set()
        raw_imports: set[str] = set()
        project_dir = entry_script.parent

        def _scan_file(file_path: Path):
            resolved = file_path.resolve()
            if resolved in visited or not resolved.exists():
                return
            visited.add(resolved)
            try:
                tree = ast.parse(resolved.read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                return

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        mod_name = alias.name.split(".")[0]
                        raw_imports.add(mod_name)
                        local_py = project_dir / f"{mod_name}.py"
                        if local_py.exists():
                            _scan_file(local_py)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    mod_name = node.module.split(".")[0]
                    if node.level == 0:
                        raw_imports.add(mod_name)
                    local_py = project_dir / f"{mod_name}.py"
                    if local_py.exists():
                        _scan_file(local_py)

        _scan_file(entry_script)

        stdlib = getattr(sys, "stdlib_module_names", set())
        local_modules = {p.stem for p in project_dir.glob("*.py")}
        local_packages = {p.name for p in project_dir.iterdir() if p.is_dir() and (p / "__init__.py").exists()}
        local_dll_names = [p.stem.lower() for p in project_dir.glob("*.dll")]

        pip_packages = set()
        for mod in raw_imports:
            if (
                mod in stdlib
                or mod in local_modules
                or mod in local_packages
                or mod in IGNORED_IMPORTS
                or mod.startswith("_")
            ):
                continue
            if any(mod.lower() in dll_name for dll_name in local_dll_names):
                continue
            pip_packages.add(IMPORT_TO_PIP.get(mod, mod))

        return pip_packages, raw_imports, visited

    def scan_dependencies_ui(self):
        script_str = self.entry_script.get().strip()
        if not script_str or not os.path.exists(script_str):
            return
        pkgs, _, _ = self.scan_imports_recursive(Path(script_str))
        self.entry_deps.delete(0, "end")
        self.entry_deps.insert(0, " ".join(sorted(pkgs)))
        self.log(f"[AST-Сканер] Пакеты: {', '.join(sorted(pkgs)) if pkgs else 'не требуются'}")

    # --- СОХРАНЕНИЕ ИСХОДНИКОВ ---
    def save_build_sources(self, project_out_dir: Path, visited_scripts: set[Path], script_path: Path, icon_path_str: str):
        src_dir = project_out_dir / "Исходники"
        src_dir.mkdir(parents=True, exist_ok=True)
        copied = 0

        # 1. Главный скрипт и все локальные .py модули
        for py_file in visited_scripts:
            if py_file.exists():
                shutil.copy2(py_file, src_dir / py_file.name)
                copied += 1

        # 2. requirements.txt, если есть
        req_txt = script_path.parent / "requirements.txt"
        if req_txt.exists():
            shutil.copy2(req_txt, src_dir / req_txt.name)
            copied += 1

        # 3. Иконка (оригинал)
        if icon_path_str and os.path.exists(icon_path_str):
            ico_p = Path(icon_path_str)
            shutil.copy2(ico_p, src_dir / ico_p.name)
            copied += 1

        # 4. Все прикреплённые файлы, DLL и папки
        for item in self.extra_data_items:
            p = Path(item)
            if not p.exists():
                continue
            dst = src_dir / p.name
            if p.is_dir():
                shutil.copytree(p, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(p, dst)
            copied += 1

        self.log(f"[Исходники] Сохранено объектов в 'Исходники/': {copied}")

    # --- КОМАНДА PYINSTALLER ---
    def build_pyinstaller_cmd(self, py_exe: Path, script_path: Path, app_name: str, out_dir: Path, work_dir: Path, icon_ico: str | None, ver_file: Path | None, raw_imports: set[str], packages: set[str]) -> list[str]:
        cmd = [
            str(py_exe), "-m", "PyInstaller",
            "--noconfirm",
            "--name", app_name,
            "--distpath", str(out_dir),
            "--workpath", str(work_dir),
            "--specpath", str(work_dir),
        ]
        if ver_file:
            cmd.extend(["--version-file", str(ver_file)])
        cmd.append("--onefile" if self.var_onefile.get() else "--onedir")
        cmd.append("--console" if (self.var_console.get() or self.var_debug.get()) else "--windowed")

        if self.var_uac.get():
            cmd.append("--uac-admin")
        if not self.var_upx.get():
            cmd.append("--noupx")
        if self.var_debug.get():
            cmd.extend(["--log-level", "DEBUG"])
        if icon_ico:
            cmd.extend(["--icon", icon_ico])

        sep = ";" if os.name == "nt" else ":"
        binary_exts = {".dll", ".pyd", ".so", ".sys"}
        for item in self.extra_data_items:
            p = Path(item)
            if p.exists():
                dest = p.name if p.is_dir() else "."
                flag = "--add-binary" if (p.is_file() and p.suffix.lower() in binary_exts) else "--add-data"
                cmd.extend([flag, f"{p}{sep}{dest}"])

        for lib in COLLECT_ALL_LIBS:
            if lib in raw_imports or lib in packages:
                cmd.extend(["--collect-all", lib])

        for mod, hiddens in AUTO_HIDDEN_IMPORTS.items():
            if mod in raw_imports:
                for h in hiddens:
                    cmd.extend(["--hidden-import", h])

        custom_flags = self.entry_flags.get().strip()
        if custom_flags:
            try:
                cmd.extend(shlex.split(custom_flags))
            except Exception:
                cmd.extend(custom_flags.split())

        cmd.append(str(script_path))
        return cmd

    def copy_pyinstaller_cmd(self):
        script_str = self.entry_script.get().strip()
        if not script_str:
            return
        script_path = Path(script_str)
        app_name = self.entry_name.get().strip() or script_path.stem
        version = self.entry_version.get().strip() or "1.0.0"
        out_dir = Path(self.entry_outdir.get().strip() or (self.base_dir / "Builds")) / app_name / f"{app_name}_v{version}"
        pkgs, raw, _ = self.scan_imports_recursive(script_path) if script_path.exists() else (set(), set(), set())
        cmd = self.build_pyinstaller_cmd(self.portable_dir / "python.exe", script_path, app_name, out_dir, out_dir / "_build_temp", self.entry_icon.get().strip() or None, None, raw, pkgs)
        cmd_str = subprocess.list2cmdline(cmd)
        self.clipboard_clear()
        self.clipboard_append(cmd_str)
        self.log("[Буфер] Команда PyInstaller скопирована.")

    # --- СИСТЕМНЫЕ ВЫЗОВЫ ---
    def run_cmd(self, cmd: list[str], cwd: Path | None = None) -> int:
        if self.cancel_requested:
            return -1
        self.log(f"$ {' '.join(cmd)}")
        self.current_process = subprocess.Popen(
            cmd,
            cwd=str(cwd) if cwd else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        for line in self.current_process.stdout:
            if self.cancel_requested:
                break
            self.log(line.rstrip())
        self.current_process.wait()
        rc = self.current_process.returncode
        self.current_process = None
        return rc

    def cancel_build(self):
        if not self.is_building:
            return
        self.cancel_requested = True
        self.log("\n⏹ Запрошена отмена сборки...")
        if self.current_process and self.current_process.poll() is None:
            try:
                self.current_process.terminate()
            except Exception:
                pass

    def ensure_portable_python(self) -> Path:
        py_exe = self.portable_dir / "python.exe"
        if py_exe.exists() and (self.portable_dir / "tcl").exists():
            return py_exe

        if self.portable_dir.exists():
            shutil.rmtree(self.portable_dir, ignore_errors=True)

        self.portable_dir.mkdir(parents=True, exist_ok=True)
        archive = self.portable_dir / "py.tar.gz"
        self.set_status("Скачиваю автономный Python 3.11...")
        self.log("[1/5] Скачиваю автономный Python 3.11 (с Tkinter)...")
        urllib.request.urlretrieve(PORTABLE_PY_URL, archive)

        self.set_status("Распаковываю Python...")
        self.log("[2/5] Распаковываю Python...")
        with tarfile.open(archive, "r:gz") as tar:
            for member in tar.getmembers():
                parts = Path(member.name).parts
                if len(parts) > 1:
                    member.name = str(Path(*parts[1:]))
                    tar.extract(member, self.portable_dir)
        archive.unlink(missing_ok=True)
        return py_exe

    def update_portable_env(self):
        if self.is_building:
            return
        def _worker():
            self.log("\n=== Обновление .py_portable (pip + PyInstaller) ===")
            self.set_status("Обновление .py_portable...")
            self.after(0, self.progressbar.start)
            try:
                py_exe = self.ensure_portable_python()
                self.run_cmd([str(py_exe), "-m", "pip", "install", "--upgrade", "pip", "pyinstaller", "--no-warn-script-location"])
                self.log("✅ Окружение обновлено!")
                self.set_status("Окружение обновлено")
            except Exception as e:
                self.log(f"❌ Ошибка обновления: {e}")
            finally:
                self.after(0, self.progressbar.stop)
                self.after(0, lambda: self.progressbar.set(0))
        threading.Thread(target=_worker, daemon=True).start()

    def create_version_info(self, app_name: str, version: str, author: str, desc: str, work_dir: Path) -> Path:
        parts = [int(x) for x in version.split(".") if x.isdigit()]
        while len(parts) < 4:
            parts.append(0)
        ver_tuple = tuple(parts[:4])
        ver_str = ".".join(map(str, ver_tuple))

        content = f"""VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={ver_tuple},
    prodvers={ver_tuple},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [
          StringStruct(u'CompanyName', u'{author or "Buildinator"}'),
          StringStruct(u'FileDescription', u'{desc or app_name}'),
          StringStruct(u'FileVersion', u'{ver_str}'),
          StringStruct(u'InternalName', u'{app_name}'),
          StringStruct(u'OriginalFilename', u'{app_name}.exe'),
          StringStruct(u'ProductName', u'{app_name}'),
          StringStruct(u'ProductVersion', u'{ver_str}')
        ]
      )
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
        vfile = work_dir / "version_info.txt"
        vfile.write_text(content, encoding="utf-8")
        return vfile

    def prepare_icon(self, icon_path: str, work_dir: Path) -> str | None:
        if not icon_path or not os.path.exists(icon_path):
            return None
        p = Path(icon_path)
        if p.suffix.lower() == ".ico":
            return str(p)
        ico_out = work_dir / "app_icon.ico"
        img = Image.open(p).convert("RGBA")
        img.save(ico_out, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
        self.log(f"[Иконка] Конвертирована в {ico_out.name}")
        return str(ico_out)

    def create_inno_installer(self, app_name: str, version: str, dist_dir: Path, exe_name: str, icon_ico: str | None):
        iss_path = dist_dir / f"{app_name}_v{version}.iss"
        icon_line = f"SetupIconFile={icon_ico}" if icon_ico else ""
        source_files = (
            f'Source: "{dist_dir / exe_name}"; DestDir: "{{app}}"; Flags: ignoreversion'
            if self.var_onefile.get()
            else f'Source: "{dist_dir / app_name}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs'
        )
        iss_content = f"""[Setup]
AppName={app_name}
AppVersion={version}
DefaultDirName={{autopf}}\\{app_name}
DefaultGroupName={app_name}
OutputDir={dist_dir}
OutputBaseFilename=Setup_{app_name}_v{version}
Compression=lzma2
SolidCompression=yes
{icon_line}

[Files]
{source_files}

[Icons]
Name: "{{group}}\\{app_name}"; Filename: "{{app}}\\{exe_name}"
Name: "{{autodesktop}}\\{app_name}"; Filename: "{{app}}\\{exe_name}"
"""
        iss_path.write_text(iss_content, encoding="utf-8-sig")
        self.log(f"[Inno Setup] Скрипт создан: {iss_path.name}")

        candidates = [
            Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
            Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
        ]
        iscc = next((c for c in candidates if c.exists()), None)
        if iscc:
            self.log("[Inno Setup] Компиляция установщика...")
            self.run_cmd([str(iscc), str(iss_path)])
        else:
            self.log("[Inno Setup] ISCC.exe не найден. Установи Inno Setup 6 для автокомпиляции .iss.")

    # --- СБОРКА ---
    def start_build(self):
        if self.is_building:
            return
        script_str = self.entry_script.get().strip()
        if not script_str or not os.path.exists(script_str):
            messagebox.showerror("Ошибка", "Выбери существующий .py файл!")
            return

        self.save_current_profile(silent=True)
        self.is_building = True
        self.cancel_requested = False
        self.btn_build.configure(state="disabled", text="⏳ СБОРКА...")
        self.btn_stop.configure(state="normal")
        self.btn_open.configure(state="disabled")
        self.btn_test.configure(state="disabled")
        self.textbox_log.delete("1.0", "end")
        self.progressbar.start()

        threading.Thread(target=self._build_worker, daemon=True).start()

    def _build_worker(self):
        t0 = time.time()
        try:
            script_path = Path(self.entry_script.get().strip())
            app_name = self.entry_name.get().strip() or script_path.stem
            version = self.entry_version.get().strip() or "1.0.0"
            out_root = Path(self.entry_outdir.get().strip() or (self.base_dir / "Builds"))
            project_out_dir = out_root / app_name / f"{app_name}_v{version}"
            work_dir = project_out_dir / "_build_temp"
            project_out_dir.mkdir(parents=True, exist_ok=True)
            work_dir.mkdir(parents=True, exist_ok=True)

            self.set_status(f"Сборка {app_name} v{version}...")
            self.log(f"=== СТАРТ СБОРКИ: {app_name} v{version} ===")
            self.log(f"📁 Папка вывода: {project_out_dir}")

            py_exe = self.ensure_portable_python()
            if self.cancel_requested:
                raise RuntimeError("Сборка отменена пользователем.")

            for dll in script_path.parent.glob("*.dll"):
                dll_str = str(dll)
                if dll_str not in self.extra_data_items:
                    self.extra_data_items.append(dll_str)
                    self.log(f"[Авто-DLL] Найдена и будет вшита в EXE: {dll.name}")
            self.after(0, self._update_data_textbox)

            _, raw_imports, visited_scripts = self.scan_imports_recursive(script_path)
            packages_to_install = {"pyinstaller"}
            if self.var_autodeps.get():
                packages_to_install.update(self.entry_deps.get().strip().split())

            self.set_status("Проверка зависимостей...")
            self.log("[3/5] Сверка пакетов в .py_portable...")
            res = subprocess.run(
                [str(py_exe), "-m", "pip", "list", "--format=json"],
                capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            installed = set()
            if res.returncode == 0:
                try:
                    installed = {item["name"].lower().replace("_", "-") for item in json.loads(res.stdout)}
                except Exception:
                    pass

            missing = [p for p in sorted(packages_to_install) if p.lower().replace("_", "-") not in installed]
            if missing:
                self.set_status(f"Установка: {', '.join(missing)}")
                self.log(f"[3/5] Докачиваю недостающее: {', '.join(missing)}")
                if self.run_cmd([str(py_exe), "-m", "pip", "install", "--no-warn-script-location", *missing]) != 0:
                    raise RuntimeError("Ошибка установки пакетов или сборка отменена!")
            else:
                self.log("[3/5] Все зависимости уже на месте.")

            req_txt = script_path.parent / "requirements.txt"
            if req_txt.exists() and not self.cancel_requested:
                self.log("[3.1/5] Найден requirements.txt, доустанавливаю...")
                self.run_cmd([str(py_exe), "-m", "pip", "install", "--no-warn-script-location", "-r", str(req_txt)])

            if self.cancel_requested:
                raise RuntimeError("Сборка отменена пользователем.")

            icon_raw = self.entry_icon.get().strip()
            icon_ico = self.prepare_icon(icon_raw, work_dir)
            ver_file = self.create_version_info(app_name, version, self.entry_author.get().strip(), self.entry_desc.get().strip(), work_dir)
            cmd = self.build_pyinstaller_cmd(py_exe, script_path, app_name, project_out_dir, work_dir, icon_ico, ver_file, raw_imports, packages_to_install)

            self.set_status("Компиляция PyInstaller...")
            self.log("[4/5] Компиляция через PyInstaller...")
            if self.run_cmd(cmd) != 0:
                raise RuntimeError("PyInstaller завершился с ошибкой или был отменён!")

            if self.var_copy_beside.get() and self.extra_data_items:
                target_dir = project_out_dir if self.var_onefile.get() else (project_out_dir / app_name)
                for item in self.extra_data_items:
                    p = Path(item)
                    if not p.exists():
                        continue
                    dst = target_dir / p.name
                    if p.is_dir():
                        shutil.copytree(p, dst, dirs_exist_ok=True)
                    else:
                        shutil.copy2(p, dst)
                self.log(f"[Файлы] Скопировано рядом с .exe: {len(self.extra_data_items)} шт.")

            if self.var_save_sources.get():
                self.save_build_sources(project_out_dir, visited_scripts, script_path, icon_raw)

            if self.var_installer.get() and not self.cancel_requested:
                self.set_status("Генерация установщика...")
                self.log("[5/5] Генерация установщика...")
                self.create_inno_installer(app_name, version, project_out_dir, f"{app_name}.exe", icon_ico)

            if not self.var_debug.get():
                shutil.rmtree(work_dir, ignore_errors=True)
            else:
                self.log(f"[DEBUG] Временные файлы и .spec сохранены в: {work_dir}")

            self.last_output_dir = project_out_dir
            self.last_exe_path = (
                project_out_dir / f"{app_name}.exe"
                if self.var_onefile.get()
                else project_out_dir / app_name / f"{app_name}.exe"
            )

            elapsed = time.time() - t0
            size_str = ""
            if self.last_exe_path.exists():
                mb = self.last_exe_path.stat().st_size / (1024 * 1024)
                size_str = f" | Размер: {mb:.1f} МБ"

            self.log(f"\n✅ ГОТОВО за {elapsed:.1f} сек{size_str}")
            self.log(f"📁 {project_out_dir}")
            self.set_status(f"Готово ({elapsed:.1f} сек{size_str})")

            if self.var_autobump.get():
                self.after(0, lambda: (self.bump_version(2), self.save_current_profile(silent=True)))

            if winsound:
                winsound.MessageBeep(winsound.MB_OK)

            self.after(0, lambda: self.btn_open.configure(state="normal"))
            if self.last_exe_path.exists():
                self.after(0, lambda: self.btn_test.configure(state="normal"))

        except Exception as e:
            self.log(f"\n❌ {e}")
            self.set_status("Ошибка / Отменено")
            if winsound:
                winsound.MessageBeep(winsound.MB_ICONHAND)
        finally:
            self.is_building = False
            self.after(0, self.progressbar.stop)
            self.after(0, lambda: self.progressbar.set(0))
            self.after(0, lambda: self.btn_build.configure(state="normal", text="🚀 ЗАПУСТИТЬ СБОРЩИКОНАТОР"))
            self.after(0, lambda: self.btn_stop.configure(state="disabled"))

    def test_run_exe(self):
        if not self.last_exe_path or not self.last_exe_path.exists():
            return
        self.log(f"\n▶ ТЕСТ-ЗАПУСК: {self.last_exe_path.name}")
        def _runner():
            rc = self.run_cmd([str(self.last_exe_path)], cwd=self.last_exe_path.parent)
            self.log(f"[Тест-запуск] Процесс завершился с кодом: {rc}")
        threading.Thread(target=_runner, daemon=True).start()

    def open_last_output(self):
        if self.last_output_dir and self.last_output_dir.exists():
            os.startfile(str(self.last_output_dir))


if __name__ == "__main__":
    app = BuildinatorApp()
    app.mainloop()