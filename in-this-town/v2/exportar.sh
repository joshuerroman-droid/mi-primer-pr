#!/bin/bash
# Genera los seis proyectos editables (proyecto/*.blend). Uso: PY=/ruta/python bash v2/exportar.sh
cd "$(dirname "$0")/.."; export EGL_PLATFORM=${EGL_PLATFORM-surfaceless}
for e in ${*:-ciudad cuarto hospital muni concejo sala}; do ${PY:-python3} v2/escenas.py $e --final --blend proyecto/$e.blend 2>&1 | grep -aE "^BLEND|Error|Traceback"; done
