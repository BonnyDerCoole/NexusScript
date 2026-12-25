@echo off
setlocal
cd /d %~dp0
if not exist "..\nexus.py" (
    echo FEHLER: nexus.py nicht gefunden! Bitte im Repository-Root ausfuehren.
    pause
    exit /b 1
)
if not exist "..\dist\NexusScript.exe" (
    echo FEHLER: ..\dist\NexusScript.exe nicht gefunden!
    echo Bitte zuerst build_exe.bat ausfuehren, um die .exe zu erstellen.
    pause
    exit /b 1
)
set "TARGET=%USERPROFILE%\NexusScript"
if not exist "%TARGET%" mkdir "%TARGET%"
xcopy /E /I /Y "..\examples" "%TARGET%\examples" >nul 2>&1
xcopy /E /I /Y "..\docs" "%TARGET%\docs" >nul 2>&1
copy /Y "..\dist\NexusScript.exe" "%TARGET%\NexusScript.exe" >nul
copy /Y "..\block_editor.html" "%TARGET%\block_editor.html" >nul 2>&1
echo Installiert in %TARGET%
echo Starten mit: %TARGET%\NexusScript.exe
pause