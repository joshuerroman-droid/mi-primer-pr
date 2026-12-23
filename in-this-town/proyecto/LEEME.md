# Proyecto editable y render en tu PC (v0.2)

Seis proyectos de Blender, uno por escenario. Cada plano tiene su propia cámara y su marcador en la línea de tiempo, y la actuación ya está en keyframes. El número de cuadro es el mismo del video final (24 cuadros por segundo), así que el cuadro 1181 de `ciudad.blend` es el cuadro 1181 del montaje.

| Archivo | Planos | Qué pasa |
|---|---|---|
| `ciudad.blend` | A1 (0 a 24), A2 (25 a 59), C1 (196 a 269), O1 (1128 a 1180), O2 (1181 a 1256) | El barrio, la banca, el control de acceso y la llegada del alcalde |
| `cuarto.blend` | B1 (60 a 115), D1 (270 a 311), D2 (312 a 355) | Cuarto del narrador |
| `hospital.blend` | H1 (116 a 160), H2 (161 a 195) | Recuerdo del nacimiento |
| `muni.blend` | E1 (356 a 404), E2 (405 a 441), F1 (442 a 489), F2 (490 a 528), G1 (529 a 591), G2 (592 a 621), I1 (622 a 685), J1 (686 a 732), J2 (733 a 768) | Pasillo, sala de espera, despacho y computadora pública |
| `concejo.blend` | L1 (854 a 904), L2 (905 a 950), M1 (951 a 992), M2 (993 a 1023) | Sesión extraordinaria |
| `sala.blend` | K1 (769 a 820), K2 (821 a 853), N1 (1024 a 1076), N2 (1077 a 1127), P1 (1257 a 1304), P2 (1305 a 1374), P3 (1375 a 1416) | Sala de la casa, los nueve años y el final |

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
