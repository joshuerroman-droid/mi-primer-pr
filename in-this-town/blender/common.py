"""Utilidades compartidas por los planos: argumentos, camara y salida de render."""
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = dict(preview=False, frames=None, out=None, samples=16, still=None, len=None)
    i = 0
    while i < len(a):
        k = a[i]
        if k == '--preview':
            out['preview'] = True
        elif k == '--frames':
            s, e = a[i + 1].split('-'); out['frames'] = (int(s), int(e)); i += 1
        elif k == '--still':
            out['still'] = int(a[i + 1]); i += 1
        elif k == '--out':
            out['out'] = a[i + 1]; i += 1
        elif k == '--samples':
            out['samples'] = int(a[i + 1]); i += 1
        elif k == '--len':
            out['len'] = int(a[i + 1]); i += 1
        i += 1
    if out['len'] is None:
        out.pop('len')
    return out


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def key_cam(cam, frame, loc, target, roll=0.0):
    cam.location = loc
    look_at(cam, target)
    cam.rotation_euler.rotate_axis('Z', roll)
    cam.keyframe_insert('location', frame=frame)
    cam.keyframe_insert('rotation_euler', frame=frame)


def setup_output(sc, A, shot):
    if A['preview']:
        sc.render.resolution_percentage = 50
    outdir = A['out'] or os.path.join(ROOT, 'out', 'frames', shot)
    os.makedirs(outdir, exist_ok=True)
    if A['still'] is not None:
        sc.frame_set(A['still'])
        sc.render.filepath = os.path.join(outdir, f'still_{A["still"]:04d}.png')
        bpy.ops.render.render(write_still=True)
        return
    if A['frames']:
        sc.frame_start, sc.frame_end = A['frames']
    sc.render.filepath = os.path.join(outdir, '')
    bpy.ops.render.render(animation=True)
