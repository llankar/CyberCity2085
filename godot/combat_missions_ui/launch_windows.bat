@echo off
setlocal
set "GODOT_CMD=%CYBERCITY_GODOT_BIN%"
if not defined GODOT_CMD set "GODOT_CMD=E:\CyberCity2085\Outils\Godot_v4.6.3\Godot_v4.6.3-stable_win64.exe"
if not exist "%GODOT_CMD%" (
    where godot.exe >nul 2>&1 || (
        echo Set CYBERCITY_GODOT_BIN to the Godot executable.
        exit /b 1
    )
    set "GODOT_CMD=godot.exe"
)
"%GODOT_CMD%" --path "%~dp0."
