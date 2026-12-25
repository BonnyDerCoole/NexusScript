@echo off
setlocal
cd /d %~dp0..
if not exist nexus.py (
    echo ERROR: nexus.py not found in repository root
    pause
    exit /b 1
)

if not exist "%~dp0..\venv\Scripts\python.exe" (
    python -m venv "%~dp0..\venv"
)
"%~dp0..\venv\Scripts\python.exe" -m pip install pyinstaller
"%~dp0..\venv\Scripts\python.exe" -m PyInstaller --name NexusScript --onefile --clean --hidden-import=nexus_core --hidden-import=wish_flow --hidden-import=transpiler --hidden-import=packages --hidden-import=progress --hidden-import=nexus_ki --add-data "examples;examples" --add-data "docs;docs" --add-data "block_editor.html;." nexus.py
echo Fertig: %~dp0..\dist\NexusScript.exe
pause