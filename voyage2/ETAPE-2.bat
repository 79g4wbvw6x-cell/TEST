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
if not exist "images-film\logo2\02699.png" (
  echo Les images du film ne sont pas encore toutes calculees.
  echo Attends la fin de LANCER-FILM.bat, puis relance ce fichier.
  pause
  exit /b
)
echo Etape 2 : les textes dans le decor, puis le teaser et le film.
echo Tu peux fermer et relancer : il reprend ou il en etait.
"%B%" -b -P textes_film.py
echo.
echo Termine. Regarde TEASER, FILM-avec-voix et FILM-sans-voix.
pause
