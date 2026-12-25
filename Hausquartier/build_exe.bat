@echo off
setlocal
cd /d %~dp0\src
if not exist "%~dp0\..\venv\Scripts\python.exe" (
  python -m venv "%~dp0\..\venv"
)
"%~dp0\..\venv\Scripts\python.exe" -m pip install pyinstaller >nul 2>&1
"%~dp0\..\venv\Scripts\python.exe" -m PyInstaller --name NexusScript --onefile --clean --hidden-import=nexus_core --hidden-import=wish_flow --hidden-import=transpiler --hidden-import=packages --hidden-import=progress --hidden-import=nexus_ki --add-data "examples;examples" --add-data "docs;docs" --add-data "block_editor.html;." nexus.py
echo Fertig: %~dp0\src\dist\NexusScript.exe
pause