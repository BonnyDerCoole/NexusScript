# NexusScript – 5-Minuten-Einstieg

## Minute 0–1: Datei anlegen
Erstelle `hallo.nxs`:
```
zeige "Hallo"
```

## Minute 1–2: Programm starten
```
starte "editor"
```

## Minute 2–3: Warten
```
w 1
```

## Minute 3–4: Tasten druecken
```
dr enter 2 mal
```

## Minute 4–5: Ausfuehren
```
python3 nexus.py hallo.nxs
```

## Kernbefehle (mit Kurzform)
- starte / st
- druecke / dr
- warte / w
- wiederhole / wh
- wenn / sonst
- setze / z
- nutze / nu
- zeige / zg
- beende

## Start
- Windows: Doppelklick `start.bat`
- Mac/Linux: `./start.sh`
- Demo: `python3 nexus.py`
- Fortschritt: `python3 progress.py`
- Tests: `python3 -m unittest discover -s tests`

## Paket (siebter Teil)
- Fertiges Programm: `Hausquartier/bin/NexusScript`
- Quellcode-Kopie: `Hausquartier/src/`
- Installieren: `Hausquartier/install.sh` (Linux) / `Hausquartier/install.bat` (Windows)
- Windows-.exe bauen: `Hausquartier/build_exe.bat`
- Zip: `Hausquartier.zip`

## Windows-.exe herunterladen
Die Windows-.exe wird automatisch ueber GitHub Actions gebaut:
https://github.com/BonnyDerCoole/NexusScript/actions/workflows/build-windows-exe.yml
Dort auf den neuesten Run klicken und die Datei `NexusScript-Windows` herunterladen.
