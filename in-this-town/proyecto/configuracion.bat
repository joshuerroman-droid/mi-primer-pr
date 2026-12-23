@echo off
rem Ruta de Blender 5.0. Corrigela si lo instalaste en otra carpeta.
set "BLENDER=C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"
if exist "%BLENDER%" exit /b 0
for /f "delims=" %%B in ('where blender 2^>nul') do (
  set "BLENDER=%%B"
  exit /b 0
)
echo No encontre Blender 5.0.
echo Instalalo desde https://www.blender.org/download/ o corrige la ruta en configuracion.bat
pause
exit /b 1
