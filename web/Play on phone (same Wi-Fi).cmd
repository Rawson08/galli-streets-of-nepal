@echo off
cd /d "%~dp0"
echo Connect your phone to the same Wi-Fi or router as this PC.
echo Then type this address into Chrome or Safari on the phone:
node tools\serve.mjs 8421 0.0.0.0
pause
