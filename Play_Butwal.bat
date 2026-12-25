@echo off
rem Galli: Streets of Nepal - explore 1:1 Butwal from the editor build (needs UE 5.8 + the Content folder).
rem Just want to play? Download the packaged zip from GitHub Releases instead - no engine needed.
rem Keys: WASD move, mouse look, Space jump, F get in/out of a car (also any nearby parked car/bike from
rem       the vehicle pack), C bring a car, Shift+C choose which car C brings, G horn, V fly, M/X map,
rem       driving: W/S throttle/brake-reverse, A/D steer, Space handbrake,
rem       1-9/0 teleport to places, T / Shift+T next/previous place, H help, Esc then Alt+F4 to quit.
setlocal
if "%GALLI_UE_DIR%"=="" set "GALLI_UE_DIR=C:\Program Files\Epic Games\UE_5.8"
if not exist "%GALLI_UE_DIR%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Unreal Engine 5.8 not found in "%GALLI_UE_DIR%".
  echo Set GALLI_UE_DIR to your UE_5.8 folder, e.g.  set GALLI_UE_DIR=D:\UnrealEngine\UE_5.8
  pause & exit /b 1
)
start "" "%GALLI_UE_DIR%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0GalliPoC.uproject" /Game/Butwal/L_Butwal -game -windowed -ResX=1920 -ResY=1080
