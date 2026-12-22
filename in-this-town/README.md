# vaGOD Studio · In This Town v0.1

Prueba técnica de 11,9 s (1080×1920, 9:16, 30 fps) de «En esta ciudad, todo funciona con suscripción».
Tres planos renderizados en Blender 5.0.1 con Eevee, personajes R6 articulados, subtítulos palabra por palabra y sonido original.

| Plano | Duración | Contenido | Texto del guion que cubre |
|---|---|---|---|
| A | 3,5 s (105 cuadros) | Vista elevada del barrio: calles, veredas, casas, faroles, árboles, autos en movimiento y 7 vecinos R6 caminando (incluye al narrador y a Kevin). Cámara de dron que desciende. | «En esta ciudad, todo funciona con suscripción.» |
| B | 3,5 s (105 cuadros) | Primer plano frontal del narrador en su cuarto, tipo cámara web. Pasa de tranquilo a sonrisa ladeada con ceja arriba en «Excepto yo» y golpea Enter en cada HUSS, con golpe de zoom. | «Excepto yo. Huss, huss, huss.» |
| C | 4,9 s (147 cuadros) | Municipalidad. Plano sobre el hombro con la pantalla «Prueba gratuita: 7 días / ACTIVAR PRUEBA» y corte a 3/4 frontal: Kevin teclea, se sorprende, sonríe y golpea Enter tres veces. | «Kevin solicitó los siete días de prueba gratuita. Huss, huss, huss.» |

El guion no se modificó. Los textos de cada plano son frases literales del guion aprobado.

El video terminado y tres cuadros representativos están en `entregables/` (`in_this_town_v0.1.mp4`, `cuadro_1_ciudad.png`, `cuadro_2_narrador_huss.png`, `cuadro_3_kevin_huss.png`).

## Estructura

```
in-this-town/
  blender/
    characters.py   rig R6 PaintRig, ropa pintada por código, pelo, gorro de cumpleaños, caras, caminata, HUSS
    city.py         barrio con kits CC0 de Kenney, cielo, luz y ajustes de render
    rooms.py        interiores (muebles Kenney), pantalla del computador, letreros, luces
    timeline.py     duración de cada plano y tiempo de cada palabra y cada HUSS (fuente única de sincronía)
    shot_a.py shot_b.py shot_c.py   un script por plano
    common.py       argumentos, cámara y salida
    qc_*.py         renders de control (alineación de personajes, cara, poses, piezas de kit)
  post/
    audio.py        efecto HUSS y música, sintetizados con numpy
    compose.py      subtítulos palabra por palabra y codificación MP4 (ffmpeg)
  assets/           kits Kenney y rigs R6 (ver licencias)
  setup.sh          instala el entorno
  render_all.sh     renderiza todo y monta el video
```

## Reproducir

```bash
./setup.sh                    # Python 3.11 + bpy 5.0.1 + numpy + pillow, librerías EGL y ffmpeg
./render_all.sh               # renders A, B y C, audio y out/in_this_town_v0.1.mp4
```

Un solo cuadro de control a media resolución:

```bash
cd blender && EGL_PLATFORM=surfaceless ../.venv/bin/python shot_b.py -- --preview --still 52 --samples 8
```

Los tiempos de cada palabra y cada HUSS están en `blender/timeline.py`. Caras, golpes de Enter, golpes de zoom, sonido y subtítulos se recalculan desde ahí, y luego se vuelve a renderizar.

Tiempo medido en una máquina de 4 núcleos sin GPU: unos 38 s por cuadro en la ciudad y entre 20 y 35 s en interiores, a 12 a 16 muestras.

## Recursos y licencias

| Recurso | Origen | Licencia | Uso |
|---|---|---|---|
| City Kit Suburban, City Kit Roads, Car Kit, Nature Kit, Furniture Kit | Kenney (kenney.nl), copiados desde el espejo público de GitHub `shorepine/kenney` (commit en `assets/kenney/SOURCE_COMMIT.txt`) | CC0 1.0 (dominio público) | Casas, calles, faroles, autos, árboles, muebles |
| PaintRig InfEdit v1.6 (rig R6 y 91 texturas de cara) | github.com/infinitypacific/PaintRig-InfEdit, commit e507d6c | El repositorio no declara licencia. El riesgo fue aceptado por el cliente. | Cuerpo R6 articulado y caras |
| Accesorio de pelo «Handle» del Dream rig | github.com/Zekiah-A/dream-roblox-blender-rig, commit d0ef530 | El repositorio no declara licencia. El riesgo fue aceptado por el cliente. Es un modelo derivado de Roblox. | Pelo del narrador y de algunos vecinos |
| Tipografía Inter | Rasmus Andersson | SIL Open Font License 1.1 | Subtítulos, pantalla y letreros |
| Ropa, pelo de Kevin y del alcalde, gorro, pantallas, letreros, cielo | Hechos por código en este proyecto | Propios | |
| Efecto HUSS y música | Sintetizados por código en `post/audio.py` | Propios | |
| Narración de A | Kokoro-82M (hexgrad, Apache 2.0) + OpenVoice v2 (MyShell, MIT), timbre tomado de B y C | Apache 2.0 y MIT | Voz del narrador en el plano A |
| Narración de B y C | Generada en Higgsfield (text2speech, variante ElevenLabs, voz «Juan») con la cuenta del cliente | Según los términos de Higgsfield y ElevenLabs para el usuario de la cuenta | Voz del narrador |

No se usaron personajes, ropa ni escenarios de los creadores de referencia.

## Registro de QC (resumen)

Cada corrección salió de mirar un render, no solo de que el render terminara sin errores.

* Personajes: la cabeza salía negra por detrás porque su UV se pisa con otras piezas. Se le puso material de piel propio. Las manchas alrededor de ojos y boca eran la sombra del plano de la cara y se quitaron. El pelo del Dream rig aparecía espejado en otro personaje por una restricción heredada, que se eliminó.
* Expresiones: varias caras se leían tristes. Se reasignaron las bocas (sonrisa ladeada para «tranquilo», boca abierta ladeada para el HUSS del narrador, en vez de dientes apretados).
* Ciudad: con AgX los árboles salían celestes y el cielo gris. Se pasó a la transformación Standard, se tiñeron las hojas de verde, se agregaron nubes, un horizonte de árboles y manzanas lejanas.
* Municipalidad: el monitor tapaba la cara de Kevin y luego mostraba la pantalla de canto. Se resolvió con dos cámaras y un corte. La pantalla salía lavada (se cambió a emisión pura) y escondía el botón (se corrigió la inclinación). Los letreros salían espejados. Los vecinos flotaban sobre sillas giradas al revés.
* HUSS: al levantar el brazo hacia adelante se tapaba la cara, así que ahora sube hacia el costado. En el sonido, el espectrograma mostró chasquidos entre tramos del filtro del golpe de aire y se reemplazó por un fundido continuo.
* Revisión final: se revisaron los cuadros de los tres HUSS de B y C (brazo arriba, golpe, zoom y cambio de cara, sin flotar ni atravesar el escritorio). Sobre el MP4 terminado, Whisper reconoce en orden todas las palabras del guion; los «huss» no los transcribe porque quedan bajo el efecto de sonido. El archivo es H.264 1080×1920 a 30 fps, dura 11,9 s y tiene un pico de −1 dB.
* Luces: dos luces de área apuntaban al revés (iluminaban la pared y no al personaje) y generaban un halo en la ventana.

## Limitaciones reales

* **Narración**: B y C se generaron con Higgsfield (motor ElevenLabs, voz preset «Juan»). La cuenta se quedó sin créditos antes de la línea A, así que A se generó gratis con Kokoro (voz em_alex) y se le aplicó el timbre de «Juan» con OpenVoice v2 (`post/vo_line_a.py`). No puedo escuchar audio, así que lo verifiqué con medidas: Whisper transcribe las tres líneas igual al guion, un clasificador de voz da masculino entre 93 % y 99,9 %, la huella de voz de A se parece a la de C (0,76) más que B y C entre sí (0,69) y las tres voces quedan a menos de 1,5 LU de diferencia. Aun así, A puede notarse algo distinta al oído. Si se recargan créditos, conviene regenerar A con la misma voz «Juan» (0,15 créditos en Higgsfield) y volver a ejecutar `post/audio.py` y `post/compose.py`, sin volver a renderizar.
* **Movimiento de labios**: es por aleteo de bocas en cada palabra (cambio de textura), no un lipsync por fonemas.
* **Animación**: hecha por fotogramas clave en código, no con captura de movimiento. Es rígida a propósito, como Roblox, pero simple: la caminata es un péndulo de piernas y brazos y el tecleo alterna antebrazos.
* **Licencias de los rigs R6**: los dos repositorios no tienen licencia declarada y el diseño R6 es de Roblox. Para un uso comercial conviene reemplazarlos por un rig propio con la misma silueta.
* **Personajes secundarios**: los vecinos usan 5 combinaciones de ropa y pelo hechas por código. El alcalde existe en el código, pero no aparece en estos tres planos porque el guion lo trae después.
* **Pantalla del computador**: en el plano C solo se lee en el plano sobre el hombro. En el plano frontal se ve el monitor por detrás.
* **Rendimiento**: sin GPU. Un render completo tarda entre 2,5 y 3 horas.
