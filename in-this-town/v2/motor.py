"""Motor de planos de la v0.2.
Cada escenario se arma UNA vez y rinde todos sus planos en el mismo proceso. Cada plano guarda
pistas (tiempo, valor) que se evaluan por cuadro. Para ahorrar render:
  * planos con camara fija: los personajes se animan en doses (12 poses por segundo) y el
    movimiento de camara es un zoom digital a 24 fps en el montaje;
  * si nada cambio respecto a un cuadro ya hecho del mismo plano, se copia en lugar de renderizar.
Opciones: --planos A1,B1  --quieto ID:seg,ID:seg (fotos de control)  --final (1080x1920, sin doses)
          --samples n  --blend archivo.blend (guarda el proyecto con la animacion en keyframes)"""
import math, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'blender')]
import bpy
from mathutils import Vector, Euler, Matrix
import characters as C, city, rooms as R, graficos as G
import escaleta as E

def _arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
FINAL = '--final' in sys.argv
SAMPLES = int(_arg('--samples', 16 if FINAL else 5))
OUT = os.path.join(ROOT, 'out', 'v2', 'final' if FINAL else 'previo')

SENT = {'L L': (-88, 0, -4), 'R L': (-88, 0, 4)}
MESA = {'Left Upper Arm': (-62, 0, -4), 'Right Upper Arm': (-62, 0, 4), 'Left Lower Arm': (-35, 0, 0), 'Right Lower Arm': (-35, 0, 0)}
RODILLAS = {'Left Upper Arm': (-24, 0, -4), 'Right Upper Arm': (-24, 0, 4), 'Left Lower Arm': (-10, 0, 0), 'Right Lower Arm': (-10, 0, 0)}
PARADO = {'L L': (0, 0, 0), 'R L': (0, 0, 0), 'Left Upper Arm': (0, 0, -3), 'Right Upper Arm': (0, 0, 3), 'Left Lower Arm': (0, 0, 0),
          'Right Lower Arm': (0, 0, 0), 'Head': (0, 0, 0), 'Upper Torso': (0, 0, 0)}

def _val(keys, t, paso=False):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t < b - 1e-6:
            if paso or b - a < 1e-6: return va
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return keys[-1][1]

class Plano:
    def __init__(s, esc, pid):
        s.e, s.d, s.id = esc, E.PLANOS[pid], pid
        s.tr, s.on, s.unos, s.mov, s.dof = {}, [], [], False, None
    def rel(s, t): return t - s.d['t']                       # tiempo global del audio -> tiempo del plano
    def _k(s, key, t, v): s.tr.setdefault(key, []).append((t, v)); s.tr[key].sort(key=lambda x: x[0])
    def usa(s, *obs): s.on += obs; return s
    def pose(s, ch, t, **b):
        if ch not in s.on: s.on.append(ch)
        for n, v in b.items(): s._k(('b', ch, n), t, tuple(float(x) for x in v))
    def en(s, ch, x, y, yaw=0, z=0, t=0.0, esc=None):
        if ch not in s.on: s.on.append(ch)
        s._k(('r', ch), t, (x, y, z, yaw, esc or 1.0))
    def cara(s, ch, *kv):
        for t, f in kv: s._k(('f', ch), t, f)
    def habla(s, ch, t0, t1, a, b, paso=0.125):
        t, k = t0, 0
        while t < t1: s._k(('f', ch), t, (b, a)[k % 2]); t += paso; k += 1
        s._k(('f', ch), t1, a)
    def camara(s, *keys):
        """(t, posicion, objetivo, lente)"""
        for t, p, o, l in keys: s._k(('c',), t, (*p, *o, l))
        s.mov = len(keys) > 1
    def obj(s, o, t, loc, rz=0.0):
        if o not in s.on: s.on.append(o)
        s._k(('o', o), t, (*loc, rz))
    def ver(s, o, *kv):
        if o not in s.on: s.on.append(o)
        for t, v in kv: s._k(('v', o), t, bool(v))
    def huss(s, ch, i, rest=MESA, brazo='Right', cara='press', luego='dead', lift=48, cabeza=(0, 0, 0)):
        up, lo = f'{brazo} Upper Arm', f'{brazo} Lower Arm'; (rx, ry, rz), (lx, ly, lz) = rest[up], rest[lo]; sd = 1 if brazo == 'Right' else -1
        hx, hy, hz = cabeza
        for h in E.HITS[i]:
            t = s.rel(h)
            s.pose(ch, t - .20, **{up: rest[up], lo: rest[lo], 'Head': cabeza})
            s.pose(ch, t - .09, **{up: (rx - lift * .45, ry, rz + sd * lift * .8), lo: (lx - 30, ly, lz), 'Head': (hx + 5, hy, hz)})
            s.pose(ch, t, **{up: (rx + 8, ry, rz), lo: (lx + 6, ly, lz), 'Head': (hx - 6, hy, hz)})
            s.pose(ch, t + .13, **{up: rest[up], lo: rest[lo], 'Head': cabeza})
            s.cara(ch, (t - .06, cara), (t + .15, luego)); s.unos.append((t - .22, t + .15))
    def camina(s, ch, p0, p1, yaw, periodo=0.62, amp=27, fase=0.0):
        d = s.d['dur']; s.en(ch, *p0, yaw); s.tr[('r', ch)] = [('lin', p0, p1, yaw)]
        s.tr[('w', ch)] = (periodo, amp, fase)
        for n, v in PARADO.items(): s.pose(ch, 0, **{n: v})

class Escena:
    def __init__(s, nombre, exterior=False):
        s.n = nombre; bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene
        city._protos.clear(); city.render_settings(samples=SAMPLES); s.sc.render.fps = E.FPS
        ev = s.sc.eevee
        if not FINAL:
            s.sc.render.resolution_percentage = 50; ev.shadow_ray_count = 1; ev.shadow_step_count = 3
        s.cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.sc.collection.objects.link(s.cam); s.sc.camera = s.cam
        s.cam.data.clip_end = 2000 if exterior else 400
        s.planos, s.chs, s.props = [], [], []; s.base_z = {}; s.t0 = time.time()
        s.key = None
    def plano(s, pid): p = Plano(s, pid); s.planos.append(p); return p
    def actor(s, ch): C.disable_ik(ch); s.chs.append(ch); return ch
    def prop(s, o): s.props.append(o); return o
    def lamina(s, k, loc, w, rot=0.0, tilt=0.0, emite=1.0, prop=False, alfa=False):
        """imagen de graficos.py en un plano; rot 0 se lee desde -Y"""
        p = G.ruta(k); im = bpy.data.images.load(p); h = w * im.size[1] / im.size[0]
        m = bpy.data.materials.new('g_' + k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emite; b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = 0
        if emite >= 1: b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.remove(b.inputs['Base Color'].links[0])
        if alfa: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'DITHERED'
        o = R.screen_plane(m, loc, w, h, rot_z=rot, tilt=tilt)
        if prop: s.props.append(o)
        return o
    def mueble(s, n, cx, cy, rot=0, e=8.0, z=0.0, prop=False, kit='furniture'):
        """mueble centrado en (cx, cy); devuelve el objeto y la altura superior"""
        co = city.proto(f'{kit}/{n}', e)
        mundo = lambda o: (mundo(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis) if o.parent else o.matrix_basis.copy()
        pts = []
        for o in co.all_objects:
            if o.type == 'MESH':
                mw = mundo(o)
                pts += [mw @ Vector(c) for c in o.bound_box]
        lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
        c = Euler((0, 0, math.radians(rot))).to_matrix() @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))
        i = city.inst(co, (cx - c.x, cy - c.y, z - lo[2]), rot)
        if prop: s.props.append(i)
        return i, z + hi[2] - lo[2]
    def alto_sentado(s, ch, asiento):
        """z de la raiz para que los muslos apoyen en el asiento"""
        for n, v in SENT.items():
            pb = ch.rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = [math.radians(a) for a in v]
        ch.root.location.z = 0; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); leg = ch.o['Left Leg'].evaluated_get(dg)
        return asiento - min((leg.matrix_world @ v.co).z for v in leg.data.vertices) + .04
    def luz(s, loc, size, e, color=(1, .97, .92), rot=(0, 0, 0), sombra=True):
        o = R.area_light(loc, size, e, color, tuple(math.radians(a) for a in rot)); o.data.use_shadow = sombra; return o
    # ------------------------------------------------ evaluacion
    def _hide(s, o, h):
        if isinstance(o, C.Character): o = o.o['_coll']
        if o.hide_render != h: o.hide_render = h
        return o
    def aplica(s, p, t):
        firma = []
        vis = {id(o) for o in p.on}
        for o in s.chs + s.props: s._hide(o, id(o) not in vis)
        for k, v in p.tr.items():
            if k[0] == 'b':
                r = _val(v, t); pb = k[1].rig.pose.bones[k[2]]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = [math.radians(a) for a in r]
            elif k[0] == 'r':
                if v[0][0] == 'lin':
                    u = t / p.d['dur']; _, a, b, yaw = v[0]; r = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] if len(a) > 2 else 0, yaw, 1.0)
                else: r = _val(v, t)
                q = k[1].root; q.location = r[:3]; q.rotation_euler = (0, 0, math.radians(r[3])); q.scale = (r[4],) * 3
            elif k[0] == 'f':
                r = _val(v, t, True); f = C.FACES[r]
                for n, nd in k[1].face_nodes.items(): nd.image_user.frame_offset = f.get(n, 0)
            elif k[0] == 'c':
                r = _val(v, t); s.cam.location = r[:3]; s.cam.rotation_euler = (Vector(r[3:6]) - Vector(r[:3])).to_track_quat('-Z', 'Y').to_euler(); s.cam.data.lens = r[6]
            elif k[0] == 'o':
                r = _val(v, t); k[1].location = r[:3]; k[1].rotation_euler.z = math.radians(r[3])
            elif k[0] == 'v':
                r = _val(v, t, True); s._hide(k[1], not r)
            else: continue
            firma.append(r if isinstance(r, (str, bool)) else tuple(round(x, 3) for x in r))
        for k, v in p.tr.items():
            if k[0] == 'w':
                per, amp, fase = v; x = amp * math.sin(2 * math.pi * t / per + fase); firma.append(round(x, 2)); bo = k[1].rig.pose.bones
                for n, a, z in (('L L', x, 0), ('R L', -x, 0), ('Left Upper Arm', -.8 * x, -3), ('Right Upper Arm', .8 * x, 3)): bo[n].rotation_euler = (math.radians(a), 0, math.radians(z))
        d = s.cam.data.dof; d.use_dof = p.dof is not None
        if p.dof: d.focus_object, d.aperture_fstop = p.dof
        return tuple(firma)
    def listo(s):
        print(f'ESCENA {s.n} lista en {time.time() - s.t0:.0f}s', flush=True)
        sel = _arg('--planos'); ps = [p for p in s.planos if not sel or p.id in sel.split(',')]; sc = s.sc
        if _arg('--quieto'):
            for x in _arg('--quieto').split(','):
                pid, t = x.split(':'); p = next((q for q in s.planos if q.id == pid), None)
                if not p: continue
                s.aplica(p, float(t)); sc.frame_set(1); sc.render.filepath = f'{ROOT}/out/v2/qc/{pid}_{float(t):.2f}.png'; q = time.time(); bpy.ops.render.render(write_still=True); print('QC', x, f'{time.time() - q:.1f}s', flush=True)
            return
        if _arg('--blend'): return s.blend(ps, _arg('--blend'))
        os.makedirs(OUT, exist_ok=True); n = 0; tt = time.time()
        for p in ps:
            visto = {}; q = time.time(); m = 0
            for f in range(p.d['a'], p.d['b']):
                j = f - p.d['a']; t = j / E.FPS
                if not FINAL and not p.mov and not any(a <= t <= b for a, b in p.unos): t = (j - j % 2) / E.FPS
                fi = s.aplica(p, t); dst = f'{OUT}/{f:04d}.png'
                if fi in visto: shutil.copyfile(visto[fi], dst); continue
                sc.frame_set(1); sc.render.filepath = dst; bpy.ops.render.render(write_still=True); visto[fi] = dst; m += 1
            n += m; print(f'PLANO {p.id}: {p.d["b"] - p.d["a"]} cuadros, {m} renderizados, {time.time() - q:.0f}s', flush=True)
        print(f'FIN {s.n}: {n} renders en {time.time() - tt:.0f}s', flush=True)
    def blend(s, ps, ruta):
        """hornea la animacion a keyframes y guarda un .blend autocontenido"""
        for p in ps:
            for f in range(p.d['a'], p.d['b']):
                s.aplica(p, (f - p.d['a']) / E.FPS)
                for q, d in [(s.cam, 'location'), (s.cam, 'rotation_euler'), (s.cam.data, 'lens')]: q.keyframe_insert(d, frame=f)
                for o in s.chs + s.props:
                    h = o.o['_coll'] if isinstance(o, C.Character) else o
                    if isinstance(o, C.Character):
                        if f == p.d['a']:
                            for w in h.objects: w.hide_render = h.hide_render; w.keyframe_insert('hide_render', frame=f)
                    elif f == p.d['a'] or ('v', o) in p.tr: o.keyframe_insert('hide_render', frame=f)
                for k in p.tr:
                    if k[0] == 'b': k[1].rig.pose.bones[k[2]].keyframe_insert('rotation_euler', frame=f)
                    elif k[0] == 'r': [k[1].root.keyframe_insert(d, frame=f) for d in ('location', 'rotation_euler', 'scale')]
                    elif k[0] == 'f': [nd.image_user.keyframe_insert('frame_offset', frame=f) for nd in k[1].face_nodes.values()]
                    elif k[0] == 'o': k[1].keyframe_insert('location', frame=f)
            s.sc.timeline_markers.new(p.id, frame=p.d['a'])
        for ch in s.chs: ch.o['_coll'].hide_render = False
        s.sc.frame_start = min(p.d['a'] for p in ps); s.sc.frame_end = max(p.d['b'] for p in ps) - 1
        s.sc.render.resolution_percentage = 100; s.sc.eevee.taa_render_samples = 32
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ruta), compress=True); print('BLEND', ruta)

def NAR(): return C.make_cast(('narrador',))['narrador']
def KEV(): return C.make_cast(('kevin',))['kevin']
def ALC(casual=False): return C.Character('alcalde', C.STYLES['alcalde_casual' if casual else 'alcalde'], hair=dict(C.HAIRS['alcalde']), seed=9)
