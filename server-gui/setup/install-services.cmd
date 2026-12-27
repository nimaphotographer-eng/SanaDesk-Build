@echo off
setlocal
cd /d "%~dp0.."
if not exist "logs" mkdir "logs"
if not exist "service\nssm.exe" exit /b 10

for %%S in (SanaDesk-ID SanaDesk-Relay) do (
  "service\nssm.exe" stop %%S >nul 2>nul
  "service\nssm.exe" remove %%S confirm >nul 2>nul
)

call "service\run.cmd" SanaDesk-Relay
if errorlevel 1 (
  >>"logs\install-services.err" echo Failed to install or start SanaDesk-Relay.
  exit /b 21
)

call "service\run.cmd" SanaDesk-ID
if errorlevel 1 (
  >>"logs\install-services.err" echo Failed to install or start SanaDesk-ID.
  "service\nssm.exe" stop SanaDesk-Relay >nul 2>nul
  "service\nssm.exe" remove SanaDesk-Relay confirm >nul 2>nul
  exit /b 22
)
exit /b 0
