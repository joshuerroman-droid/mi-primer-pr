"""Personajes R6 de In This Town.

Base: rig R6 "PaintRig InfEdit" (infinitypacific/PaintRig-InfEdit), con extremidades
flexibles, IK en piernas y cara modular (ojos, cejas, boca y extras como secuencias de PNG).

La ropa no se pinta a mano sobre la plantilla UV: se proyecta desde la geometria. Cada texel
de la textura sabe a que punto 3D y a que normal del cuerpo corresponde, y una funcion de
estilo decide su color (sudadera, bolsillo canguro, cordones, costuras, puños, zapatos...).
Asi cada personaje se define con parametros y se puede rehacer en segundos.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG_BLEND = os.path.join(ROOT, 'assets/rigs/paintrig/PaintRigInfEdit.blend')
DREAM_BLEND = os.path.join(ROOT, 'assets/rigs/dream/dream.blend')
FACE_DIR = os.path.join(ROOT, 'assets/rigs/paintrig/face')
PARTS = ['Head', 'Torso', 'Left Arm', 'Right Arm', 'Left Leg', 'Right Leg']
TEX = 2048

# ---------------------------------------------------------------- expresiones
# Indices = posicion en las hojas de contacto de assets/rigs/paintrig/face (0 = vacio)
FACES = {
    'calm':      dict(eyes=3, brows=4, mouth=22, extra=0),
    'calm_talk': dict(eyes=3, brows=4, mouth=19, extra=0),
    'smug':      dict(eyes=2, brows=1, mouth=22, extra=0),
    'smug_talk': dict(eyes=2, brows=1, mouth=3, extra=0),
    'smug_huss': dict(eyes=2, brows=1, mouth=14, extra=0),
    'blink':     dict(eyes=19, brows=4, mouth=22, extra=0),
    'happy':     dict(eyes=13, brows=3, mouth=4, extra=0),
    'grin':      dict(eyes=18, brows=3, mouth=18, extra=0),
    'focus':     dict(eyes=9, brows=8, mouth=9, extra=0),
    'focus_blink': dict(eyes=19, brows=8, mouth=9, extra=0),
    'press':     dict(eyes=14, brows=8, mouth=12, extra=0),
    'surprised': dict(eyes=16, brows=9, mouth=10, extra=0),
    'serious':   dict(eyes=3, brows=2, mouth=8, extra=0),
    'serious_talk': dict(eyes=3, brows=2, mouth=21, extra=0),
    # v0.2: humor seco (miradas de lado, caras inexpresivas)
    'dead':      dict(eyes=3, brows=4, mouth=8, extra=0),
    'dead_talk': dict(eyes=3, brows=4, mouth=23, extra=0),
    'dead_blink': dict(eyes=19, brows=4, mouth=8, extra=0),
    'side_l':    dict(eyes=2, brows=4, mouth=8, extra=0),
    'side_r':    dict(eyes=10, brows=4, mouth=8, extra=0),
    'awk_l':     dict(eyes=1, brows=4, mouth=6, extra=0),
    'awk_r':     dict(eyes=4, brows=4, mouth=6, extra=0),
    'stare':     dict(eyes=16, brows=9, mouth=8, extra=0),
    'tired':     dict(eyes=9, brows=4, mouth=8, extra=0),
    'stern':     dict(eyes=3, brows=8, mouth=8, extra=0),
    'stern_talk': dict(eyes=3, brows=8, mouth=21, extra=0),
    'stern_l':   dict(eyes=2, brows=8, mouth=12, extra=0),
    'stern_r':   dict(eyes=10, brows=8, mouth=12, extra=0),
    'flat_huss': dict(eyes=14, brows=4, mouth=23, extra=0),
}


# ------------------------------------------------------------------ utilidades
def _hex(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])
    return c


def _srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _noise(shape, seed, scale):
    """Ruido suave en espacio de textura (sumando octavas de ruido escalado)."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape)
    amp = 1.0
    for s in scale:
        small = rng.random((max(2, shape[0] // s), max(2, shape[1] // s)))
        ry = np.linspace(0, small.shape[0] - 1, shape[0])
        rx = np.linspace(0, small.shape[1] - 1, shape[1])
        y0 = np.floor(ry).astype(int); x0 = np.floor(rx).astype(int)
        y1 = np.minimum(y0 + 1, small.shape[0] - 1); x1 = np.minimum(x0 + 1, small.shape[1] - 1)
        fy = (ry - y0)[:, None]; fx = (rx - x0)[None, :]
        a = small[y0][:, x0]; b = small[y0][:, x1]; c = small[y1][:, x0]; d = small[y1][:, x1]
        out += amp * (a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy)
        amp *= 0.5
    return out / out.max()


# ------------------------------------------------------------- carga del rig
def append_rig(tag):
    names = ['Rig'] + PARTS + ['Face', 'Head Attachments']
    with bpy.data.libraries.load(RIG_BLEND, link=False) as (src, dst):
        wanted = [n for n in names if n in src.objects]
        dst.objects = list(wanted)
    coll = bpy.data.collections.new('CH_' + tag)
    bpy.context.scene.collection.children.link(coll)
    objs = {}
    for name, o in zip(wanted, dst.objects):
        coll.objects.link(o)
        o.name = f'{tag}_{name}'
        objs[name] = o
    objs['_coll'] = coll
    return objs


def _bake_geometry(objs):
    """Para cada texel: posicion 3D, normal y pieza del cuerpo (en pose de reposo)."""
    S = TEX
    P = np.zeros((S, S, 3)); N = np.zeros((S, S, 3)); ID = np.full((S, S), -1, int)
    ys, xs = np.mgrid[0:S, 0:S]
    pc = np.stack([(xs + 0.5) / S, 1.0 - (ys + 0.5) / S], -1)  # centro del texel en UV
    boxes = {}
    for pid, name in enumerate(PARTS):
        o = objs[name]; me = o.data; uvl = me.uv_layers.active.data
        mw = o.matrix_world
        V = np.array([tuple(mw @ v.co) for v in me.vertices])
        boxes[name] = (V.min(0), V.max(0))
        rot = mw.to_3x3()
        for poly in me.polygons:
            n = rot @ poly.normal; n.normalize()
            li = list(poly.loop_indices); vi = list(poly.vertices)
            for k in range(1, len(li) - 1):
                tri = [0, k, k + 1]
                uv = np.array([tuple(uvl[li[t]].uv) for t in tri])
                xyz = V[[vi[t] for t in tri]]
                x0 = int(max(0, math.floor(uv[:, 0].min() * S) - 1)); x1 = int(min(S, math.ceil(uv[:, 0].max() * S) + 1))
                y0 = int(max(0, math.floor((1 - uv[:, 1].max()) * S) - 1)); y1 = int(min(S, math.ceil((1 - uv[:, 1].min()) * S) + 1))
                if x1 <= x0 or y1 <= y0:
                    continue
                q = pc[y0:y1, x0:x1]
                a, b, c = uv
                v0 = b - a; v1 = c - a; v2 = q - a
                den = v0[0] * v1[1] - v1[0] * v0[1]
                if abs(den) < 1e-12:
                    continue
                w1 = (v2[..., 0] * v1[1] - v1[0] * v2[..., 1]) / den
                w2 = (v0[0] * v2[..., 1] - v2[..., 0] * v0[1]) / den
                w0 = 1 - w1 - w2
                m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not m.any():
                    continue
                pos = w0[..., None] * xyz[0] + w1[..., None] * xyz[1] + w2[..., None] * xyz[2]
                sub_P = P[y0:y1, x0:x1]; sub_N = N[y0:y1, x0:x1]; sub_I = ID[y0:y1, x0:x1]
                sub_P[m] = pos[m]; sub_N[m] = tuple(n); sub_I[m] = pid
    # relleno de bordes (padding) para evitar costuras negras al filtrar
    for _ in range(6):
        empty = ID < 0
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            srcI = np.roll(ID, (dy, dx), (0, 1)); fill = empty & (srcI >= 0)
            ID[fill] = srcI[fill]
            P[fill] = np.roll(P, (dy, dx), (0, 1))[fill]
            N[fill] = np.roll(N, (dy, dx), (0, 1))[fill]
            empty = ID < 0
    return P, N, ID, boxes


# ------------------------------------------------------------- estilo de ropa
def paint_body(objs, style, seed=1):
    """Pinta la ropa; el resultado se guarda en out/_tmp para no recalcularlo en cada escena."""
    import hashlib, inspect
    key = hashlib.md5((repr(sorted(style.items())) + f'{seed}{TEX}' + inspect.getsource(_paint_body)).encode()).hexdigest()[:16]
    d = os.path.join(ROOT, 'out', '_tmp'); os.makedirs(d, exist_ok=True); p = os.path.join(d, f'ropa_{key}.npy')
    if os.path.exists(p):
        return np.load(p).astype(float) / 255
    img = _paint_body(objs, style, seed)
    tmp = f'{p}.{os.getpid()}.npy'; np.save(tmp, (img * 255 + 0.5).astype(np.uint8)); os.replace(tmp, p)
    return img


def _paint_body(objs, style, seed=1):
    P, N, ID, boxes = _bake_geometry(objs)
    S = TEX
    img = np.zeros((S, S, 3))
    grain = _noise((S, S), seed, (2, 6)) - 0.5
    blot = _noise((S, S), seed + 7, (40, 90)) - 0.5

    def rel(name):
        lo, hi = boxes[name]
        return (P - lo) / np.maximum(hi - lo, 1e-6), lo, hi

    skin = _hex(style['skin'])
    for pid, name in enumerate(PARTS):
        m = ID == pid
        r, lo, hi = rel(name)
        u, v, h = r[..., 0], r[..., 1], r[..., 2]   # x (lado), y (fondo), z (altura) normalizados
        n = N
        front = n[..., 1] > 0.6; back = n[..., 1] < -0.6
        top = n[..., 2] > 0.6; bottom = n[..., 2] < -0.6
        col = np.zeros((S, S, 3))
        if name == 'Head':
            col[:] = skin
        elif name == 'Torso':
            col[:] = _hex(style['top'])
            top_kind = style.get('top_kind', 'hoodie')
            xc = (P[..., 0] - (lo[0] + hi[0]) / 2) / ((hi[0] - lo[0]) / 2)  # -1..1 en ancho
            if top_kind == 'hoodie':
                dark = _hex(style['top']) * 0.78
                # bolsillo canguro
                pocket = front & (h > 0.10) & (h < 0.42) & (np.abs(xc) < 0.62 - (h - 0.10) * 0.35)
                col[pocket] = dark * 1.12
                edge = front & (h > 0.10) & (h < 0.43) & (np.abs(np.abs(xc) - (0.62 - (h - 0.10) * 0.35)) < 0.035)
                col[edge] = dark * 0.8
                col[front & (np.abs(h - 0.425) < 0.012) & (np.abs(xc) < 0.52)] = dark * 0.8
                # cuello del gorro (V redondeada) y cordones
                collar = (front | back) & (h > 0.945) & (np.abs(xc) < 0.5)
                col[collar] = dark * 0.9
                for sx in (-0.16, 0.16):
                    cord = front & (np.abs(xc - sx) < 0.025) & (h > 0.56) & (h < 0.86)
                    col[cord] = _hex(style.get('cord', '#f2f2f2'))
                    tip = front & (np.abs(xc - sx) < 0.04) & (h > 0.53) & (h < 0.57)
                    col[tip] = _hex(style.get('cord', '#f2f2f2')) * 0.7
                # capucha en la espalda
                hood = back & (h > 0.62) & (np.abs(xc) < 0.75) & (np.hypot(xc / 0.75, (h - 1.0) / 0.38) < 1.0)
                col[hood] = dark * 1.05
                hood_edge = back & (np.abs(np.hypot(xc / 0.75, (h - 1.0) / 0.38) - 1.0) < 0.05) & (h > 0.6)
                col[hood_edge] = dark * 0.8
                # elastico inferior
                col[h < 0.08] = dark * 0.92
                col[(np.abs(h - 0.08) < 0.012)] = dark * 0.75
            elif top_kind == 'suit':
                shirt = _hex('#f1f1ee'); tie = _hex(style['tie']); dark = _hex(style['top']) * 0.7
                vneck = front & (np.abs(xc) < (h - 0.45) * 0.75) & (h > 0.45)
                col[vneck] = shirt
                lap = front & (np.abs(np.abs(xc) - (h - 0.45) * 0.75) < 0.07) & (h > 0.42) & (h < 0.98)
                col[lap] = dark
                tie_m = front & (np.abs(xc) < np.where(h > 0.86, 0.07, 0.10 - (0.86 - h) * 0.05)) & (h > 0.47) & (h < 0.97)
                col[tie_m] = tie
                col[front & (np.abs(xc) < 0.085) & (np.abs(h - 0.88) < 0.035)] = tie * 0.8  # nudo
                col[front & (np.abs(xc) < 0.11) & (h > 0.45) & (h < 0.49)] = tie * 0.75  # punta
                for bz in (0.30, 0.17):
                    btn = front & (np.hypot((xc - 0.0) / 0.05, (h - bz) / 0.035) < 1)
                    col[btn] = dark * 0.6
                col[front & (np.abs(xc) < 0.008)] = dark  # cierre del saco
                pocket = front & (np.abs(np.abs(xc) - 0.6) < 0.2) & (np.abs(h - 0.22) < 0.012)
                col[pocket] = dark
                handker = front & (np.abs(xc - (-0.55)) < 0.07) & (h > 0.6) & (h < 0.63 + 0.05 * (xc + 0.62))
                col[handker] = shirt
                col[h < 0.04] = dark * 1.2
            elif top_kind == 'polo':
                dark = _hex(style['top']) * 0.8
                col[(front | back) & (h > 0.93) & (np.abs(xc) < 0.42)] = dark          # cuello
                col[front & (np.abs(xc) < 0.075) & (h > 0.66)] = dark * 1.08           # tapeta
                for bz in (0.88, 0.79, 0.70):
                    col[front & (np.hypot(xc / 0.032, (h - bz) / 0.018) < 1)] = _hex('#f4f1e6')
                stripe = (np.abs(h - 0.52) < 0.045) | (np.abs(h - 0.38) < 0.02)
                col[stripe & ~top & ~bottom] = _hex(style.get('stripe', '#f1ead8'))
                col[h < 0.05] = dark
            # costuras de hombro y laterales
            seam = (np.abs(h - 0.97) < 0.01) | ((np.abs(np.abs(xc) - 0.985) < 0.012) & ~top)
            col[seam] *= 0.8
        elif 'Arm' in name:
            col[:] = _hex(style['sleeve'])
            hand_h = 0.2
            col[h < hand_h] = skin
            if style.get('top_kind', 'hoodie') == 'hoodie':
                cuff = (h >= hand_h) & (h < hand_h + 0.08)
                col[cuff] = _hex(style['sleeve']) * 0.8
                col[(np.abs(h - (hand_h + 0.08)) < 0.008)] = _hex(style['sleeve']) * 0.65
            elif style['top_kind'] == 'polo':
                col[h < 0.62] = skin
                col[(h >= 0.62) & (h < 0.655)] = _hex(style.get('stripe', '#f1ead8'))
            else:
                cuff = (h >= hand_h) & (h < hand_h + 0.035)
                col[cuff] = _hex('#f1f1ee')
                col[(np.abs(h - 0.47) < 0.01)] = _hex(style['sleeve']) * 0.75
            col[(h > 0.96)] *= 0.9
        else:  # piernas
            col[:] = _hex(style['pants'])
            if style.get('shorts'):
                col[h < 0.52] = skin
                col[(h >= 0.52) & (h < 0.545)] = _hex(style['pants']) * 0.75
                col[(h >= 0.14) & (h < 0.25)] = _hex('#f3f3f0')                         # calcetines blancos
            shoe_h = style.get('shoe_h', 0.14)
            shoe = h < shoe_h
            col[shoe] = _hex(style['shoes'])
            col[h < 0.035] = _hex(style.get('sole', '#3a3a3a'))
            col[(np.abs(h - shoe_h) < 0.01)] = _hex(style['shoes']) * 0.7
            if style.get('laces', True):
                lace = front & (h > 0.05) & (h < shoe_h - 0.01) & (((h * 60).astype(int) % 2) == 0) & (np.abs(u - 0.5) < 0.18)
                col[lace] = _hex(style['shoes']) * 0.75
            # costura lateral / pliegue
            col[(~front & ~back & ~top & ~bottom) & (np.abs(v - 0.5) < 0.02) & (h > shoe_h)] *= 0.85
            if style.get('jeans'):
                col[front & (h > shoe_h) & (np.abs(u - 0.5) < 0.012)] *= 0.85
        # tela: grano fino + manchas suaves de tono
        is_skin = np.all(np.isclose(col, skin), -1)
        fabric = (~is_skin)[..., None]
        col = col * (1 + np.where(fabric, grain[..., None] * style.get('grain', 0.10) + blot[..., None] * 0.08,
                                  blot[..., None] * 0.04))
        img[m] = col[m]
    img = np.clip(img, 0, 1)
    return img


def _make_image(name, rgb):
    S = rgb.shape[0]
    im = bpy.data.images.new(name, S, S, alpha=False)
    rgba = np.ones((S, S, 4), np.float32)
    rgba[..., :3] = rgb[::-1]  # Blender guarda filas de abajo hacia arriba
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    return im


# ------------------------------------------------------------- materiales
def _body_material(tag, image, roughness=0.75):
    m = bpy.data.materials.new(f'{tag}_body'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = image; tex.interpolation = 'Linear'
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 0.25
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m


def _skin_material(tag, skin_hex):
    m = bpy.data.materials.new(f'{tag}_skin_mat'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*_srgb_to_lin(_hex(skin_hex)), 1)
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Specular IOR Level'].default_value = 0.3
    return m


def _face_material(objs, tag):
    face = objs['Face']
    m = face.data.materials[0].copy(); m.name = f'{tag}_face'
    face.data = face.data.copy(); face.data.materials[0] = m
    if m.node_tree.animation_data:
        for d in list(m.node_tree.animation_data.drivers):
            m.node_tree.animation_data.drivers.remove(d)
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.9
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    return m


# ------------------------------------------------------------- accesorios
def _parent_to_head(obj, rig):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = 'Head'
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def _head_box(objs):
    o = objs['Head']
    V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    return V.min(0), V.max(0)


def add_dream_hair(objs, tag, color_hex, scale=1.0, lift=0.0):
    """Pelo texturizado (accesorio del rig 'dream'), recoloreado y ajustado a la cabeza R6."""
    with bpy.data.libraries.load(DREAM_BLEND, link=False) as (src, dst):
        dst.objects = ['Handle', 'Head']
    hair, dhead = dst.objects
    objs['_coll'].objects.link(hair); objs['_coll'].objects.link(dhead)
    bpy.context.view_layer.update()
    for ob in (hair, dhead):  # el rig 'dream' no se importa: congelar su transformacion mundial
        mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
        for md in list(ob.modifiers):
            ob.modifiers.remove(md)
        for cn in list(ob.constraints):
            ob.constraints.remove(cn)
    bpy.context.view_layer.update()
    dh = np.array([tuple(dhead.matrix_world @ Vector(b)) for b in dhead.bound_box])
    hh = np.array([tuple(hair.matrix_world @ Vector(b)) for b in hair.bound_box])
    lo, hi = _head_box(objs)
    s = (hi - lo)[0] / (dh.max(0) - dh.min(0))[0] * scale
    dc = (dh.max(0) + dh.min(0)) / 2; tc = (hi + lo) / 2
    # el rig 'dream' mira a -Y; el nuestro a +Y: girar 180 grados
    M = (Matrix.Translation(Vector(tc) + Vector((0, 0, lift))) @ Matrix.Rotation(math.pi, 4, 'Z')
         @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(dc)))
    hair.matrix_world = M @ hair.matrix_world
    bpy.data.objects.remove(dhead)
    hair.name = f'{tag}_hair'
    mat = bpy.data.materials.new(f'{tag}_hair_mat'); mat.use_nodes = True
    hair.data = hair.data.copy(); hair.data.materials.clear(); hair.data.materials.append(mat)
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(os.path.join(ROOT, 'assets/rigs/dream/textures/Dreamsrealrobloxuser1Tex.png'), check_existing=True)
    # tinte: luminancia de la textura original x color nuevo (conserva mechones y sombras)
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c = _srgb_to_lin(_hex(color_hex))
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (*(c * 0.25), 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*(c * 1.25), 1)
    nt.links.new(tex.outputs['Color'], bw.inputs['Color'])
    nt.links.new(bw.outputs['Val'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.55
    for o in hair.children:
        bpy.data.objects.remove(o)
    _parent_to_head(hair, objs['Rig'])
    return hair


def add_shell_hair(objs, tag, color_hex, front=0.70, side=0.45, back=0.28, thick=0.07, part=0.25):
    """Pelo corto peinado (tipo accesorio clasico): casquete derivado de la malla de la cabeza."""
    head = objs['Head']
    me = head.data.copy()
    obj = bpy.data.objects.new(f'{tag}_hair', me)
    objs['_coll'].objects.link(obj)
    obj.matrix_world = head.matrix_world.copy()
    obj.modifiers.clear() if hasattr(obj, 'modifiers') else None
    for vg in list(obj.vertex_groups):
        obj.vertex_groups.remove(vg)
    lo, hi = _head_box(objs)
    c = (lo + hi) / 2; ext = (hi - lo) / 2
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    mw = obj.matrix_world; mwi = mw.inverted()
    kill = []
    for f in bm.faces:
        p = np.array(tuple(mw @ f.calc_center_median()))
        d = (p - c) / ext
        ang = math.atan2(d[0], d[1])  # 0 = frente (+Y)
        a = abs(ang) / math.pi        # 0 frente .. 1 nuca
        cut = front + (side - front) * min(1, a * 2) if a < 0.5 else side + (back - side) * (a - 0.5) * 2
        # flequillo ladeado hacia un lado
        if a < 0.3:
            cut -= part * 0.25 * (1 - a / 0.3) * (0.5 + 0.5 * math.tanh(d[0] * 4))
        if (d[2] + 1) / 2 < cut:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    for v in bm.verts:
        wp = mw @ v.co
        nrm = (wp - Vector(tuple(c)))
        nrm = Vector((nrm.x / ext[0], nrm.y / ext[1], nrm.z / ext[2])).normalized()
        v.co = mwi @ (wp + Vector((nrm.x * ext[0], nrm.y * ext[1], nrm.z * ext[2])) * 0.045)
    bm.to_mesh(me); bm.free()
    sol = obj.modifiers.new('solid', 'SOLIDIFY'); sol.thickness = thick; sol.offset = 1; sol.use_even_offset = True
    sub = obj.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    for p in me.polygons:
        p.use_smooth = True
    mat = bpy.data.materials.new(f'{tag}_hair_mat'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 18
    wave.inputs['Distortion'].default_value = 3; wave.wave_profile = 'SAW'
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    col = _srgb_to_lin(_hex(color_hex))
    ramp.color_ramp.elements[0].color = (*(col * 0.7), 1)
    ramp.color_ramp.elements[1].color = (*(col * 1.15), 1)
    nt.links.new(tc.outputs['Object'], wave.inputs['Vector'])
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.45
    me.materials.clear(); me.materials.append(mat)
    _parent_to_head(obj, objs['Rig'])
    return obj


def add_party_hat(objs, tag, colors=('#e94e77', '#ffd23f', '#3bb3e8'), tilt=0.22):
    lo, hi = _head_box(objs)
    top = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]))
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.36, radius2=0.012, depth=0.86,
                                    location=top + Vector((0.12, -0.04, 0.38)))
    hat = bpy.context.active_object; hat.name = f'{tag}_hat'
    for c in hat.users_collection:
        c.objects.unlink(hat)
    objs['_coll'].objects.link(hat)
    hat.rotation_euler = (tilt * 0.4, -tilt, 0)
    bev = hat.modifiers.new('sub', 'SUBSURF'); bev.levels = 1; bev.render_levels = 2
    for p in hat.data.polygons:
        p.use_smooth = True
    mat = bpy.data.materials.new(f'{tag}_hat_mat'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'ARCTAN2'
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 1.6; add.inputs[2].default_value = 0
    mod = nt.nodes.new('ShaderNodeMath'); mod.operation = 'FRACT'
    zz = nt.nodes.new('ShaderNodeMath'); zz.operation = 'MULTIPLY_ADD'; zz.inputs[1].default_value = 1.8; zz.inputs[2].default_value = 0
    sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'ADD'
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (*_srgb_to_lin(_hex(colors[0])), 1)
    els[1].position = 0.34; els[1].color = (*_srgb_to_lin(_hex(colors[1])), 1)
    e = els.new(0.67); e.color = (*_srgb_to_lin(_hex(colors[2])), 1)
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['X'], mth.inputs[0]); nt.links.new(sep.outputs['Y'], mth.inputs[1])
    nt.links.new(mth.outputs['Value'], add.inputs[0])
    nt.links.new(sep.outputs['Z'], zz.inputs[0])
    nt.links.new(add.outputs['Value'], sm.inputs[0]); nt.links.new(zz.outputs['Value'], sm.inputs[1])
    nt.links.new(sm.outputs['Value'], mod.inputs[0])
    nt.links.new(mod.outputs['Value'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.4
    hat.data.materials.append(mat)
    # pompon
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.1, location=(0, 0, 0.45))
    pom = bpy.context.active_object; pom.name = f'{tag}_pompom'
    for c in pom.users_collection:
        c.objects.unlink(pom)
    objs['_coll'].objects.link(pom)
    pom.parent = hat
    pm = bpy.data.materials.new(f'{tag}_pom'); pm.use_nodes = True
    pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1)
    pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    pom.data.materials.append(pm)
    for p in pom.data.polygons:
        p.use_smooth = True
    bpy.context.view_layer.update()
    _parent_to_head(hat, objs['Rig'])
    return hat


# ------------------------------------------------------------- personaje
class Character:
    def __init__(self, tag, style, hair=None, hat=False, seed=1):
        self.tag = tag
        self.o = append_rig(tag)
        self.rig = self.o['Rig']
        bpy.context.view_layer.update()
        rgb = paint_body(self.o, style, seed)
        img = _make_image(f'{tag}_skin', rgb)
        mat = _body_material(tag, img)
        skin_mat = _skin_material(tag, style['skin'])
        for p in PARTS:
            ob = self.o[p]
            ob.data = ob.data.copy()
            ob.data.materials.clear(); ob.data.materials.append(skin_mat if p == 'Head' else mat)
        self.o['Face'].visible_shadow = False
        self.face_mat = _face_material(self.o, tag)
        self.face_nodes = {}
        for n in self.face_mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                path = n.image.filepath
                key = 'eyes' if 'eye0' in path else 'mouth' if 'mouth' in path else 'brows' if 'eyebrow' in path else 'extra'
                self.face_nodes[key] = n
        if hair:
            kind = hair.pop('kind')
            (add_dream_hair if kind == 'dream' else add_shell_hair)(self.o, tag, **hair)
        if hat:
            add_party_hat(self.o, tag)
        # raiz: los pies quedan en z=0, mirando a +Y con yaw 0
        self.root = bpy.data.objects.new(f'{tag}_root', None)
        self.o['_coll'].objects.link(self.root)
        bpy.context.view_layer.update()
        feet = min((self.o[p].matrix_world @ Vector(b)).z for p in ('Left Leg', 'Right Leg') for b in self.o[p].bound_box)
        self.rig.parent = self.root
        self.rig.matrix_parent_inverse = Matrix.Translation((0, 0, -feet))
        for ob in self.o['_coll'].objects:
            if ob.type == 'MESH':
                ob.visible_shadow = ob is not self.o['Face']

    # -- transformaciones
    def place(self, x, y, yaw_deg=0.0, z=0.0):
        self.root.location = (x, y, z)
        self.root.rotation_euler = (0, 0, math.radians(yaw_deg))

    def key_root(self, frame, x=None, y=None, yaw=None):
        if x is not None:
            self.root.location.x = x; self.root.location.y = y
            self.root.keyframe_insert('location', frame=frame)
        if yaw is not None:
            self.root.rotation_euler.z = math.radians(yaw)
            self.root.keyframe_insert('rotation_euler', frame=frame)

    def pose(self, frame, **bones):
        """bones: nombre -> (rx, ry, rz) en grados (euler XYZ local del hueso)."""
        for b, rot in bones.items():
            pb = self.rig.pose.bones[b]
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = tuple(math.radians(a) for a in rot)
            pb.keyframe_insert('rotation_euler', frame=frame)

    def move_bone(self, frame, bone, loc):
        pb = self.rig.pose.bones[bone]
        pb.location = loc
        pb.keyframe_insert('location', frame=frame)

    def face(self, frame, expr):
        f = FACES[expr] if isinstance(expr, str) else expr
        for key, node in self.face_nodes.items():
            node.image_user.frame_offset = f.get(key, 0)
            node.image_user.keyframe_insert('frame_offset', frame=frame)
            fc = self.face_mat.node_tree.animation_data.action
        # interpolacion constante (cambios de cara instantaneos)
        for fc in _fcurves(self.face_mat.node_tree.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def _fcurves(action):
    if action is None:
        return []
    if hasattr(action, 'fcurves') and len(getattr(action, 'fcurves', [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, 'layers', []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def constant_interp(obj_or_tree):
    ad = obj_or_tree.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


STYLES = {
    'narrador': dict(skin='#e9b98f', top='#2f5a3c', sleeve='#2f5a3c', cord='#e8e4da',
                     pants='#2b3a55', shoes='#ecebe6', sole='#4a4a4a', jeans=True),
    'kevin': dict(skin='#f0c49b', top='#e87a2c', sleeve='#e87a2c', cord='#fff4e0',
                  pants='#5d6168', shoes='#d9433a', sole='#f2f2f2'),
    'alcalde': dict(skin='#e5b48c', top='#23262f', sleeve='#23262f', top_kind='suit', tie='#9c1f2e',
                    pants='#23262f', shoes='#121212', sole='#121212', laces=False, shoe_h=0.11, grain=0.05),
}


STYLES['alcalde_casual'] = dict(skin='#e5b48c', top='#5f8fa8', sleeve='#5f8fa8', top_kind='polo', stripe='#f1ead8',
                                pants='#b89f74', shoes='#5a3d28', sole='#3a2a1e', shorts=True, laces=False, shoe_h=0.10, grain=0.08)
STYLES['doctor'] = dict(skin='#c98d63', top='#e9edee', sleeve='#e9edee', top_kind='suit', tie='#3f8f8a',
                        pants='#3f8f8a', shoes='#f0f0f0', sole='#dddddd', laces=False, shoe_h=0.11, grain=0.05)
STYLES['mama'] = dict(skin='#f0c49b', top='#d98aa5', sleeve='#d98aa5', pants='#f0e6ea', shoes='#d98aa5', top_kind='hoodie', cord='#ffffff')
_SUITS = [('#f1c7a0', '#3b3f58', '#3a7a4a'), ('#c98d63', '#5a4632', '#b98a2c'), ('#8d5a3c', '#30343c', '#7a4aa0'), ('#f3d2b3', '#6a6e76', '#2f5a9c')]
HAIRS = {'alcalde': dict(kind='shell', color_hex='#a9a9a6', front=0.78, side=0.5, back=0.3, part=0.6, thick=0.06)}


def make_concejal(i):
    sk, top, tie = _SUITS[i % 4]
    st = dict(skin=sk, top=top, sleeve=top, top_kind='suit', tie=tie, pants=top, shoes='#121212', sole='#121212', laces=False, shoe_h=0.11, grain=0.05)
    hair = dict(kind='dream', color_hex=NPC_HAIR[(i + 1) % 5]) if i % 2 else dict(kind='shell', color_hex=NPC_HAIR[(i + 3) % 5], front=0.75, side=0.5, back=0.3, part=0.4)
    return Character(f'conc{i}', st, hair=hair, seed=40 + i)


def make_cast(which=('narrador', 'kevin', 'alcalde')):
    cast = {}
    if 'narrador' in which:
        cast['narrador'] = Character('narrador', STYLES['narrador'],
                                     hair=dict(kind='dream', color_hex='#5b3a24'), seed=3)
    if 'kevin' in which:
        cast['kevin'] = Character('kevin', STYLES['kevin'],
                                  hair=dict(kind='shell', color_hex='#3a2a1e', front=0.74, side=0.55, back=0.34, part=0.35, thick=0.06),
                                  hat=True, seed=5)
    if 'alcalde' in which:
        cast['alcalde'] = Character('alcalde', STYLES['alcalde'],
                                    hair=dict(kind='shell', color_hex='#a9a9a6', front=0.78, side=0.5, back=0.3, part=0.6, thick=0.06),
                                    seed=9)
    return cast


# ------------------------------------------------------------- animacion
def disable_ik(ch):
    for pb in ch.rig.pose.bones:
        for c in pb.constraints:
            if c.type == 'IK':
                c.influence = 0.0


def walk_cycle(ch, f0, f1, period=18, amp=28, arm_amp=22, phase=0.0):
    """Caminata clasica R6: piernas y brazos rectos que pendulan en oposicion."""
    disable_ik(ch)
    f = f0
    while f <= f1 + period:
        t = (f - f0) / period * 2 * math.pi + phase
        s = math.sin(t)
        ch.pose(f, **{'L L': (amp * s, 0, 0), 'R L': (-amp * s, 0, 0),
                      'Left Upper Arm': (-arm_amp * s, 0, -3), 'Right Upper Arm': (arm_amp * s, 0, 3)})
        f += period / 4


def idle_pose(ch, frame):
    ch.pose(frame, **{'L L': (0, 0, 0), 'R L': (0, 0, 0), 'Left Upper Arm': (0, 0, -2), 'Right Upper Arm': (0, 0, 2),
                      'Left Lower Arm': (0, 0, 0), 'Right Lower Arm': (0, 0, 0), 'Head': (0, 0, 0), 'Upper Torso': (0, 0, 0)})


NPC_STYLES = [
    dict(skin='#f1c7a0', top='#3d6fb6', sleeve='#3d6fb6', pants='#2b2b31', shoes='#f0f0f0', top_kind='hoodie'),
    dict(skin='#c98d63', top='#c94848', sleeve='#c94848', pants='#4b5a72', shoes='#2f2f2f', top_kind='hoodie', jeans=True),
    dict(skin='#8d5a3c', top='#f2d14a', sleeve='#f2d14a', pants='#3e4a3a', shoes='#ffffff', top_kind='hoodie'),
    dict(skin='#f3d2b3', top='#8e5bb5', sleeve='#8e5bb5', pants='#22324a', shoes='#e05a8a', top_kind='hoodie', jeans=True),
    dict(skin='#e2ad83', top='#4f8f6a', sleeve='#e8e8e8', pants='#6b5a4a', shoes='#3a3a3a', top_kind='hoodie'),
]
NPC_HAIR = ['#1f1a17', '#6b4a2b', '#d8b46a', '#2b1d16', '#8a3b22']


def make_npc(i, faces=('calm', 'happy', 'smug')):
    st = dict(NPC_STYLES[i % len(NPC_STYLES)])
    st.setdefault('cord', '#f0f0f0')
    hair = dict(kind='dream', color_hex=NPC_HAIR[i % len(NPC_HAIR)]) if i % 2 == 0 else \
        dict(kind='shell', color_hex=NPC_HAIR[i % len(NPC_HAIR)], front=0.72, side=0.5, back=0.3, part=0.3)
    ch = Character(f'npc{i}', st, hair=hair, seed=20 + i)
    ch.face(1, faces[i % len(faces)])
    return ch


def huss_press(ch, hit_frame, arm='Right', rest=(-62, 0, 4), lower_rest=(-35, 0, 0), lift=48, hit_face='press', after_face=None):
    """HUSS: el brazo sube y golpea la tecla Enter en hit_frame (el sonido va en ese cuadro)."""
    up = f'{arm} Upper Arm'; lo = f'{arm} Lower Arm'
    rx, ry, rz = rest; lx, ly, lz = lower_rest
    ch.pose(hit_frame - 7, **{up: rest, lo: lower_rest})
    side = 1 if arm == 'Right' else -1
    ch.pose(hit_frame - 3, **{up: (rx - lift * 0.45, ry, rz + side * lift * 0.8), lo: (lx - 30, ly, lz)})   # brazo arriba y hacia el costado
    ch.pose(hit_frame, **{up: (rx + 8, ry, rz), lo: (lx + 6, ly, lz)})                # golpe
    ch.pose(hit_frame + 2, **{up: (rx + 4, ry, rz), lo: (lx + 2, ly, lz)})
    ch.pose(hit_frame + 6, **{up: rest, lo: lower_rest})
    ch.pose(hit_frame - 3, **{'Head': (6, 0, 0)}); ch.pose(hit_frame, **{'Head': (-7, 0, 0)}); ch.pose(hit_frame + 6, **{'Head': (0, 0, 0)})
    ch.face(hit_frame - 2, hit_face)
    if after_face:
        ch.face(hit_frame + 5, after_face)
