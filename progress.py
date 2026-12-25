# -*- coding: utf-8 -*-
"""Fortschrittsanzeige: Level, XP, Prozent, erledigte Aufgaben.

Speichert in progress.json. Zeigt Status im Terminal.
"""

import json
import os

PROGRESS_FILE = "progress.json"

LEVELS = [
    ("Anfaenger", 0),
    ("Entdecker", 100),
    ("Macher", 250),
    ("Profi", 500),
    ("Meister", 1000),
]

TASKS = [
    ("start_script", "Ein Programm starten und Tasten druecken", 20),
    ("wait_use", "Wartezeiten nutzen", 10),
    ("repeat_loop", "Eine Schleife schreiben", 20),
    ("if_cond", "Eine Bedingung nutzen", 20),
    ("wish_flow", "Wunsch-Fluss nutzen", 30),
    ("blocks", "Bloecke in Code uebersetzen", 20),
    ("transpile", "Transpiler nutzen", 20),
    ("package", "Ein Paket einbinden", 20),
    ("game2d", "Ein 2D-Spiel bauen", 40),
    ("game3d", "Eine 3D-Szene bauen", 40),
]

def default_state():
    return {"xp": 0, "done": [], "level": "Anfaenger"}

def load():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_state()
    return default_state()

def save(state):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def level_for_xp(xp):
    cur = LEVELS[0][0]
    for name, thr in LEVELS:
        if xp >= thr:
            cur = name
    return cur

def next_threshold(xp):
    for name, thr in LEVELS:
        if xp < thr:
            return thr
    return LEVELS[-1][1]

def complete(task_id):
    state = load()
    if task_id in state["done"]:
        print(f"[fortschritt] '{task_id}' bereits erledigt.")
        return state
    task = next((t for t in TASKS if t[0] == task_id), None)
    if not task:
        print(f"[fortschritt] Unbekannte Aufgabe: {task_id}")
        return state
    state["done"].append(task_id)
    state["xp"] += task[2]
    state["level"] = level_for_xp(state["xp"])
    save(state)
    print(f"[fortschritt] +{task[2]} XP: {task[1]}")
    return state

def percent():
    state = load()
    total = sum(t[2] for t in TASKS)
    done = sum(t[2] for t in TASKS if t[0] in state["done"])
    return round(100 * done / total, 1) if total else 0.0

def show():
    state = load()
    xp = state["xp"]
    thr = next_threshold(xp)
    pct = percent()
    print("=" * 40)
    print(f"Level: {state['level']}   XP: {xp}/{thr}")
    print(f"Fortschritt: {pct}%")
    print(f"Erledigt: {len(state['done'])}/{len(TASKS)}")
    for tid, desc, xpval in TASKS:
        mark = "x" if tid in state["done"] else " "
        print(f"  [{mark}] {desc} (+{xpval} XP)")
    print("=" * 40)


if __name__ == "__main__":
    show()
