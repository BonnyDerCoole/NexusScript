# -*- coding: utf-8 -*-
"""Wunsch-Fluss & Live-Regler (Weg C).

Erweiterte Regeln: setze farbe auf rot, zeige hallo, wiederhole 5 mal druecke enter,
oeffne rechner, usw. Live-Regler aendern wirklich Code und Blockbaum.
"""

import re
from nexus_core import parse, ast_to_blocks, blocks_to_code

RULES = [
    (re.compile(r"wiederhole\s+(\d+)\s*mal\s+(.+)", re.I), lambda m: ("repeat", int(m.group(1)), m.group(2).strip())),
    (re.compile(r"repeat\s+(\d+)\s*times\s+(.+)", re.I), lambda m: ("repeat", int(m.group(1)), m.group(2).strip())),
    (re.compile(r"oeffne\s+(\w+)", re.I), lambda m: ("start", m.group(1))),
    (re.compile(r"starte\s+(\w+)", re.I), lambda m: ("start", m.group(1))),
    (re.compile(r"open\s+(\w+)", re.I), lambda m: ("start", m.group(1))),
    (re.compile(r"warte\s+(\d+(?:\.\d+)?)\s*(?:sekunden|s)?", re.I), lambda m: ("wait", float(m.group(1)))),
    (re.compile(r"wait\s+(\d+(?:\.\d+)?)\s*(?:seconds|s)?", re.I), lambda m: ("wait", float(m.group(1)))),
    (re.compile(r"druecke\s+(\d+)\s*mal\s+(\w+)", re.I), lambda m: ("press", m.group(2), int(m.group(1)))),
    (re.compile(r"press\s+(\w+)\s+(\d+)\s*times", re.I), lambda m: ("press", m.group(1), int(m.group(2)))),
    (re.compile(r"druecke\s+(\w+)", re.I), lambda m: ("press", m.group(1), 1)),
    (re.compile(r"press\s+(\w+)", re.I), lambda m: ("press", m.group(1), 1)),
    (re.compile(r"setze\s+(\w+)\s+auf\s+(.+)", re.I), lambda m: ("set", m.group(1), m.group(2).strip())),
    (re.compile(r"setze\s+(\w+)\s*=\s*(.+)", re.I), lambda m: ("set", m.group(1), m.group(2).strip())),
    (re.compile(r"set\s+(\w+)\s*=\s*(.+)", re.I), lambda m: ("set", m.group(1), m.group(2).strip())),
    (re.compile(r"zeige\s+\"([^\"]*)\"", re.I), lambda m: ("show", m.group(1))),
    (re.compile(r"zeige\s+(.+)", re.I), lambda m: ("show", m.group(1).strip())),
    (re.compile(r"show\s+\"([^\"]*)\"", re.I), lambda m: ("show", m.group(1))),
    (re.compile(r"show\s+(.+)", re.I), lambda m: ("show", m.group(1).strip())),
]

def split_wishes(text):
    parts = re.split(r"[,;\n]|\bdann\b|\bthen\b", text, flags=re.I)
    return [p.strip() for p in parts if p.strip()]

def _parse_one(part):
    for pat, builder in RULES:
        m = pat.search(part)
        if m:
            return builder(m)
    return ("unknown", part)

def _cmd_to_lines(cmd, indent=0):
    pad = "  " * indent
    if cmd[0] == "start":
        return [f'{pad}starte "{cmd[1]}"']
    if cmd[0] == "wait":
        return [f'{pad}w {cmd[1]}']
    if cmd[0] == "press":
        return [f'{pad}dr {cmd[1]} {cmd[2]} mal']
    if cmd[0] == "show":
        v = cmd[1]
        if " " in v and not v.startswith('"'):
            return [f'{pad}zeige "{v}"']
        return [f'{pad}zeige {v}']
    if cmd[0] == "set":
        return [f'{pad}z {cmd[1]} = {cmd[2]}']
    if cmd[0] == "repeat":
        n = cmd[1]
        inner = _parse_one(cmd[2])
        lines = [f"{pad}wh {n} {{"]
        for l in _cmd_to_lines(inner, indent + 1):
            lines.append(l)
        lines.append(f"{pad}}}")
        return lines
    if cmd[0] == "unknown":
        return [f"{pad}# nicht verstanden: {cmd[1]}"]
    return [f"{pad}# nicht verstanden: {cmd}"]

def parse_wish(text):
    commands = []
    sliders = {}
    for part in split_wishes(text):
        cmd = _parse_one(part)
        commands.append(cmd)
        if cmd[0] == "wait":
            sliders["wartezeit"] = cmd[1]
        if cmd[0] == "press":
            sliders.setdefault("anzahl", cmd[2])
        if cmd[0] == "repeat":
            sliders.setdefault("anzahl", cmd[1])
        sliders.setdefault("geschwindigkeit", 1.0)
    lines = []
    for cmd in commands:
        lines.extend(_cmd_to_lines(cmd))
    code = "\n".join(lines)
    try:
        ast = parse(code, "de")
        blocks = ast_to_blocks(ast)
    except Exception:
        blocks = []
    return commands, sliders, code, blocks

def apply_sliders(code, sliders):
    if "wartezeit" in sliders:
        code = re.sub(r"\bw\s+\d+(?:\.\d+)?", f"w {sliders['wartezeit']}", code)
    if "anzahl" in sliders:
        code = re.sub(r"dr\s+(\w+)\s+\d+\s*mal", lambda m: f"dr {m.group(1)} {sliders['anzahl']} mal", code)
        code = re.sub(r"wh\s+\d+", lambda m: f"wh {sliders['anzahl']}", code)
    return code

def apply_sliders_to_blocks(blocks, sliders):
    for b in blocks:
        if b["type"] == "wait" and "wartezeit" in sliders:
            b["seconds"] = sliders["wartezeit"]
        if b["type"] == "press" and "anzahl" in sliders:
            b["count"] = sliders["anzahl"]
        if b["type"] == "repeat" and "anzahl" in sliders:
            b["count"] = sliders["anzahl"]
            apply_sliders_to_blocks(b.get("children", []), sliders)
            apply_sliders_to_blocks(b.get("else_children", []), sliders)
        else:
            apply_sliders_to_blocks(b.get("children", []), sliders)
            apply_sliders_to_blocks(b.get("else_children", []), sliders)
    return blocks


if __name__ == "__main__":
    for wish in [
        "oeffne editor, warte 2 sekunden, druecke 3 mal enter",
        "setze farbe auf rot",
        "zeige hallo",
        "wiederhole 5 mal druecke enter",
        "oeffne rechner",
    ]:
        cmds, sliders, code, blocks = parse_wish(wish)
        print("WUNSCH:", wish)
        print("CODE:\n" + code)
        print("BLOECKE:", blocks)
        print()
