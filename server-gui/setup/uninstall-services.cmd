@echo off
setlocal
cd /d "%~dp0.."
if not exist "service\nssm.exe" exit /b 0
"service\nssm.exe" stop SanaDesk-ID >nul 2>nul
"service\nssm.exe" remove SanaDesk-ID confirm >nul 2>nul
"service\nssm.exe" stop SanaDesk-Relay >nul 2>nul
"service\nssm.exe" remove SanaDesk-Relay confirm >nul 2>nul
exit /b 0
