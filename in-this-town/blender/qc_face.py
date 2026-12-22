import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C
cast = C.make_cast(which=('narrador',))
ch = cast['narrador']; ch.face(1, sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else 'calm')
sc = bpy.context.scene
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(50), 0, math.radians(150)); sc.collection.objects.link(sun)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.7, 0.9, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16
sc.render.resolution_x = 600; sc.render.resolution_y = 600
sc.view_settings.view_transform = 'AgX'
tgt = Vector((0, 0, 4.5)); cam.location = (0.6, 5, 4.9); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 70
sc.render.filepath = os.path.join(os.path.dirname(__file__), '..', 'out', 'qc_face.png')
bpy.ops.render.render(write_still=True)
