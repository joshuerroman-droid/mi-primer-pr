"""QC: los tres personajes en fila, frente y 3/4."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C
cast = C.make_cast()
for i, (k, ch) in enumerate(cast.items()):
    ch.place((i - 1) * 3.2, 0, 0)
    ch.face(1, ['calm', 'happy', 'serious'][i])
sc = bpy.context.scene
g = bpy.data.objects.new('ground', bpy.data.meshes.new('g')); sc.collection.objects.link(g)
import bmesh; bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); bm.to_mesh(g.data)
gm = bpy.data.materials.new('gm'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.25, 0.42, 0.18, 1); g.data.materials.append(gm)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(50), 0, math.radians(150)); sc.collection.objects.link(sun)
sun.data.angle = math.radians(3)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.7, 0.9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16
sc.render.resolution_x = 1400; sc.render.resolution_y = 900
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
tgt = Vector((0, 0, 2.6))
for name, pos in [('front', (0, 13, 3.2)), ('q34', (7, 10, 4.5)), ('back', (-3, -11, 3.5))]:
    cam.location = pos; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40
    sc.render.filepath = os.path.join(os.path.dirname(__file__), '..', 'out', f'qc_lineup_{name}.png')
    bpy.ops.render.render(write_still=True)
