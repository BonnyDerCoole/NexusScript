# -*- coding: utf-8 -*-
"""NexusScript core: lexer, parser, interpreter, blocks.

One core language behind text, blocks and wish-flow. German is the default
language; English keywords can be enabled without changing program logic.
"""

import re
import time
import json
import os

KEYWORDS_DE = {
    "starte": "START", "st": "START",
    "druecke": "PRESS", "dr": "PRESS",
    "warte": "WAIT", "w": "WAIT",
    "wiederhole": "REPEAT", "wh": "REPEAT",
    "wenn": "IF", "sonst": "ELSE",
    "setze": "SET", "z": "SET",
    "nutze": "USE", "nu": "USE",
    "zeige": "SHOW", "zg": "SHOW",
    "beende": "END", "stoppe": "END",
    "und": "AND", "oder": "OR", "nicht": "NOT",
    "ist": "IS", "gleich": "EQ",
}

KEYWORDS_EN = {
    "start": "START", "st": "START",
    "press": "PRESS", "pr": "PRESS",
    "wait": "WAIT", "w": "WAIT",
    "repeat": "REPEAT", "wh": "REPEAT",
    "if": "IF", "else": "ELSE",
    "set": "SET", "z": "SET",
    "use": "USE", "nu": "USE",
    "show": "SHOW", "sh": "SHOW",
    "end": "END", "stop": "END",
    "and": "AND", "or": "OR", "not": "NOT",
    "is": "IS", "equals": "EQ",
}

LANGS = {"de": KEYWORDS_DE, "en": KEYWORDS_EN}

def tokenize(src, lang="de"):
    kw = LANGS.get(lang, KEYWORDS_DE)
    tokens = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
            continue
        if c == "#":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c == "=" and i + 1 < n and src[i+1] == "=":
            tokens.append(("EQ", "=="))
            i += 2
            continue
        if c in "{}(),=*":
            tokens.append((c, c))
            i += 1
            continue
        if c == '"' or c == "'":
            quote = c
            j = i + 1
            buf = []
            while j < n and src[j] != quote:
                buf.append(src[j])
                j += 1
            if j >= n:
                raise NexusError("Nicht geschlossene Zeichenkette (Quote fehlt).", line=src.count("\n", 0, i) + 1)
            tokens.append(("STR", "".join(buf)))
            i = j + 1
            continue
        if c.isdigit():
            j = i
            while j < n and (src[j].isdigit() or src[j] == "."):
                j += 1
            tokens.append(("NUM", src[i:j]))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            low = word.lower()
            if low in kw:
                tokens.append((kw[low], word))
            else:
                tokens.append(("IDENT", word))
            i = j
            continue
        raise NexusError(f"Unbekanntes Zeichen {c!r}.", line=src.count("\n", 0, i) + 1)
    tokens.append(("EOF", None))
    return tokens


class NexusError(Exception):
    def __init__(self, msg, line=None, col=None, hint=None):
        self.msg = msg
        self.line = line
        self.col = col
        self.hint = hint
        super().__init__(self.__str__())

    def __str__(self):
        parts = []
        if self.line is not None:
            parts.append(f"Zeile {self.line}")
        parts.append(self.msg)
        if self.hint:
            parts.append(f"Hinweis: {self.hint}")
        return " | ".join(parts)


def node(kind, **kw):
    d = {"kind": kind}
    d.update(kw)
    return d


class Parser:
    def __init__(self, tokens, src):
        self.tok = tokens
        self.pos = 0
        self.src = src

    def peek(self):
        return self.tok[self.pos]

    def advance(self):
        t = self.tok[self.pos]
        self.pos += 1
        return t

    def expect(self, kind):
        t = self.peek()
        if t[0] != kind:
            raise NexusError(f"Erwartet {kind}, gefunden {t[0]}.",
                            line=self.line_of(t), hint="Pruefe Klammern und Schluesselwoerter.")
        return self.advance()

    def line_of(self, tok):
        return None

    def parse(self):
        stmts = []
        while self.peek()[0] != "EOF":
            s = self.stmt()
            if s is not None:
                stmts.append(s)
        return node("program", body=stmts)

    def stmt(self):
        t = self.peek()
        kind = t[0]
        if kind == "START":
            self.advance()
            val = self.expr()
            return node("start", target=val)
        if kind == "PRESS":
            self.advance()
            val = self.expr()
            count = 1
            if self.peek()[0] == "NUM":
                count = float(self.advance()[1])
                if self.peek()[0] == "IDENT":
                    self.advance()
            return node("press", key=val, count=int(count))
        if kind == "WAIT":
            self.advance()
            val = self.expr()
            return node("wait", seconds=val)
        if kind == "REPEAT":
            self.advance()
            n = self.expr()
            self.expect("{")
            body = self.block()
            self.expect("}")
            return node("repeat", count=n, body=body)
        if kind == "IF":
            self.advance()
            cond = self.expr()
            self.expect("{")
            thenb = self.block()
            self.expect("}")
            elseb = None
            if self.peek()[0] == "ELSE":
                self.advance()
                self.expect("{")
                elseb = self.block()
                self.expect("}")
            return node("if", cond=cond, then=thenb, else_=elseb)
        if kind == "SET":
            self.advance()
            name = self.expect("IDENT")[1]
            self.expect("=")
            val = self.expr()
            return node("set", name=name, value=val)
        if kind == "USE":
            self.advance()
            val = self.expr()
            return node("use", module=val)
        if kind == "SHOW":
            self.advance()
            val = self.expr()
            return node("show", value=val)
        if kind == "END":
            self.advance()
            return node("end",)
        if kind == "{":
            self.advance()
            b = self.block()
            self.expect("}")
            return node("block", body=b)
        raise NexusError(f"Unbekannter Befehl {t[1]!r}.",
                        hint="Erlaubt: starte, druecke, warte, wiederhole, wenn, setze, nutze, zeige, beende.")

    def block(self):
        stmts = []
        while self.peek()[0] not in ("}", "EOF"):
            s = self.stmt()
            if s is not None:
                stmts.append(s)
        return stmts

    def expr(self):
        left = self.atom()
        while self.peek()[0] in ("IS", "EQ", "AND", "OR"):
            op = self.advance()[0]
            right = self.atom()
            left = node("binop", op=op, left=left, right=right)
        return left

    def atom(self):
        t = self.peek()
        if t[0] == "NUM":
            self.advance()
            try:
                v = float(t[1])
                if v.is_integer():
                    v = int(v)
            except ValueError:
                v = 0
            return node("num", value=v)
        if t[0] == "STR":
            self.advance()
            return node("str", value=t[1])
        if t[0] == "IDENT":
            self.advance()
            return node("ident", name=t[1])
        if t[0] == "(":
            self.advance()
            e = self.expr()
            self.expect(")")
            return e
        raise NexusError(f"Unerwartetes Token {t[0]}.", hint="Zahl, Text in Anfuehrungszeichen oder Name erwartet.")


class Interpreter:
    def __init__(self, env=None, lang="de", on_show=None, on_start=None, on_press=None):
        self.env = env or {}
        self.lang = lang
        self.on_show = on_show or (lambda v: print(f"[zeige] {v}"))
        self.on_start = on_start or (lambda t: print(f"[starte] {t}"))
        self.on_press = on_press or (lambda k, c: print(f"[druecke] {k} x{c}"))
        self.stopped = False

    def run(self, ast):
        self.exec_block(ast["body"])
        return self.env

    def exec_block(self, stmts):
        for s in stmts:
            if self.stopped:
                break
            self.exec(s)

    def exec(self, s):
        k = s["kind"]
        if k == "program":
            self.exec_block(s["body"])
        elif k == "start":
            self.on_start(self.eval(s["target"]))
        elif k == "press":
            self.on_press(self.eval(s["key"]), s["count"])
        elif k == "wait":
            sec = self.eval(s["seconds"])
            time.sleep(max(0, float(sec)))
        elif k == "repeat":
            n = int(self.eval(s["count"]))
            for _ in range(n):
                if self.stopped:
                    break
                self.exec_block(s["body"])
        elif k == "if":
            cond = self.eval(s["cond"])
            if cond:
                self.exec_block(s["then"])
            elif s.get("else_"):
                self.exec_block(s["else_"])
        elif k == "set":
            self.env[s["name"]] = self.eval(s["value"])
        elif k == "use":
            mod = self.eval(s["module"])
            self.env.setdefault("_modules", []).append(mod)
            print(f"[nutze] {mod}")
        elif k == "show":
            self.on_show(self.eval(s["value"]))
        elif k == "end":
            self.stopped = True
        elif k == "block":
            self.exec_block(s["body"])
        else:
            raise NexusError(f"Unbekannter Knoten {k}.")

    def eval(self, e):
        k = e["kind"]
        if k == "num":
            return e["value"]
        if k == "str":
            return e["value"]
        if k == "ident":
            name = e["name"]
            if name in self.env:
                return self.env[name]
            if name.lower() in ("wahr", "true", "ja"):
                return True
            if name.lower() in ("falsch", "false", "nein"):
                return False
            return name
        if k == "binop":
            l = self.eval(e["left"])
            r = self.eval(e["right"])
            op = e["op"]
            if op in ("IS", "EQ"):
                return l == r
            if op == "AND":
                return bool(l) and bool(r)
            if op == "OR":
                return bool(l) or bool(r)
            return l
        return None


BLOCK_TYPES = {
    "start": {"label": "starte {target}", "color": "#4CAF50"},
    "press": {"label": "druecke {key} {count} mal", "color": "#2196F3"},
    "wait": {"label": "warte {seconds} sekunden", "color": "#FF9800"},
    "repeat": {"label": "wiederhole {count} mal", "color": "#9C27B0"},
    "if": {"label": "wenn {cond} dann", "color": "#F44336"},
    "set": {"label": "setze {name} = {value}", "color": "#607D8B"},
    "use": {"label": "nutze {module}", "color": "#795548"},
    "show": {"label": "zeige {value}", "color": "#009688"},
    "end": {"label": "beende", "color": "#333333"},
}


def expr_to_text(e):
    if e is None:
        return ""
    k = e["kind"]
    if k == "num":
        return str(e["value"])
    if k == "str":
        return '"' + str(e["value"]) + '"'
    if k == "ident":
        return e["name"]
    if k == "binop":
        opmap = {"IS": "ist", "EQ": "gleich", "AND": "und", "OR": "oder"}
        op = opmap.get(e["op"], e["op"])
        return f"{expr_to_text(e['left'])} {op} {expr_to_text(e['right'])}"
    return str(e)


def ast_to_blocks(ast):
    blocks = []
    for s in ast["body"]:
        b = stmt_to_block(s)
        if b is not None:
            blocks.append(b)
    return blocks


def stmt_to_block(s):
    k = s["kind"]
    if k == "start":
        return {"type": "start", "target": s["target"].get("value", s["target"].get("name", "")), "children": []}
    if k == "press":
        return {"type": "press", "key": s["key"].get("value", s["key"].get("name", "")), "count": s["count"], "children": []}
    if k == "wait":
        return {"type": "wait", "seconds": s["seconds"].get("value", 0), "children": []}
    if k == "repeat":
        return {"type": "repeat", "count": s["count"].get("value", 1), "children": [stmt_to_block(x) for x in s["body"]]}
    if k == "if":
        return {"type": "if", "cond": expr_to_text(s["cond"]), "children": [stmt_to_block(x) for x in s["then"]],
                "else_children": [stmt_to_block(x) for x in (s.get("else_") or [])]}
    if k == "set":
        return {"type": "set", "name": s["name"], "value": s["value"].get("value", s["value"].get("name", "")), "children": []}
    if k == "use":
        return {"type": "use", "module": s["module"].get("value", ""), "children": []}
    if k == "show":
        return {"type": "show", "value": s["value"].get("value", s["value"].get("name", "")), "children": []}
    if k == "end":
        return {"type": "end", "children": []}
    return None


def blocks_to_code(blocks, indent=0):
    lines = []
    pad = "  " * indent
    for b in blocks:
        t = b["type"]
        if t == "start":
            lines.append(f'{pad}starte "{b["target"]}"')
        elif t == "press":
            lines.append(f'{pad}druecke {b["key"]} {b["count"]} mal')
        elif t == "wait":
            lines.append(f'{pad}warte {b["seconds"]}')
        elif t == "repeat":
            lines.append(f'{pad}wiederhole {b["count"]} {{')
            lines.extend(blocks_to_code(b.get("children", []), indent + 1))
            lines.append(f'{pad}}}')
        elif t == "if":
            lines.append(f'{pad}wenn {b["cond"]} {{')
            lines.extend(blocks_to_code(b.get("children", []), indent + 1))
            lines.append(f'{pad}}}')
            if b.get("else_children"):
                lines.append(f'{pad}sonst {{')
                lines.extend(blocks_to_code(b["else_children"], indent + 1))
                lines.append(f'{pad}}}')
        elif t == "set":
            lines.append(f'{pad}setze {b["name"]} = {b["value"]}')
        elif t == "use":
            lines.append(f'{pad}nutze "{b["module"]}"')
        elif t == "show":
            lines.append(f'{pad}zeige "{b["value"]}"')
        elif t == "end":
            lines.append(f'{pad}beende')
    return lines


def parse(src, lang="de"):
    toks = tokenize(src, lang)
    p = Parser(toks, src)
    return p.parse()


def run_source(src, lang="de", **kw):
    ast = parse(src, lang)
    interp = Interpreter(lang=lang, **kw)
    interp.run(ast)
    return interp
