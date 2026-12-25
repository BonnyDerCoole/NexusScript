# -*- coding: utf-8 -*-
"""KI-Baustein fuer NexusScript.

Ohne Netz und ohne Key erklaert er, dass ein Modell fehlt, und liefert
im Trockenlauf eine Beispielantwort.
"""

import os


def has_key():
    return bool(os.environ.get("NEXUS_KI_KEY") or os.environ.get("OPENAI_API_KEY"))


def handle(text):
    """Handle a 'ki ...' show value. Returns a string answer."""
    if not has_key():
        print("[ki] Kein Modell/Key gefunden.")
        print("[ki] Hinweis: Setze NEXUS_KI_KEY oder OPENAI_API_KEY (Umgebungsvariable).")
        print("[ki] Trockenlauf-Beispielantwort: (Hier wuerde die KI antworten.)")
        if "zusammenfassen" in text.lower():
            return "Beispiel: 'Hallo Welt' kurz zusammengefasst."
        if "beschreiben" in text.lower():
            return "Beispiel: Das Bild zeigt ein Objekt."
        return "Beispielantwort (Trockenlauf)."
    return f"[ki echt] {text}"


def is_ki(text):
    return isinstance(text, str) and text.strip().lower().startswith("ki ")


if __name__ == "__main__":
    print(handle("ki text zusammenfassen Hallo Welt"))
