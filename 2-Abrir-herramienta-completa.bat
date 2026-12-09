@echo off
rem Abre la ventana de mp3chart.py (guitarra y bajo, stems, Demucs opcional).
cd /d "%~dp0"
set "PY="
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython
%PY% -c "import numpy, scipy, tkinter" >nul 2>nul
if not errorlevel 1 goto checkffmpeg
echo Instalando numpy y scipy, solo la primera vez...
%PY% -m pip install --user numpy scipy
%PY% -c "import numpy, scipy, tkinter" >nul 2>nul
if errorlevel 1 goto pipfail
:checkffmpeg
where ffmpeg >nul 2>nul
if errorlevel 1 goto noffmpeg
%PY% "%~dp0mp3chart.py"
if errorlevel 1 pause
exit /b 0
:nopython
echo No encuentro Python.
echo Instalalo desde https://www.python.org/downloads/ y marca "Add python.exe to PATH".
echo O abre una terminal y ejecuta: winget install Python.Python.3.12
pause
exit /b 1
:pipfail
echo No pude instalar numpy y scipy, o falta tkinter.
pause
exit /b 1
:noffmpeg
echo No encuentro ffmpeg, que hace falta para leer y escribir audio.
echo Ejecuta: winget install Gyan.FFmpeg
pause
exit /b 1
