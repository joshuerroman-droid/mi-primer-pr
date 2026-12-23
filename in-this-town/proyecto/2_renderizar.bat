@echo off
rem Render definitivo a 1080x1920. Se puede interrumpir y volver a abrir: sigue donde quedo.
cd /d "%~dp0"
call configuracion.bat || exit /b 1
for %%E in (ciudad cuarto hospital muni concejo sala) do "%BLENDER%" -b %%E.blend --python render_local.py -- --muestras 32
pause
