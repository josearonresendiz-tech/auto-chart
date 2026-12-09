@echo off
rem Separador de audio con IA (Demucs) para mp3chart Studio.
set "PY="
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython
%PY% -c "import demucs" >nul 2>nul
if not errorlevel 1 goto run
%PY% -m pip install --user demucs
if errorlevel 1 goto fail
:run
%PY% "%~dp0separador.py"
pause
exit /b 0
:nopython
echo No encuentro Python.
pause
exit /b 1
:fail
echo La instalacion fallo.
pause
exit /b 1
