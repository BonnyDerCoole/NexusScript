@echo off
setlocal
cd /d %~dp0
if not exist "bin\NexusScript.exe" (
  echo FEHLER: bin\NexusScript.exe nicht gefunden!
  echo Bitte zuerst build_exe.bat ausfuehren, um die .exe zu erstellen.
  pause
  exit /b 1
)
set "TARGET=%USERPROFILE%\NexusScript"
if not exist "%TARGET%" mkdir "%TARGET%"
xcopy /E /I /Y src "%TARGET%\src" >nul
copy /Y bin\NexusScript.exe "%TARGET%\NexusScript.exe" >nul
copy /Y start.bat "%TARGET%\start.bat" >nul
echo Installiert in %TARGET%
echo Starten mit: %TARGET%\NexusScript.exe
pause