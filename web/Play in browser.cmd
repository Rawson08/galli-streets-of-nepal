@echo off
cd /d "%~dp0"
echo Galli is running. Keep this window open while you play.
start "" http://127.0.0.1:8420/
node tools\serve.mjs 8420
pause
