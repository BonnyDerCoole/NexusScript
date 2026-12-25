# 07 – Paketierung und Installation (siebter Teil)

## Ziel
Dieser siebte Teil macht aus dem fertigen NexusScript-Projekt ein **installierbares Programm**.
Der Benutzer soll das Programm mit einem Klick starten koennen, ohne Python einzeln zu installieren.

## Was enthalten ist
- `Hausquartier/` – ein Ordner mit dem gesamten Quellcode noch einmal (Kopie).
- `Hausquartier/bin/NexusScript` – ein fertiges, eigenstaendiges Programm (Linux).
- `Hausquartier/src/` – der komplette Quellcode (Python-Dateien, Beispiele, Tests, Docs, VS-Code-Erweiterung).
- `Hausquartier/install.sh` / `install.bat` – Installations-Skripte.
- `Hausquartier/build_exe.bat` – baut auf Windows eine `.exe` (benoetigt Python + PyInstaller).
- `Hausquartier/NexusScript.spec` – PyInstaller-Spezifikation.

## Start (fertiges Programm)
- Linux: `./Hausquartier/bin/NexusScript`
- Windows (ohne .exe): Doppelklick `start.bat` im Projektordner.
- Windows (.exe bauen): Doppelklick `Hausquartier/build_exe.bat`.

## Installation (Linux)
```
cd Hausquartier
./install.sh
```
Kopiert das Programm nach `~/.local/bin/nexuscript` und legt einen Startbefehl `nexuscript` an.

## Installation (Windows)
```
cd Hausquartier
install.bat
```
Legt einen Startbefehl in `%USERPROFILE%\NexusScript` an und verweist auf `start.bat`.

## Windows-.exe bauen
Auf einem Windows-PC mit Python 3.10+:
```
cd Hausquartier
build_exe.bat
```
Erzeugt `dist\NexusScript.exe`.

## Hinweis zu .wrt
Eine `.wrt`-Datei ist kein Standardformat fuer dieses Projekt.
Die entsprechende Rolle uebernimmt das fertige Programm `NexusScript` (Linux)
bzw. `NexusScript.exe` (Windows, nach dem Bauen).

## Quellcode-Kopie
Der gesamte Quellcode liegt noch einmal in `Hausquartier/src/`.
So kann man das Projekt von dort aus neu aufbauen oder weitergeben.

## Manuelle Pruefung
- `Hausquartier/bin/NexusScript` starten und Demo pruefen.
- Auf Windows `build_exe.bat` ausfuehren und `dist\NexusScript.exe` testen.
