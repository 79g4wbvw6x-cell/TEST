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
echo Essai en cours, ne ferme pas cette fenetre...
"%B%" -b -P essai.py
echo.
echo Termine. Envoie le fichier resultat.txt a Claude.
pause
