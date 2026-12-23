@echo off
rem Renderiza un cuadro de cada plano a 1080x1920 y calcula cuanto tarda el video completo en esta PC.
cd /d "%~dp0"
call configuracion.bat || exit /b 1
if exist ..\out\v2\medicion\medicion.json del ..\out\v2\medicion\medicion.json
for %%E in (ciudad cuarto hospital muni concejo sala) do "%BLENDER%" -b %%E.blend --python render_local.py -- --medir
pause
