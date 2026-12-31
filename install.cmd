@echo off
setlocal
set "exe=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
if not exist "%exe%" set "exe=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%exe%" (
  "%exe%" "%~dp0install.py"
) else (
  py -3 "%~dp0install.py"
)
set "rc=%errorlevel%"
pause
exit /b %rc%
