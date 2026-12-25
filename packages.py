# -*- coding: utf-8 -*-
"""Paket- und Brückensystem (wie bei Python).

nutze "paket" bindet ein Modul ein. Fehlende Python-Pakete werden erkannt
und nach Bestaetigung automatisch installiert. Brücken zu Python-Libs.
"""

import subprocess
import sys
import importlib
import json
import os

REGISTRY_FILE = "nexus_packages.json"

DEFAULT_REGISTRY = {
    "nexus2d": {"pip": None, "desc": "2D-Spiel-Bausteine"},
    "nexus3d": {"pip": None, "desc": "3D-Szene-Bausteine"},
    "nexusdesign": {"pip": None, "desc": "Design & Grafik"},
    "nexuski": {"pip": "openai", "desc": "KI-Bausteine (Text/Bild/Sprache)"},
    "nexusaudio": {"pip": "pygame", "desc": "Audio"},
    "nexusfiles": {"pip": None, "desc": "Dateien"},
    "pygame": {"pip": "pygame", "desc": "Pygame-Bruecke"},
    "numpy": {"pip": "numpy", "desc": "Numerik"},
}

def load_registry():
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return dict(DEFAULT_REGISTRY)

def save_registry(reg):
    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2, ensure_ascii=False)

def ensure_package(name, auto=False, confirm=True):
    reg = load_registry()
    info = reg.get(name, {"pip": name, "desc": name})
    pip_name = info.get("pip", name)
    if pip_name is None:
        print(f"[nutze] {name} (intern) geladen.")
        return True
    try:
        importlib.import_module(pip_name or name)
        print(f"[nutze] {name} bereits vorhanden.")
        return True
    except ImportError:
        print(f"[nutze] {name} fehlt ({pip_name}).")
        if not auto and confirm:
            ans = input(f"{name} installieren? (j/n): ").strip().lower()
            if ans not in ("j", "y", "ja", "yes"):
                print("[nutze] Abgebrochen.")
                return False
        print(f"[nutze] installiere {pip_name} ...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
            print(f"[nutze] {name} installiert.")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[nutze] Installation fehlgeschlagen: {e}")
            return False

def bridge(module_name):
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None

class PackageManager:
    def __init__(self):
        self.loaded = []

    def use(self, name, auto=False):
        name = name.strip().strip('"').strip("'")
        ok = ensure_package(name, auto=auto)
        if ok:
            self.loaded.append(name)
        return ok

    def list_loaded(self):
        return list(self.loaded)


if __name__ == "__main__":
    pm = PackageManager()
    pm.use("numpy", auto=False)
    print("geladen:", pm.list_loaded())
