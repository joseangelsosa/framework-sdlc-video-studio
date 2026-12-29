@echo off
cd /d "%~dp0"
py -3.11 tools\install.py --system
if errorlevel 1 (
  echo Revisa el error y las instrucciones de README.md.
  exit /b 1
)
