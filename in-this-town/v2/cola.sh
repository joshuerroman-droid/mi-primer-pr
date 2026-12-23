#!/bin/bash
# Render en cola: dos procesos a la vez (en 4 nucleos rinde un 19 % mas que uno solo). Uso: PY=/ruta/python bash cola.sh [--final]
cd "$(dirname "$0")/.."; mkdir -p out/v2/log; export EGL_PLATFORM=${EGL_PLATFORM-surfaceless} EXTRA="$*"
COLA=${COLA:-"ciudad:A1,A2 muni:E1 ciudad:O2 muni:E2,F1,F2 ciudad:C1,O1 muni:G1 sala:K1,K2,N1 muni:G2,I1 sala:N2,P1 muni:J1,J2 sala:P2,P3 concejo:L1,L2 cuarto:B1 concejo:M1,M2 cuarto:D1,D2 hospital:H1,H2"}
echo "INICIO $(date +%s)" >> out/v2/log/cola.txt
echo $COLA | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'e=${1%%:*}; p=${1##*:}; $PY v2/escenas.py $e --planos $p $EXTRA > out/v2/log/${e}_${p//,/-}.log 2>&1 || echo "FALLO $1" >> out/v2/log/cola.txt' _ {}
echo "FIN $(date +%s)" >> out/v2/log/cola.txt
