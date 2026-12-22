import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import characters as C
ch = C.make_cast(which=('kevin',))['kevin']
for pb in ch.rig.pose.bones:
    for c in pb.constraints:
        if c.type == 'IK': c.influence = 0
ch.pose(1, **{'L L': (30, 0, 0), 'Left Upper Arm': (30, 0, 0), 'Right Upper Arm': (0, 0, 30), 'Right Lower Arm': (40, 0, 0), 'Head': (0, 0, 25), 'Upper Torso': (10, 0, 0)})
sc = bpy.context.scene
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (0.8, 0, 2.6); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8; sc.render.resolution_x = 900; sc.render.resolution_y = 600
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
from PIL import Image
ims = []
for i, pos in enumerate([(14, 0, 3), (0, 14, 3)]):  # lado (+X) y frente (+Y)
    cam.location = pos; tgt = Vector((0, 0, 2.7)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/tmp/claude-0/s/557636651895/scratchpad/pose{i}.png'; bpy.ops.render.render(write_still=True)
a = Image.open('/tmp/claude-0/s/557636651895/scratchpad/pose0.png'); b = Image.open('/tmp/claude-0/s/557636651895/scratchpad/pose1.png')
s = Image.new('RGB', (1800, 600)); s.paste(a, (0, 0)); s.paste(b, (900, 0)); s.save('/tmp/claude-0/s/557636651895/scratchpad/pose.png')
