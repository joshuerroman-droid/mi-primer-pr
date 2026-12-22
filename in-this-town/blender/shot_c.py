"""PLANO C - Municipalidad: Kevin pide la prueba gratuita en la computadora. HUSS = Enter.

Uso: python shot_c.py -- [--preview] [--still N] [--frames a-b] [--samples n]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector

import characters as C
import city
import rooms as R
import timeline as TL
from common import args, setup_output, key_cam

A = args()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
SH = TL.shot('C'); LEN = SH['frames']
sc.frame_start = 1; sc.frame_end = LEN
city.render_settings(samples=A['samples'])
R.interior_world((0.6, 0.65, 0.72), 0.5)
sec = lambda s: int(round(s * TL.FPS)) + 1

# ---------------- sala municipal
shell = R.room_shell(46, 36, 11.5, (0.86, 0.83, 0.72), wainscot=(0.42, 0.30, 0.20),
                     floor_mat=R.tile_floor_material((0.82, 0.80, 0.74), (0.62, 0.60, 0.55), 0.2), origin=(3, 8), front=True)
FRONT_Y = 8 - 18 + 0.15
BACK_Y = 8 + 18 - 0.15; RIGHT_X = 3 + 23 - 0.15
DESK_S, TOP = 9.0, 0.384 * 9.0
R.fur('desk', (3.3, -0.9, 0), 180, DESK_S)
mon = R.fur('computerScreen', (1.57, -3.15, TOP), 180, 8)
R.fur('computerKeyboard', (1.13, -1.45, TOP), 180, 8)
R.fur('computerMouse', (-1.75, -1.5, TOP), 180, 8)
R.fur('books', (2.9, -2.2, TOP), 200, 8)
R.fur('plantSmall2', (2.75, -3.7, TOP), 0, 8)
chair = R.fur('chairDesk', (0.92, 0.75, 0), 180, 5.5)
# pantalla con la oferta de prueba gratuita (cara frontal del monitor de Kenney)
scr = R.screen_plane(R.screen_material('muni', 1.3), (0, 0, 0), 2.84, 1.66, rot_z=0, tilt=8)
scr.parent = mon; scr.location = (1.57, 0.31, 1.45)

for x in (-9, 9):
    R.box('win_frame', (7.4, 0.2, 5.4), (x, FRONT_Y + 0.05, 6.2), R.flat_mat('wframe', (0.95, 0.95, 0.94)))
    R.box('win_glass', (6.6, 0.22, 4.6), (x, FRONT_Y + 0.06, 6.2), R.flat_mat('glass', (0.45, 0.68, 0.95), 0.1, emit=0.7))
R.box('poster', (4.2, 0.1, 5.6), (-2.6, FRONT_Y + 0.08, 6.0), R.flat_mat('poster', (0.98, 0.80, 0.22), 0.6))
R.text_sign('PREMIUM', (-2.6, FRONT_Y + 0.16, 7.6), 0.95, (0.45, 0.22, 0.02), rot=(90, 0, 180))
R.text_sign('Hazte ciudadano', (-2.6, FRONT_Y + 0.16, 6.3), 0.48, (0.30, 0.16, 0.02), rot=(90, 0, 180), font=R.FONT_R)
R.text_sign('7 días gratis', (-2.6, FRONT_Y + 0.16, 4.9), 0.62, (0.85, 0.10, 0.15), rot=(90, 0, 180))
# fondo: mostradores, sillas de espera, estantes, letrero, ventanas
sign = R.text_sign('MUNICIPALIDAD', (4, BACK_Y - 0.1, 8.6), 1.5, (0.12, 0.22, 0.42), rot=(90, 0, 0))
R.box('sign_board', (17, 0.15, 2.6), (4, BACK_Y - 0.02, 8.6), R.flat_mat('board', (0.95, 0.93, 0.86)))
sub = R.text_sign('Atención al ciudadano', (4, BACK_Y - 0.1, 7.0), 0.62, (0.25, 0.25, 0.28), rot=(90, 0, 0), font=R.FONT_R)
for x in (-12, 20):
    R.box('win_frame', (6.4, 0.2, 5.4), (x, BACK_Y - 0.05, 6.2), R.flat_mat('wframe', (0.95, 0.95, 0.94)))
    R.box('win_glass', (5.6, 0.22, 4.6), (x, BACK_Y - 0.06, 6.2), R.flat_mat('glass', (0.45, 0.68, 0.95), 0.1, emit=0.7))
for i, x in enumerate((-6, -1.6, 9.6, 14)):
    R.fur('bookcaseClosedDoors', (x, BACK_Y - 2.1, 0), 180, 8)
R.fur('pottedPlant', (17.5, BACK_Y - 1.6, 0), 0, 8)
R.fur('pottedPlant', (-9.5, BACK_Y - 1.6, 0), 0, 8)
# fila de espera a la derecha
for k in range(4):
    R.fur('chair', (RIGHT_X - 2.4, 2.4 + k * 3.2 + 0.9, 0), -90, 9)
R.fur('trashcan', (RIGHT_X - 1.5, -2.5, 0), 0, 8)
# otro escritorio con funcionario al fondo
R.fur('desk', (13.5, 12.5, 0), 180, DESK_S)
R.fur('computerScreen', (11.8, 10.4, TOP), 180, 8)
R.fur('chairDesk', (11.2, 14.0, 0), 0, 5.5)
# bandera
pole = R.box('flagpole', (0.15, 0.15, 8.5), (-15, BACK_Y - 2, 4.25), R.flat_mat('pole', (0.75, 0.62, 0.25), 0.3))
for j, col in enumerate([(0.12, 0.33, 0.70), (0.95, 0.95, 0.95), (0.12, 0.33, 0.70)]):
    R.box('flag', (0.05, 3.6, 0.8), (-15, BACK_Y - 2 + 1.9, 7.9 - j * 0.8), R.flat_mat('flag', col, 0.8))

# ---------------- personajes
kev = C.Character('kevin', C.STYLES['kevin'], hair=dict(kind='shell', color_hex='#3a2a1e', front=0.74, side=0.55, back=0.34, part=0.35, thick=0.06), hat=True, seed=5)
kev.place(0, 0, 180)
C.disable_ik(kev)
SIT = {'L L': (-88, 0, -4), 'R L': (-88, 0, 4)}
ARMS = {'Left Upper Arm': (-62, 0, -4), 'Right Upper Arm': (-62, 0, 4), 'Left Lower Arm': (-35, 0, 0), 'Right Lower Arm': (-35, 0, 0)}
kev.pose(1, **SIT, **ARMS, Head=(-8, 0, 0))
# altura del asiento: apoyar los muslos sobre el cojin de la silla (cojin a 0.357 * 5.5)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
leg = kev.o['Left Leg'].evaluated_get(dg)
minz = min((leg.matrix_world @ v.co).z for v in leg.data.vertices)
kev.root.location.z = 0.357 * 5.5 - minz + 0.05
print('KEVIN_Z', kev.root.location.z)

# tecleo: los antebrazos alternan pequenos golpes
hits = [sec(t) for t in SH['huss']]
f = 1
while f < hits[0] - 8:
    s = 1 if (f // 4) % 2 else -1
    kev.pose(f, **{'Left Lower Arm': (-35 + 5 * s, 0, 0), 'Right Lower Arm': (-35 - 5 * s, 0, 0)})
    f += 4
kev.pose(hits[0] - 8, **ARMS)
# cara: concentrado, parpadeos, sorpresa al leer "prueba gratuita", HUSS con fuerza
kev.face(1, 'focus'); kev.face(sec(0.9), 'focus_blink'); kev.face(sec(0.9) + 3, 'focus')
kev.face(sec(2.25), 'surprised'); kev.pose(sec(2.2), Head=(-8, 0, 0)); kev.pose(sec(2.45), Head=(4, 6, 0))
kev.face(sec(2.95), 'grin'); kev.pose(sec(3.05), Head=(-6, 0, 0))
for i, h in enumerate(hits):
    C.huss_press(kev, h, arm='Right', rest=ARMS['Right Upper Arm'], lower_rest=ARMS['Right Lower Arm'],
                 hit_face='press', after_face='grin')
kev.pose(LEN, Head=(-4, -8, 0))

# funcionario de fondo y vecinos esperando
clerk = C.make_npc(4); clerk.place(11.6 + 0.9, 14.2, 180); C.disable_ik(clerk)
clerk.pose(1, **SIT, **ARMS)
clerk.root.location.z = kev.root.location.z
for k, idx in enumerate((1, 3)):
    w = C.make_npc(idx); w.place(RIGHT_X - 1.3, 2.4 + k * 6.4, 90); C.disable_ik(w)
    w.pose(1, **SIT, **{'Left Upper Arm': (-20, 0, -4), 'Right Upper Arm': (-20, 0, 4)})
    w.root.location.z = 0.24 * 9 - minz + 0.03
    w.face(1, 'calm'); w.face(60 + k * 20, 'blink'); w.face(63 + k * 20, 'calm')

# ---------------- luces
R.area_light((2, 2, 11.2), 16, 2600)
R.area_light((14, 12, 11.2), 16, 1800)
R.area_light((-6, -9, 7), 6, 600, (1, 0.95, 0.88), rot=(math.radians(60), 0, math.radians(-30)))
glow = bpy.data.lights.new('screenglow', 'AREA'); glow.energy = 120; glow.size = 2.6; glow.color = (0.75, 0.85, 1.0)
g = bpy.data.objects.new('screenglow', glow); g.location = (0, -2.9, TOP + 1.5); g.rotation_euler = (math.radians(90), 0, 0)
sc.collection.objects.link(g)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 1.2
sun.rotation_euler = (math.radians(50), 0, math.radians(200)); sc.collection.objects.link(sun)

# ---------------- camara: 3/4 frontal, empuje lento + golpes de zoom en cada HUSS
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 500
CUT = hits[0] - 12
key_cam(cam, CUT, (-9.6, -7.9, 7.9), (0.6, -1.6, 4.5))
key_cam(cam, LEN, (-8.4, -6.8, 7.4), (0.6, -1.4, 4.6))
ots = bpy.data.objects.new('cam_ots', bpy.data.cameras.new('cam_ots')); sc.collection.objects.link(ots)
ots.data.lens = 33; ots.data.clip_end = 500
key_cam(ots, 1, (4.6, 5.6, 8.6), (-0.4, -3.4, 4.7))
key_cam(ots, CUT, (3.6, 3.9, 7.9), (-0.4, -3.4, 4.8))
ots.data.dof.use_dof = True; ots.data.dof.aperture_fstop = 4.0; ots.data.dof.focus_object = scr
for o in (ots,):
    for fc in C._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
m1 = sc.timeline_markers.new('ots', frame=1); m1.camera = ots
m2 = sc.timeline_markers.new('front', frame=CUT); m2.camera = cam
L0 = 36
cam.data.lens = L0; cam.data.keyframe_insert('lens', frame=CUT)
for i, h in enumerate(hits):
    cam.data.lens = L0 + 3 * i; cam.data.keyframe_insert('lens', frame=h - 1)
    cam.data.lens = L0 + 3 * i + 7; cam.data.keyframe_insert('lens', frame=h + 1)
    cam.data.lens = L0 + 3 * i + 3; cam.data.keyframe_insert('lens', frame=h + 6)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
cam.data.dof.focus_object = kev.o['Head'] if 'Head' in kev.o else None

setup_output(sc, A, 'C')
