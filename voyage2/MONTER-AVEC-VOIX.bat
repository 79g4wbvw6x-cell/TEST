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
  echo Les images ne sont pas encore toutes calculees.
  echo Attends la fin de LANCER-FILM.bat, puis relance ce fichier.
  pause
  exit /b
)
echo Montage du film avec la voix off. Aucune image n'est recalculee.
set "SON=son-voix-B.wav"
"%B%" -b -P montage.py -- images-film 1920 FILM-VOIX-B-wayfarer.mp4 1
set "SON=son-voix-D.wav"
"%B%" -b -P montage.py -- images-film 1920 FILM-VOIX-D-escape-velocity.mp4 1
echo.
echo Termine. Regarde les videos FILM-VOIX-B et FILM-VOIX-D.
pause
