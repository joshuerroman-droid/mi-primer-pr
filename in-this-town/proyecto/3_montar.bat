@echo off
rem Une los cuadros con los subtitulos y la mezcla de audio. Necesita Python 3 (python.org).
cd /d "%~dp0.."
set PY=python
where py >nul 2>nul && set PY=py
%PY% -m pip install --quiet pillow numpy imageio-ffmpeg
%PY% v2\montaje.py --final
pause
