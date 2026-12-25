# -*- coding: utf-8 -*-
"""NexusScript - Hauptskript & Demo.

Starten: python nexus.py
Zeigt: Starten, Warten, Tasten druecken, Wunsch-Fluss, Bloecke, Fortschritt.
"""

import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nexus_core import parse, run_source, ast_to_blocks, blocks_to_code
from wish_flow import parse_wish
from progress import complete, show as show_progress
from nexus_ki import is_ki, handle as ki_handle

DEMO_CODE = '''
# Demo: Programm starten, kurz warten, Tasten druecken
starte "editor"
w 1
dr enter 2 mal
w 0.5
dr enter 1 mal
zeige "fertig"
'''

def demo_text():
    print("\n=== WEG A: Text-Code ===")
    print(DEMO_CODE)
    run_source(DEMO_CODE, on_show=show_value,
               on_start=lambda t: print(f"[starte] {t}"),
               on_press=lambda k, c: print(f"[druecke] {k} x{c}"))
    complete("start_script")
    complete("wait_use")


def demo_wish():
    print("\n=== WEG C: Wunsch-Fluss ===")
    wish = "oeffne editor, warte 2 sekunden, druecke 3 mal enter"
    print("Wunsch:", wish)
    cmds, sliders, code, blocks = parse_wish(wish)
    print("Befehle:", cmds)
    print("Regler:", sliders)
    print("Code:\n" + code)
    print("Bloecke:")
    for b in blocks:
        print(" ", b)
    complete("wish_flow")


def demo_blocks():
    print("\n=== WEG B: Bloecke <-> Code ===")
    code = 'starte "spiel"\nw 1\ndr enter 2 mal'
    ast = parse(code)
    blocks = ast_to_blocks(ast)
    print("Bloecke:", blocks)
    print("Zurueck zu Code:")
    for line in blocks_to_code(blocks):
        print(" ", line)
    complete("blocks")


def demo_transpile():
    print("\n=== Transpiler ===")
    import transpiler
    src = "wait(1)\npress('enter', 2)\nshow('ok')"
    code = transpiler.transpile(src)
    print(code)
    complete("transpile")


def demo_progress():
    print("\n=== Fortschritt ===")
    show_progress()


def show_value(v):
    if is_ki(v):
        ans = ki_handle(v)
        print(f"[ki] {ans}")
    else:
        print(f"[zeige] {v}")

def main():
    args = sys.argv[1:]
    if args and args[0] == "--nach-blocks":
        path = args[1]
        with open(path, encoding="utf-8") as f:
            src = f.read()
        ast = parse(src)
        blocks = ast_to_blocks(ast)
        out = path.replace(".nxs", "") + ".blocks.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(blocks, f, indent=2, ensure_ascii=False)
        print(f"Bloecke gespeichert: {out}")
        return
    if args and args[0] == "--aus-blocks":
        path = args[1]
        with open(path, encoding="utf-8") as f:
            blocks = json.load(f)
        lines = blocks_to_code(blocks)
        code = "\n".join(lines)
        print("--- Code aus Bloecken ---")
        print(code)
        run_source(code, on_show=show_value,
                   on_start=lambda t: print(f"[starte] {t}"),
                   on_press=lambda k, c: print(f"[druecke] {k} x{c}"))
        return
    if len(args) > 0 and not args[0].startswith("-"):
        path = args[0]
        with open(path, encoding="utf-8") as f:
            src = f.read()
        print(f"--- Fuehre {path} aus ---")
        run_source(src, on_show=show_value,
                   on_start=lambda t: print(f"[starte] {t}"),
                   on_press=lambda k, c: print(f"[druecke] {k} x{c}"))
        return
    print("NexusScript Demo")
    demo_text()
    demo_wish()
    demo_blocks()
    demo_transpile()
    demo_progress()
    print("\nFertig. Tipp: python progress.py  |  python nexus.py")

if __name__ == "__main__":
    main()
