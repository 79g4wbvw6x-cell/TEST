@echo off
cd /d "%~dp0"
set "B="
for /d %%d in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%d\blender.exe" set "B=%%d\blender.exe"
if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" if not defined B set "B=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined B (
  echo Blender n'est pas installe. Installe-le depuis blender.org puis relance ce fichier.
  pause
  exit /b
)
echo Calcul en cours. Tu peux fermer et relancer : il reprend ou il en etait.
"%B%" -b -P tout.py
echo.
echo Termine. Regarde ACCROCHE.mp4 et envoie resultat.txt a Claude.
pause
