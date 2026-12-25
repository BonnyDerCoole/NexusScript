# -*- coding: utf-8 -*-
"""Transpiler (Uebersetzer-Tool).

Version 1 translates a small subset of a Python-like source language into
NexusScript. Supported: variables (set), control flow (if/else, repeat/for),
function calls (start, press, wait, show, use), simple expressions.

Friendly German error messages include line number and a fix suggestion.
"""

import re
from nexus_core import NexusError

KEYMAP = {
    "start": "starte", "open": "starte",
    "press": "druecke", "druecke": "druecke",
    "wait": "warte", "warte": "warte",
    "repeat": "wiederhole", "for": "wiederhole",
    "if": "wenn", "wenn": "wenn",
    "else": "sonst", "sonst": "sonst",
    "set": "setze", "let": "setze", "var": "setze",
    "use": "nutze", "nutze": "nutze",
    "show": "zeige", "print": "zeige",
    "end": "beende", "stop": "beende",
}

def translate_line(line, lineno):
    s = line.strip()
    if not s or s.startswith("#"):
        return None
    m = re.match(r"for\s+\w+\s+in\s+range\((.+)\)\s*:", s)
    if m:
        return f"wiederhole {m.group(1)} {{"
    m = re.match(r"if\s+(.+):", s)
    if m:
        return f"wenn {m.group(1)} {{"
    if s == "else:" or s == "sonst:":
        return "} sonst {"
    m = re.match(r"(?:set|let|var)?\s*(\w+)\s*=\s*(.+)", s)
    if m and not s.startswith("if") and "=" in s and not s.startswith("for"):
        if "==" not in s and "!=" not in s:
            return f"setze {m.group(1)} = {m.group(2)}"
    m = re.match(r"(\w+)\((.*)\)", s)
    if m:
        fn = m.group(1).lower()
        args = m.group(2).strip()
        if fn in KEYMAP:
            kw = KEYMAP[fn]
            if kw == "druecke" and "," in args:
                parts = [a.strip() for a in args.split(",")]
                if len(parts) >= 2:
                    return f"druecke {parts[0]} {parts[1]} mal"
                return f"druecke {parts[0]}"
            if kw == "warte":
                return f"warte {args}"
            if kw == "starte":
                return f'starte {args}'
            if kw == "zeige":
                return f"zeige {args}"
            if kw == "nutze":
                return f'nutze {args}'
            return f"{kw} {args}".strip()
        raise NexusError(f"Unbekannte Funktion {fn!r}.", line=lineno,
                        hint="Erlaubt: starte, druecke, warte, wiederhole, wenn, setze, nutze, zeige.")
    low = s.lower().rstrip(":")
    if low in KEYMAP:
        return KEYMAP[low]
    if s == "}":
        return "}"
    raise NexusError(f"Zeile nicht uebersetzbar: {s!r}.", line=lineno,
                    hint="Nutze einfache Aufrufe wie starte(...), warte(...), druecke(...).")

def transpile(source, lang="de"):
    out = []
    indent_stack = [0]
    lines = source.splitlines()
    for idx, raw in enumerate(lines, start=1):
        if raw.strip() == "":
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        while indent < indent_stack[-1]:
            indent_stack.pop()
            out.append("}")
        if indent > indent_stack[-1]:
            indent_stack.append(indent)
        try:
            translated = translate_line(raw, idx)
        except NexusError as e:
            raise NexusError(e.msg, line=idx, hint=e.hint)
        if translated is None:
            continue
        depth = len(indent_stack) - 1
        out.append("  " * depth + translated)
    while len(indent_stack) > 1:
        indent_stack.pop()
        out.append("}")
    return "\n".join(out)

def run_transpiled(source, **kw):
    from nexus_core import run_source
    code = transpile(source)
    return run_source(code, **kw), code


if __name__ == "__main__":
    src = '''
for i in range(3):
    wait(1)
    press("enter", 1)
show("fertig")
'''
    code = transpile(src)
    print(code)
    run_source(code)
