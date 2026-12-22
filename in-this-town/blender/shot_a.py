"""PLANO A - Ciudad: vista elevada del barrio con vecinos caminando y autos.

Uso: python shot_a.py -- [--preview] [--frames a-b] [--out carpeta]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector

import characters as C
import city
from common import args, setup_output, look_at, key_cam

A = args()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
LEN = A.get('len', 105)
sc.frame_start = 1; sc.frame_end = LEN

city.render_settings(samples=A['samples'])
city.sky(sun_elev=40, sun_az=210)
city.build_neighborhood(seed=11, y_from=-3, y_to=16, cross_at=6)
T = city.T

# --- vecinos: (personaje, x, y_inicio, direccion, velocidad u/s)
walkers = []
nar = C.Character('narrador', C.STYLES['narrador'], hair=dict(kind='dream', color_hex='#5b3a24'), seed=3)
kev = C.Character('kevin', C.STYLES['kevin'], hair=dict(kind='shell', color_hex='#3a2a1e', front=0.74, side=0.55, back=0.34, part=0.35, thick=0.06), hat=True, seed=5)
nar.face(1, 'calm'); kev.face(1, 'happy')
walkers += [(nar, 0.40 * T, 2.4 * T, -1, 6.0, 0.0), (kev, 0.40 * T - 4.4, 2.55 * T, -1, 6.0, 1.4)]
for i, (x, y0, d, v) in enumerate([(-0.405 * T, 1.0 * T, 1, 7.0), (-0.405 * T, 4.2 * T, -1, 6.5),
                                    (0.405 * T, 8.5 * T, -1, 7.2), (-0.405 * T + 4, 9.6 * T, 1, 6.8),
                                    (2.6 * T, 6.0 * T + 6.5, -1, 7.0)]):
    npc = C.make_npc(i)
    if i == 4:  # cruza por la calle transversal
        walkers.append((npc, x, y0, d, v, 0.7, 'x'))
    else:
        walkers.append((npc, x, y0, d, v, 0.3 * i))
for w in walkers:
    ch, x, y0, d, v, ph = w[:6]
    axis = w[6] if len(w) > 6 else 'y'
    dist = v * (LEN + 10) / 30.0
    if axis == 'y':
        ch.place(x, y0, 0 if d > 0 else 180)
        ch.key_root(1, x, y0); ch.key_root(LEN + 10, x, y0 + d * dist)
    else:
        ch.place(x, y0, 90 if d < 0 else -90)
        ch.key_root(1, x, y0); ch.key_root(LEN + 10, x + d * dist, y0)
    for fc in C._fcurves(ch.root.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    C.walk_cycle(ch, 1, LEN + 10, period=16, phase=ph)

# --- autos en movimiento
car = city.inst(city.proto('car/suv', city.CAR_S), (-0.2 * T, 13 * T, 0), 180, name='car_move')
car.keyframe_insert('location', frame=1)
car.location = (-0.2 * T, 13 * T - 30 * LEN / 30.0 * 1.0, 0); car.keyframe_insert('location', frame=LEN)
car2 = city.inst(city.proto('car/sedan', city.CAR_S), (-4.5 * T, 6 * T + 4.5, 0), -90, name='car_cross')
car2.keyframe_insert('location', frame=1)
car2.location = (-4.5 * T + 26 * LEN / 30.0, 6 * T + 4.5, 0); car2.keyframe_insert('location', frame=LEN)
for o in (car, car2):
    for fc in C._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# --- camara: vista de dron que desciende lentamente hacia la calle
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 26; cam.data.clip_end = 2000
key_cam(cam, 1, (3, -1.1 * T, 44), (3, 3.5 * T, 0))
key_cam(cam, LEN, (3, -0.35 * T, 33), (3, 3.7 * T, 1))
for fc in C._fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'

setup_output(sc, A, 'A')
