@echo off
rem Opcional: permite separar guitarra y bajo automaticamente. Pesa varios GB.
set "PY="
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython
echo Instalando Demucs. Puede tardar varios minutos y descargar varios GB...
%PY% -m pip install --user demucs
if errorlevel 1 goto fail
echo Listo. Abre 4-Separador-IA.bat.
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
