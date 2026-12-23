"""Interiores armados con el Furniture Kit CC0 de Kenney: municipalidad y cuarto del narrador."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import city

ROOT = city.ROOT
FONT_B = os.path.join(ROOT, 'assets', 'fuentes', 'Inter-Bold.otf')
FONT_R = os.path.join(ROOT, 'assets', 'fuentes', 'Inter-Medium.otf')
WALL_S = 8.0   # pared de Kenney: 1 x 1.29 -> 8 x 10.3


def fur(name, loc, rot=0.0, s=8.0, parent=None):
    return city.inst(city.proto('furniture/' + name, s), loc, rot, parent=parent)


def tint(coll_or_obj, mat_name, rgb, rough=None):
    """Cambia el color de un material de un prototipo de Kenney (afecta a todas sus instancias)."""
    objs = coll_or_obj.all_objects if hasattr(coll_or_obj, 'all_objects') else [coll_or_obj]
    for o in objs:
        if o.type != 'MESH':
            continue
        for m in o.data.materials:
            if m and m.name.split('.')[0] == mat_name:
                b = m.node_tree.nodes.get('Principled BSDF')
                b.inputs['Base Color'].default_value = (*rgb, 1)
                if rough is not None:
                    b.inputs['Roughness'].default_value = rough


def flat_mat(name, rgb, rough=0.7, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def box(name, size, loc, mat, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = size; o.rotation_euler.z = math.radians(rot)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    return o


def tile_floor_material(c1=(0.80, 0.78, 0.72), c2=(0.70, 0.68, 0.62), scale=0.25):
    m = bpy.data.materials.new('tiles'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ch = nt.nodes.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = 1
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    ch.inputs['Color1'].default_value = (*c1, 1); ch.inputs['Color2'].default_value = (*c2, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.35
    return m


def wall_material(rgb, wainscot=None, h=3.2):
    """Pared con zocalo/friso inferior de otro color (tipico de oficina publica)."""
    m = bpy.data.materials.new('wallpaint'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85
    if wainscot is None:
        b.inputs['Base Color'].default_value = (*rgb, 1)
        return m
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*wainscot, 1)
    e = ramp.color_ramp.elements.new(h / 100.0); e.color = (0.95, 0.95, 0.93, 1)
    e2 = ramp.color_ramp.elements.new((h + 0.25) / 100.0); e2.color = (*rgb, 1)
    rng = nt.nodes.new('ShaderNodeMapRange'); rng.inputs['From Max'].default_value = 100
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], rng.inputs['Value'])
    nt.links.new(rng.outputs['Result'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def room_shell(w, d, h, wall_rgb, wainscot=None, floor_mat=None, origin=(0, 0), front=False):
    """Caja de habitacion (piso, 3 paredes y techo) centrada en origin; la pared abierta mira a -Y."""
    ox, oy = origin
    fm = floor_mat or tile_floor_material()
    wm = wall_material(wall_rgb, wainscot)
    flo = box('floor', (w, d, 0.2), (ox, oy, -0.1), fm)
    back = box('wall_back', (w, 0.3, h), (ox, oy + d / 2, h / 2), wm)
    left = box('wall_left', (0.3, d, h), (ox - w / 2, oy, h / 2), wm)
    right = box('wall_right', (0.3, d, h), (ox + w / 2, oy, h / 2), wm)
    ceil = box('ceiling', (w, d, 0.2), (ox, oy, h + 0.1), flat_mat('ceil', (0.92, 0.92, 0.9)))
    parts = [back, left, right, flo, ceil]
    if front:
        parts.append(box('wall_front', (w, 0.3, h), (ox, oy - d / 2, h / 2), wm))
    for o in parts:
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    return dict(floor=flo, back=back, left=left, right=right, ceil=ceil, front=parts[-1] if front else None)


def screen_image(kind, path):
    """Pantalla del computador (estilo web simple, sin interfaz futurista)."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 960, 600
    im = Image.new('RGB', (W, H), (244, 246, 250)); d = ImageDraw.Draw(im)
    fb = lambda s: ImageFont.truetype(FONT_B, s)
    fr = lambda s: ImageFont.truetype(FONT_R, s)
    if kind == 'muni':
        d.rectangle([0, 0, W, 92], fill=(28, 74, 140))
        d.ellipse([22, 16, 82, 76], fill=(250, 200, 60)); d.text((52, 46), 'M', font=fb(36), fill=(28, 74, 140), anchor='mm')
        d.text((100, 46), 'Municipalidad  ·  Trámites en línea', font=fb(34), fill=(255, 255, 255), anchor='lm')
        d.text((60, 140), 'Modificar fecha de nacimiento', font=fb(44), fill=(30, 34, 44))
        d.rounded_rectangle([60, 215, W - 60, 300], 14, fill=(255, 244, 214), outline=(232, 178, 60), width=3)
        d.text((86, 257), 'Función exclusiva para ciudadanos Premium', font=fr(30), fill=(120, 80, 10), anchor='lm')
        d.text((60, 345), 'Prueba gratuita: 7 días', font=fb(40), fill=(30, 34, 44))
        d.rounded_rectangle([60, 430, 470, 530], 18, fill=(46, 164, 79))
        d.text((265, 480), 'ACTIVAR PRUEBA', font=fb(38), fill=(255, 255, 255), anchor='mm')
        d.text((510, 480), 'Se renueva automáticamente', font=fr(24), fill=(120, 124, 132), anchor='lm')
    elif kind == 'home':
        d.rectangle([0, 0, W, 80], fill=(52, 58, 72))
        d.text((40, 40), 'Mi ciudad', font=fb(34), fill=(255, 255, 255), anchor='lm')
        for i in range(4):
            y = 120 + i * 115
            d.rounded_rectangle([40, y, W - 40, y + 95], 14, fill=(255, 255, 255), outline=(220, 224, 230), width=2)
            d.rectangle([60, y + 22, 110, y + 72], fill=[(232, 122, 44), (61, 111, 182), (46, 164, 79), (201, 72, 72)][i])
            d.rounded_rectangle([140, y + 28, 520 - i * 50, y + 44], 6, fill=(200, 204, 212))
            d.rounded_rectangle([140, y + 58, 380, y + 70], 6, fill=(226, 228, 234))
    im.save(path)
    return path


def screen_material(kind, strength=1.3):
    """Pantalla como emision pura: los colores del PNG se ven tal cual, sin lavarse con las luces."""
    os.makedirs(city.TMP, exist_ok=True)
    p = screen_image(kind, os.path.join(city.TMP, f'screen_{kind}.png'))
    m = bpy.data.materials.new('screen_' + kind); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
    return m


def screen_plane(mat, center, w, h, rot_z=0.0, tilt=8.0):
    me = bpy.data.meshes.new('screen')
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    o = bpy.data.objects.new('screen', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    o.location = center; o.rotation_euler = (math.radians(-tilt), 0, math.radians(rot_z))
    o.visible_shadow = False
    return o


def text_sign(txt, loc, size, rgb=(0.15, 0.2, 0.35), rot=(90, 0, 0), extrude=0.05, font=FONT_B):
    cu = bpy.data.curves.new('sign', 'FONT'); cu.body = txt
    cu.font = bpy.data.fonts.load(font); cu.size = size; cu.extrude = extrude
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('sign', cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(a) for a in rot)
    o.data.materials.append(flat_mat('signmat', rgb, 0.4))
    return o


def area_light(loc, size, energy, color=(1, 0.97, 0.92), rot=(0, 0, 0)):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new('area', l); o.location = loc; o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def interior_world(rgb=(0.55, 0.6, 0.68), strength=0.6):
    w = bpy.data.worlds.new('int'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*rgb, 1); bg.inputs['Strength'].default_value = strength
