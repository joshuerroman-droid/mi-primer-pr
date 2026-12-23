#!/bin/bash
# Prepara el entorno de render en Linux x86_64 (probado en Ubuntu, sin GPU).
# Blender 5.0.1 se usa como modulo de Python (bpy) y Eevee renderiza con Mesa EGL sin pantalla.
set -e
cd "$(dirname "$0")"
sudo apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 ffmpeg || true
uv python install 3.11
uv venv -p 3.11 .venv
VIRTUAL_ENV=$PWD/.venv uv pip install "bpy==5.0.1" "numpy<2" pillow scipy soundfile
echo "Listo. v0.2: ver README. v0.1: ./render_all.sh"
