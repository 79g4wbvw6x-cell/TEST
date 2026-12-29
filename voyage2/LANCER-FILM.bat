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
echo Calcul du film en cours. Laisse le PC allume toute la nuit.
echo Tu peux fermer et relancer : il reprend ou il en etait.
"%B%" -b -P film.py
echo.
echo Termine. Regarde les videos FILM-B, FILM-C et FILM-D et envoie resultat.txt a Claude.
pause
