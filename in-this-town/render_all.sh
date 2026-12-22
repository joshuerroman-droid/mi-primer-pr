#!/bin/bash
# Renderiza los tres planos, genera el sonido y monta el MP4 final.
set -e
cd "$(dirname "$0")"
PY=${PY:-$PWD/.venv/bin/python}
export EGL_PLATFORM=surfaceless
for s in a b c; do (cd blender && $PY shot_$s.py -- --samples ${SAMPLES:-16}); done
$PY post/audio.py
$PY post/compose.py
