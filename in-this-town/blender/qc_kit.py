import bpy, sys, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
K='assets/kenney/'
items=sys.argv[sys.argv.index('--')+1].split(',')
cols=int(math.ceil(math.sqrt(len(items))))
for i,it in enumerate(items):
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=K+it+'.glb')
    for o in set(bpy.context.scene.objects)-before:
        if o.parent is None: o.location=( (i%cols)*1.8, -(i//cols)*1.8, 0)
    # etiqueta
    bpy.ops.object.text_add(location=((i%cols)*1.8-0.6, -(i//cols)*1.8-0.85, 0)); t=bpy.context.active_object; t.data.body=it.split('/')[-1]; t.scale=(0.12,)*3
sc=bpy.context.scene
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=3; sun.rotation_euler=(0.6,0,0.5); sc.collection.objects.link(sun)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.5,0.6,0.7,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cx=(cols-1)*0.9; cy=-((len(items)-1)//cols)*0.9
cam.location=(cx, cy-cols*1.6, cols*1.9); tgt=Vector((cx,cy,0)); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=8; sc.render.resolution_x=1400; sc.render.resolution_y=1000
sc.render.filepath=os.path.abspath(sys.argv[sys.argv.index('--')+2]); bpy.ops.render.render(write_still=True)
