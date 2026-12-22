"""PLANO B - Primer plano frontal del narrador (vista de camara web). «Excepto yo. Huss, huss, huss.»

Uso: python shot_b.py -- [--preview] [--still N] [--frames a-b] [--samples n]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy

import characters as C
import city
import rooms as R
import timeline as TL
from common import args, setup_output, key_cam

A = args()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
SH = TL.shot('B'); LEN = SH['frames']
sc.frame_start = 1; sc.frame_end = LEN
city.render_settings(samples=A['samples'])
R.interior_world((0.45, 0.5, 0.6), 0.45)
sec = lambda s: int(round(s * TL.FPS)) + 1

# ---------------- cuarto del narrador (la camara mira hacia +Y, el narrador mira hacia -Y)
shell = R.room_shell(30, 24, 11, (0.36, 0.52, 0.50), wainscot=None,
                     floor_mat=R.tile_floor_material((0.55, 0.38, 0.24), (0.50, 0.34, 0.21), 0.08), origin=(0, 6))
BACK_Y = 6 + 12 - 0.15
DESK_S, TOP = 9.0, 0.384 * 9.0
R.fur('desk', (3.3, -0.9, 0), 180, DESK_S)
R.fur('computerKeyboard', (0.64, -1.4, TOP), 180, 9)
R.fur('chairDesk', (0.92, 0.75, 0), 180, 5.5)
R.fur('lampSquareTable', (3.0, -3.0, TOP), 200, 8)
R.fur('speakerSmall', (-3.1, -3.3, TOP), 170, 8)
# fondo: cama, estante, ventana al atardecer, poster
R.fur('bedSingle', (12.5, BACK_Y - 0.2, 0), 180, 8)
R.fur('bookcaseOpen', (-6.5, BACK_Y - 2.0, 0), 0, 8)
R.fur('books', (-6.2, BACK_Y - 1.6, 3.9), 0, 8)
R.fur('pottedPlant', (-9.5, BACK_Y - 1.6, 0), 0, 8)
R.fur('lampSquareFloor', (8.0, BACK_Y - 1.5, 0), 0, 8)
R.box('win_frame', (6.6, 0.2, 5.0), (1.2, BACK_Y - 0.05, 6.4), R.flat_mat('wframe', (0.93, 0.92, 0.9)))
R.box('win_glass', (5.8, 0.22, 4.2), (1.2, BACK_Y - 0.06, 6.4), R.flat_mat('sky', (0.98, 0.55, 0.30), 0.1, emit=0.6))
R.box('win_bar', (0.15, 0.25, 4.2), (1.2, BACK_Y - 0.08, 6.4), R.flat_mat('wframe2', (0.93, 0.92, 0.9)))
R.box('poster', (2.6, 0.08, 3.4), (-3.6, BACK_Y - 0.05, 6.6), R.flat_mat('poster', (0.85, 0.25, 0.28), 0.6))
R.box('poster2', (2.0, 0.08, 2.6), (-3.6, BACK_Y - 0.1, 6.6), R.flat_mat('poster2', (0.98, 0.86, 0.35), 0.6))
R.fur('rugRounded', (-4, 1.5, 0.02), 0, 8)

# ---------------- narrador
nar = C.Character('narrador', C.STYLES['narrador'], hair=dict(kind='dream', color_hex='#5b3a24'), seed=3)
nar.place(0, 0, 180)
C.disable_ik(nar)
SIT = {'L L': (-88, 0, -4), 'R L': (-88, 0, 4)}
ARMS = {'Left Upper Arm': (-62, 0, -4), 'Right Upper Arm': (-62, 0, 4), 'Left Lower Arm': (-35, 0, 0), 'Right Lower Arm': (-35, 0, 0)}
nar.pose(1, **SIT, **ARMS, Head=(0, 0, 0))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
leg = nar.o['Left Leg'].evaluated_get(dg)
minz = min((leg.matrix_world @ v.co).z for v in leg.data.vertices)
nar.root.location.z = 0.357 * 5.5 - minz + 0.05

hits = [sec(t) for t in SH['huss']]
# cara y cabeza: tranquilo -> "Excepto yo" con sonrisa ladeada -> HUSS
nar.face(1, 'calm'); nar.face(sec(0.12), 'blink'); nar.face(sec(0.12) + 3, 'calm')
def talk(t0, t1, base, open_):
    f = sec(t0)
    while f < sec(t1):
        nar.face(f, open_); nar.face(f + 3, base); f += 6
talk(0.23, 0.82, 'calm', 'calm_talk')
talk(0.85, 1.18, 'smug', 'smug_talk')
nar.face(sec(1.21), 'smug')
nar.pose(1, Head=(0, 0, 0), **{'Upper Torso': (0, 0, 0)})
nar.pose(sec(0.85), Head=(0, 0, 0))
nar.pose(sec(1.05), Head=(-4, 8, 6))     # inclina la cabeza con suficiencia
nar.pose(sec(1.35), Head=(-2, 6, 4))
for i, h in enumerate(hits):
    C.huss_press(nar, h, arm='Right', rest=ARMS['Right Upper Arm'], lower_rest=ARMS['Right Lower Arm'],
                 hit_face='smug_huss', after_face='smug')
nar.pose(hits[-1] + 10, Head=(-3, 10, 6))
nar.face(LEN - 14, 'blink'); nar.face(LEN - 11, 'smug')

# ---------------- luces: ventana calida detras, brillo frio del monitor en la cara
R.area_light((1.2, BACK_Y - 1.0, 6.4), 6, 500, (1.0, 0.7, 0.45), rot=(math.radians(-90), 0, 0))
R.area_light((0, -5.2, 6.2), 4, 260, (0.78, 0.88, 1.0), rot=(math.radians(90), 0, 0))
R.area_light((-7, -6, 10.5), 8, 900, (1.0, 0.93, 0.85), rot=(math.radians(35), 0, math.radians(-40)))
R.area_light((6, 4, 10.8), 10, 700, (1.0, 0.85, 0.7))

# ---------------- camara: frontal tipo webcam, empuje lento y golpe de zoom en cada HUSS
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 300
HEAD_Z = nar.root.location.z + 5.0
key_cam(cam, 1, (0, -8.6, HEAD_Z + 0.6), (0, 0, HEAD_Z - 1.1))
key_cam(cam, hits[0] - 4, (0, -7.9, HEAD_Z + 0.8), (0, 0, HEAD_Z - 1.0))
key_cam(cam, LEN, (0.25, -7.5, HEAD_Z + 0.75), (0.1, 0, HEAD_Z - 0.95))
L0 = 40
cam.data.lens = L0; cam.data.keyframe_insert('lens', frame=1)
for i, h in enumerate(hits):
    cam.data.lens = L0 + 3 * i; cam.data.keyframe_insert('lens', frame=h - 1)
    cam.data.lens = L0 + 3 * i + 8; cam.data.keyframe_insert('lens', frame=h + 1)
    cam.data.lens = L0 + 3 * i + 3; cam.data.keyframe_insert('lens', frame=h + 6)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2; cam.data.dof.focus_object = nar.o['Head']

setup_output(sc, A, 'B')
