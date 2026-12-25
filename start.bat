@echo off
cd /d %~dp0
where python >nul 2>&1
if %errorlevel% equ 0 (
    python nexus.py
) else (
    where python3 >nul 2>&1
    if %errorlevel% equ 0 (
        python3 nexus.py
    ) else (
        echo FEHLER: Python nicht gefunden! Bitte Python 3.10+ installieren.
        echo Download: https://www.python.org/downloads/
    )
)
pause