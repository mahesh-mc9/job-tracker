@echo off
REM Scheduled job update. Appends every run to update_log.txt.
REM Portable: resolves Python from PATH, then the py launcher, then the
REM Microsoft Store location, so it works on any machine.

cd /d "%~dp0"

set "PY="
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not defined PY (where python >nul 2>&1 && set "PY=python")
if not defined PY (where py >nul 2>&1 && set "PY=py")
if not defined PY (
  if exist "%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" (
    set "PY=%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe"
  )
)
if not defined PY (
  echo [%DATE% %TIME%] ERROR: no Python found on PATH >> update_log.txt
  exit /b 9
)

echo. >> update_log.txt
echo ================================================== >> update_log.txt
echo RUN STARTED %DATE% %TIME% >> update_log.txt
"%PY%" -X utf8 run_update.py >> update_log.txt 2>&1
set RC=%ERRORLEVEL%
echo RUN FINISHED %DATE% %TIME% (exit %RC%) >> update_log.txt
exit /b %RC%
