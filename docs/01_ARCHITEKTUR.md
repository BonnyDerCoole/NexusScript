# 01_ARCHITEKTUR.md

## Ziel
Eine einzige Kernsprache (NexusScript) hinter drei Darstellungsformen:
Text, Blöcke, Wunsch-Fluss.

## Bausteine
- **Kern** (nexus_core.py): Lexer/Parser/Interpreter + AST.
- **Wunsch-Fluss** (wish_flow.py): Satz -> Code + Blöcke + Regler.
- **Transpiler** (transpiler.py): Fremdsprache -> NexusScript.
- **Pakete** (packages.py): nutze + Auto-Install.
- **Fortschritt** (progress.py): Level, XP, Aufgaben.
- **VS Code**: Syntax, Snippets, Befehle.

## Datenfluss
Text -> Parser -> AST -> Interpreter
AST -> Blöcke -> Text
Wunsch -> Regeln -> Code -> AST -> Blöcke
Fremdsprache -> Transpiler -> NexusScript

## Grenzen
CPU/GPU/RAM, OS-Rechte, Netz/Keys für KI. Keine blockierenden Endlosschleifen ohne Pausen.
