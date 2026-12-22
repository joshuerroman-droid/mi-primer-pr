"""Barrio suburbano con los kits CC0 de Kenney (City Kit Suburban, City Kit Roads, Car Kit, Nature Kit).

Escala: 1 baldosa de Kenney = T unidades. El personaje R6 mide ~5.4, como en Roblox
(personaje de 5 studs y casas de 15-25 studs).
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEN = os.path.join(ROOT, 'assets/kenney')
T = 18.0          # baldosa de calle / ciudad
CAR_S = 5.0       # escala de autos
TMP = os.path.join(ROOT, 'out', '_tmp')

_protos = {}
LEAF = {'leafsGreen': (0.11, 0.42, 0.09, 1), 'leafsDark': (0.06, 0.27, 0.08, 1), 'grass': (0.16, 0.46, 0.08, 1)}


def _proto_coll():
    c = bpy.data.collections.get('_protos')
    if c is None:
        c = bpy.data.collections.new('_protos')
        bpy.context.scene.collection.children.link(c)
        bpy.context.view_layer.layer_collection.children['_protos'].exclude = True
    return c


def _palette_variant(src_png, swaps, tag):
    """Copia la paleta de Kenney intercambiando bloques de color (64x128 px)."""
    from PIL import Image
    os.makedirs(TMP, exist_ok=True)
    im = np.array(Image.open(src_png).convert('RGB'))
    out = im.copy()
    for (dx, dy), (sx, sy) in swaps:
        out[dy:dy + 128, dx:dx + 64] = im[sy:sy + 128, sx:sx + 64]
    p = os.path.join(TMP, f'pal_{tag}.png')
    Image.fromarray(out).save(p)
    return p


def proto(asset, scale=T, variant=None, swaps=None):
    """Importa un .glb una vez y lo guarda como coleccion para instanciar."""
    key = (asset, scale, variant)
    if key in _protos:
        return _protos[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(KEN, asset + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new(f'P_{asset}_{variant}')
    _proto_coll().children.link(coll)
    for o in new:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None:
            o.scale = (scale,) * 3
    if swaps:
        pal = _palette_variant(os.path.join(KEN, asset.split('/')[0], 'Textures/colormap.png'), swaps, variant)
        img = bpy.data.images.load(pal)
        for o in new:
            if o.type != 'MESH':
                continue
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials):
                m2 = m.copy(); m2.name = f'{m.name}_{variant}'
                for n in m2.node_tree.nodes:
                    if n.type == 'TEX_IMAGE':
                        n.image = img
                o.data.materials[i] = m2
    for o in new:
        if o.type == 'MESH':
            for m in o.data.materials:
                if m and m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type == 'TEX_IMAGE':
                            n.interpolation = 'Closest'
                        if n.type == 'BSDF_PRINCIPLED':
                            n.inputs['Roughness'].default_value = 0.8
                            if m.name.startswith(('leafs', 'grass')):
                                n.inputs['Base Color'].default_value = LEAF.get(m.name.split('.')[0], LEAF['leafsGreen'])
                            if m.name.startswith('woodBark'):
                                n.inputs['Base Color'].default_value = (0.36, 0.2, 0.11, 1)
    _protos[key] = coll
    return coll


def inst(coll, loc, rot_deg=0.0, scale=1.0, parent=None, name=None):
    e = bpy.data.objects.new(name or coll.name, None)
    e.instance_type = 'COLLECTION'; e.instance_collection = coll
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_deg)); e.scale = (scale,) * 3
    (parent or bpy.context.scene.collection).objects.link(e)
    return e


# Variantes de color: (destino x,y) <- (origen x,y) en la paleta de 512x512
ROOF_GREEN = [(0, 128), (64, 384)]
WALL_WHITE = (192, 256)
ROOFS = {'rojo': (192, 128), 'azul': (256, 128), 'cafe': (320, 256), 'gris': (64, 256), 'teja': (128, 384), 'verde': None}
WALLS = {'blanco': None, 'crema': (448, 256), 'celeste': (320, 128), 'durazno': (384, 256), 'amarillo': (64, 128)}


def house_variant(kind, roof, wall):
    swaps = []
    if ROOFS[roof]:
        swaps += [(dst, ROOFS[roof]) for dst in ROOF_GREEN]
    if WALLS[wall]:
        swaps += [(WALL_WHITE, WALLS[wall])]
    return proto(f'city-suburban/building-type-{kind}', T, variant=f'{kind}_{roof}_{wall}', swaps=swaps or None)


def grass_material():
    m = bpy.data.materials.new('grass'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 0.08
    noise.inputs['Detail'].default_value = 4
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.13, 0.30, 0.07, 1)
    ramp.color_ramp.elements[1].color = (0.22, 0.42, 0.11, 1)
    fine = nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 3.0
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.15
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
    nt.links.new(fine.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    return m


def ground(size=1400):
    me = bpy.data.meshes.new('ground')
    s = size / 2
    me.from_pydata([(-s, -s, -0.05), (s, -s, -0.05), (s, s, -0.05), (-s, s, -0.05)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(grass_material())
    return o


def build_neighborhood(seed=4, y_from=-4, y_to=16, cross_at=5, far_blocks=True, people_spots=None):
    """Calle principal a lo largo de Y (x=0) con una calle transversal en y=cross_at*T."""
    rng = random.Random(seed)
    root = bpy.data.collections.new('city'); bpy.context.scene.collection.children.link(root)
    road = proto('city-roads/road-straight')
    cross = proto('city-roads/road-crossroad-path')
    drive = proto('city-roads/road-driveway-single')
    lamp = proto('city-roads/light-square')
    ground()
    # calle principal
    for k in range(y_from, y_to):
        if k == cross_at:
            inst(cross, (0, k * T, 0), 0, parent=root)
        else:
            inst(drive if k % 2 == 0 else road, (0, k * T, 0), 90 if k % 2 else (90 if rng.random() < 0.5 else -90), parent=root)
    # calle transversal
    for k in list(range(-6, 0)) + list(range(1, 7)):
        inst(road, (k * T, cross_at * T, 0), 0, parent=root)
    # farolas a ambos lados
    for k in range(y_from, y_to, 2):
        if abs(k - cross_at) < 1:
            continue
        inst(lamp, (0.47 * T, k * T + 0.3 * T, 0), 180, parent=root)
        inst(lamp, (-0.47 * T, k * T - 0.3 * T, 0), 0, parent=root)
    # casas
    kinds = list('abcdefhjklnoprst')
    roofs = list(ROOFS); walls = list(WALLS)
    trees = [proto('nature/tree_oak', 11), proto('nature/tree_default', 11), proto('nature/tree_detailed', 11), proto('city-suburban/tree-small')]
    bush = proto('nature/plant_bushLarge', 9)
    hedge = proto('nature/plant_bush', 9)
    fence = proto('city-suburban/fence-1x3')
    driveway = proto('city-suburban/driveway-long')
    path = proto('city-suburban/path-long')
    cars = [proto(f'car/{c}', CAR_S) for c in ('sedan', 'suv', 'hatchback-sports', 'van', 'sedan-sports', 'taxi')]
    pitch = 1.55 * T
    for side in (-1, 1):
        y = y_from * T + 0.5 * T
        while y < y_to * T:
            if abs(y - cross_at * T) < 1.3 * T:
                y += pitch * 0.5
                continue
            kind = rng.choice(kinds)
            h = house_variant(kind, rng.choice(roofs), rng.choice(walls))
            x = side * 1.42 * T
            inst(h, (x, y, 0), -90 * side if side > 0 else 90, parent=root)
            # camino a la puerta y entrada de autos
            inst(path, (side * 0.72 * T, y, 0), 90, parent=root)
            dy = 0.5 * T * (1 if rng.random() < 0.5 else -1)
            inst(driveway, (side * 0.72 * T, y + dy, 0), 90, parent=root)
            if rng.random() < 0.55:
                inst(rng.choice(cars), (side * 0.78 * T, y + dy, 0), rng.choice((0, 180)), parent=root)
            # jardin
            if rng.random() < 0.8:
                inst(rng.choice(trees), (side * (0.66 + rng.random() * 0.12) * T, y - dy * 0.9, 0), rng.random() * 360,
                     scale=0.9 + rng.random() * 0.3, parent=root)
            for j in range(rng.randint(1, 3)):
                inst(rng.choice((bush, hedge)), (side * (0.95 + rng.random() * 0.1) * T, y + (rng.random() - 0.5) * 0.9 * T, 0),
                     rng.random() * 360, parent=root)
            # cerco entre lotes
            inst(fence, (side * 1.42 * T, y + pitch / 2, 0), 0, scale=0.95, parent=root)
            y += pitch
    # manzanas lejanas para dar profundidad (detras de las casas y al fondo)
    if far_blocks:
        for k in range(y_to, y_to + 14, 2):
            for side in (-1, 1):
                kind = rng.choice(kinds)
                inst(house_variant(kind, rng.choice(roofs), rng.choice(walls)), (side * 1.42 * T, k * T, 0),
                     -90 * side if side > 0 else 90, parent=root)
                inst(rng.choice(trees), (side * 2.4 * T, k * T + 0.7 * T, 0), rng.random() * 360, scale=1.2, parent=root)
        for k in range(y_from, y_to + 14, 2):
            for side in (-1, 1):
                inst(house_variant(rng.choice(kinds), rng.choice(roofs), rng.choice(walls)),
                     (side * 3.3 * T, k * T + (T if side > 0 else 0), 0), 90 * side, parent=root)
                if rng.random() < 0.7:
                    inst(rng.choice(trees), (side * (2.4 + rng.random()) * T, k * T + rng.random() * T, 0), rng.random() * 360,
                         scale=1.0 + rng.random() * 0.4, parent=root)
        for k in range(y_to, y_to + 14):
            inst(road, (0, k * T, 0), 90, parent=root)
        far_trees = [proto('nature/tree_pineRoundC', 13), proto('nature/tree_default', 13), proto('nature/tree_oak', 13),
                     proto('nature/tree_fat', 13), proto('nature/tree_pineTallA', 13)]
        for i in range(420):
            ang = rng.uniform(-math.pi, math.pi)
            r = rng.uniform(5.0, 16.0) * T
            px, py = math.sin(ang) * r * 0.75, 7 * T + math.cos(ang) * r
            if abs(px) < 4.2 * T and py < (y_to + 14) * T:
                continue
            inst(rng.choice(far_trees), (px, py, 0), rng.random() * 360, scale=1.0 + rng.random() * 0.8, parent=root)
        for i in range(60):
            px = rng.choice((-1, 1)) * rng.uniform(4.5, 8) * T
            py = rng.uniform(-2, 26) * T
            inst(house_variant(rng.choice(kinds), rng.choice(roofs), rng.choice(walls)), (px, py, 0), rng.choice((0, 90, 180, 270)), parent=root)
    return root


def sky(strength=1.0, sun_elev=38, sun_az=145, sun_energy=4.2):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.70, 0.82, 0.95, 1)
    ramp.color_ramp.elements[1].position = 0.2; ramp.color_ramp.elements[1].color = (0.07, 0.26, 0.82, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    # nubes suaves estilo cielo por defecto de Roblox
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 2.2
    noise.inputs['Detail'].default_value = 3; noise.inputs['Roughness'].default_value = 0.55
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 6)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    hz = nt.nodes.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 0.02; hz.inputs['From Max'].default_value = 0.12
    nt.links.new(sep.outputs['Z'], hz.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(noise.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], mul.inputs[0]); nt.links.new(hz.outputs['Result'], mul.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (1.0, 1.0, 1.0, 1)
    nt.links.new(mul.outputs['Value'], mix.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['A'])
    nt.links.new(mix.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = sun_energy; sun.data.angle = math.radians(2.5)
    sun.data.color = (1.0, 0.95, 0.87)
    sun.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_az))
    sc.collection.objects.link(sun)
    return sun


def render_settings(w=1080, h=1920, samples=16):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = samples
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = -0.35
    try:
        sc.eevee.use_shadows = True
        sc.eevee.shadow_resolution_scale = 1.0
    except Exception:
        pass
    sc.render.image_settings.file_format = 'PNG'
