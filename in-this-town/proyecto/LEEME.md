# Proyecto editable y render en tu PC (v0.2)

Seis proyectos de Blender, uno por escenario. Cada plano tiene su propia cámara y su marcador en la línea de tiempo, y la actuación ya está en keyframes. El número de cuadro es el mismo del video final (24 cuadros por segundo), así que el cuadro 1181 de `ciudad.blend` es el cuadro 1181 del montaje.

| Archivo | Planos | Qué pasa |
|---|---|---|
@@TABLA@@

## Antes de empezar

1. Instala **Blender 5.0** desde https://www.blender.org/download/ (los archivos se guardaron con la versión 5.0.1 y una versión anterior no los abre bien).
2. Instala **Python 3** desde https://www.python.org/downloads/ y marca «Add python.exe to PATH». Solo hace falta para el último paso.
3. Descarga el repositorio completo (botón **Code**, **Download ZIP**) y descomprímelo sin mover carpetas. Los `.blend` llevan adentro ropa, carteles y tipografías, pero las caras se leen de `assets/rigs/paintrig/face`.

## Render definitivo con la RTX 3050 (Windows)

| Paso | Doble clic en | Qué hace |
|---|---|---|
| 1 | `1_medir.bat` | Renderiza un cuadro de cada plano a 1080×1920 y te dice cuánto tardará el video completo en tu PC. También escribe el nombre de la tarjeta que está usando. |
| 2 | `2_renderizar.bat` | Renderiza los 1417 cuadros en `out/v2/final`. Si se corta, ábrelo de nuevo y sigue donde quedó. |
| 3 | `3_montar.bat` | Agrega zoom de golpe, subtítulos, color, audio y tarjeta final. Deja `out/v2/in_this_town_v0.2_1080x1920.mp4`. |

Si el paso 1 dice que la tarjeta es Intel o AMD y no «NVIDIA GeForce RTX 3050», ve a Configuración de Windows, Sistema, Pantalla, Gráficos, agrega `blender.exe` y elige «Alto rendimiento». Si Blender está en otra carpeta, corrige la ruta en `configuracion.bat`.

Para ir más rápido, cambia `--muestras 32` por `--muestras 16` en `2_renderizar.bat`. Para una prueba a mitad de tamaño agrega `--escala 50`.

## Editar

* **Cambiar un encuadre o un movimiento:** abre el `.blend`, salta al marcador del plano (por ejemplo `F1`) y mueve `camara_F1` o los huesos del personaje. Cada personaje es un rig R6 dentro de su propia colección.
* **Cambiar solo un plano:** borra sus cuadros de `out/v2/final` y vuelve a abrir `2_renderizar.bat`.
* **Cambiar carteles, tiempos o actuación desde el código:** los planos están en `v2/escenas.py`, los carteles en `v2/graficos.py` y los cortes en `v2/escaleta.py`. `v2/exportar.sh` vuelve a generar los seis `.blend`.
* **Cambiar subtítulos, colores destacados o tarjeta final:** `v2/montaje.py`. No hace falta volver a renderizar.
* **Cambiar música o volúmenes:** `v2/mezcla.py`, o usa las pistas separadas de `entregables/v0.2/audio`.
