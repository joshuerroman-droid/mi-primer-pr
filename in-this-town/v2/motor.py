"""Motor de planos de la v0.2.
Cada escenario se arma UNA vez y rinde todos sus planos en el mismo proceso. Cada plano guarda
pistas (tiempo, valor) que se evaluan por cuadro. Preliminar: 720x1280 a 30 fps, una pose nueva en cada
cuadro, zoom hecho con el lente y limpieza de grano (OpenImageDenoise). Para ahorrar render:
  * si nada cambio respecto a un cuadro ya hecho del mismo plano, se copia en lugar de renderizar.
Opciones: --planos A1,B1  --quieto ID:seg,ID:seg (fotos de control)  --ndc (encuadre en numeros, sin render)
          --final (1080x1920, mas muestras y sombras)  --samples n  --rapido (fotos chicas)
          --rehacer (ignora los cuadros que ya estan en disco; sin esto, un render interrumpido se retoma)
          --blend archivo.blend (guarda el proyecto con la animacion en keyframes)"""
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
RAPIDO = '--rapido' in sys.argv
REHACER = '--rehacer' in sys.argv                          # sin esto, los cuadros que ya estan en disco se conservan
SAMPLES = int(_arg('--samples', 16 if FINAL else 2 if RAPIDO else 4))
OUT = os.path.join(ROOT, 'out', 'v2', 'final' if FINAL else 'animatica' if RAPIDO else 'previo')

SENT = {'L L': (-88, 0, -4), 'R L': (-88, 0, 4)}
MESA = {'Left Upper Arm': (-62, 0, -4), 'Right Upper Arm': (-62, 0, 4), 'Left Lower Arm': (-35, 0, 0), 'Right Lower Arm': (-35, 0, 0)}
RODILLAS = {'Left Upper Arm': (-24, 0, -4), 'Right Upper Arm': (-24, 0, 4), 'Left Lower Arm': (-10, 0, 0), 'Right Lower Arm': (-10, 0, 0)}
PARADO = {'L L': (0, 0, 0), 'R L': (0, 0, 0), 'Left Upper Arm': (0, 0, -3), 'Right Upper Arm': (0, 0, 3), 'Left Lower Arm': (0, 0, 0),
          'Right Lower Arm': (0, 0, 0), 'Head': (0, 0, 0), 'Upper Torso': (0, 0, 0)}

def _entero(ruta):
    """el PNG existe y termino de escribirse"""
    if not os.path.exists(ruta) or os.path.getsize(ruta) < 100: return False
    with open(ruta, 'rb') as f: f.seek(-12, 2); return b'IEND' in f.read()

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
        s.tr, s.on, s.unos, s.mov, s.dof, s.nuca, s.fuera = {}, [], [], False, None, [], []
    def rel(s, t): return t - s.d['t']                       # tiempo global del audio -> tiempo del plano
    def _k(s, key, t, v): s.tr.setdefault(key, []).append((t, v)); s.tr[key].sort(key=lambda x: x[0])
    def usa(s, *obs): s.on += obs; return s
    def espalda(s, *chs): s.nuca += chs                     # vistos por detras: sin plano de cara (asoman las cejas)
    def quita(s, *obs): s.fuera += obs                      # muebles que estorban en este plano
    def tono(s, luz, *kv):
        """cambia una luz por pasos: (t, energia, (r, g, b))"""
        for t, e, c in kv: s._k(('l', luz), t, (e, *c))
    def sol(s, az, elev=40): s.tr[('s',)] = [(0, (az, elev))]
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
        n = len(E.HITS[i])
        for k, h in enumerate(E.HITS[i]):                          # los tres golpes van seguidos (0.2 s): el brazo solo descansa antes del primero y despues del ultimo
            t = s.rel(h); u = 1 if k == 0 else .62
            if k == 0: s.pose(ch, t - .20, **{up: rest[up], lo: rest[lo], 'Head': cabeza})
            s.pose(ch, t - .09, **{up: (rx - lift * .45 * u, ry, rz + sd * lift * .8 * u), lo: (lx - 30 * u, ly, lz), 'Head': (hx + 5 * u, hy, hz)})
            s.pose(ch, t, **{up: (rx + 8, ry, rz), lo: (lx + 6, ly, lz), 'Head': (hx - 6, hy, hz)})
            if k == n - 1: s.pose(ch, t + .15, **{up: rest[up], lo: rest[lo], 'Head': cabeza})
            s.cara(ch, (t - .04, cara), (t + (.17 if k == n - 1 else .10), luego)); s.unos.append((t - .22, t + .17))
    def camina(s, ch, p0, p1, yaw, periodo=0.62, amp=27, fase=0.0):
        d = s.d['dur']; s.en(ch, *p0, yaw); s.tr[('r', ch)] = [('lin', p0, p1, yaw)]
        s.tr[('w', ch)] = (periodo, amp, fase)
        for n, v in PARADO.items(): s.pose(ch, 0, **{n: v})

def limpia_grano(sc):
    """compositor: quita el grano de las sombras guiandose por el color y las normales, para no borrar texturas ni bordes"""
    vl = sc.view_layers[0]; vl.use_pass_normal = vl.use_pass_diffuse_color = True
    ng = bpy.data.node_groups.new('limpia_grano', 'CompositorNodeTree'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl, dn, out = (ng.nodes.new(n) for n in ('CompositorNodeRLayers', 'CompositorNodeDenoise', 'NodeGroupOutput'))
    if not FINAL: dn.inputs['Prefilter'].default_value = 'None'; dn.inputs['Quality'].default_value = 'Fast'      # tres veces mas rapido y casi igual
    ng.links.new(rl.outputs['Image'], dn.inputs['Image']); ng.links.new(rl.outputs['Normal'], dn.inputs['Normal'])
    ng.links.new(next(o for o in rl.outputs if o.name in ('Diffuse Color', 'DiffCol')), dn.inputs['Albedo']); ng.links.new(dn.outputs['Image'], out.inputs['Image'])
    sc.compositing_node_group = ng; sc.render.use_compositing = True
    sc.render.filter_size = 1.0                                # con el filtro normal (1.5) el grano queda correlacionado y no se limpia

class Escena:
    def __init__(s, nombre, exterior=False):
        s.n = nombre; bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene
        city._protos.clear(); city.render_settings(samples=SAMPLES); s.sc.render.fps = E.FPS
        ev = s.sc.eevee
        if not FINAL:
            s.sc.render.resolution_x, s.sc.render.resolution_y = (1080, 1920) if RAPIDO else (720, 1280); s.sc.render.resolution_percentage = 25 if RAPIDO else 100; ev.shadow_ray_count = 3; ev.shadow_step_count = 3; ev.shadow_resolution_scale = .5
        if not RAPIDO: limpia_grano(s.sc)
        s.sc.render.use_simplify = True; s.sc.render.simplify_subdivision_render = 2 if FINAL else 1
        s.cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.sc.collection.objects.link(s.cam); s.sc.camera = s.cam
        s.cam.data.clip_end = 2000 if exterior else 400
        s.planos, s.chs, s.props, s.fijos, s.luces, s.luzsol = [], [], [], [], {}, None; s.t0 = time.time()
    def plano(s, pid): p = Plano(s, pid); s.planos.append(p); return p
    def actor(s, ch):
        C.disable_ik(ch); ch.face_mat.node_tree.animation_data_clear(); s.chs.append(ch); return ch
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
    def mueble(s, n, cx, cy, rot=0, e=8.0, z=0.0, prop=False, kit='furniture', var=None, tinte=None):
        """mueble centrado en (cx, cy); devuelve el objeto y la altura superior"""
        co = city.proto(f'{kit}/{n}', e, variant=var)
        for a, c in (tinte or {}).items(): R.tint(co, a, c)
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
    def fijo(s, o): s.fijos.append(o); return o              # mueble que algun plano puede ocultar con quita()
    def luz(s, loc, size, e, color=(1, .97, .92), rot=(0, 0, 0), sombra=True):
        o = R.area_light(loc, size, e, color, tuple(math.radians(a) for a in rot)); o.data.use_shadow = sombra; s.luces[o] = (e, *color); return o
    # ------------------------------------------------ evaluacion
    def _hide(s, o, h):
        if isinstance(o, C.Character): o = o.o['_coll']
        if o.hide_render != h: o.hide_render = h
        return o
    def aplica(s, p, t):
        firma = []
        vis = {id(o) for o in p.on}
        for o in s.chs + s.props: s._hide(o, id(o) not in vis)
        for o in s.fijos: s._hide(o, o in p.fuera)
        for ch in s.chs: ch.o['Face'].hide_render = ch in p.nuca
        for o, d in s.luces.items(): e_, *c_ = _val(p.tr[('l', o)], t, True) if ('l', o) in p.tr else d; o.data.energy = e_; o.data.color = c_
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
                if p.d['zoom'] and not s.crudo: s.cam.data.lens = r[6] * E.zoom(p.d, t); firma.append(round(s.cam.data.lens, 4))
            elif k[0] == 'o':
                r = _val(v, t); k[1].location = r[:3]; k[1].rotation_euler.z = math.radians(r[3])
            elif k[0] == 'v':
                r = _val(v, t, True); s._hide(k[1], not r)
            elif k[0] == 'l': r = _val(v, t, True)
            elif k[0] == 's':
                r = v[0][1]; s.luzsol.rotation_euler = (math.radians(90 - r[1]), 0, math.radians(r[0]))
            else: continue
            firma.append(r if isinstance(r, (str, bool)) else tuple(round(x, 3) for x in r))
        for k, v in p.tr.items():
            if k[0] == 'w':
                per, amp, fase = v; x = amp * math.sin(2 * math.pi * t / per + fase); firma.append(round(x, 2)); bo = k[1].rig.pose.bones
                for n, a, z in (('L L', x, 0), ('R L', -x, 0), ('Left Upper Arm', -.8 * x, -3), ('Right Upper Arm', .8 * x, 3)): bo[n].rotation_euler = (math.radians(a), 0, math.radians(z))
        # respiracion: nadie queda congelado, tampoco cuando escucha
        for i, ch in enumerate(s.chs):
            if id(ch) in vis:
                w = 2 * math.pi * t / 2.6 + i * 1.9; m = 0.25 if ('w', ch) in p.tr else 1.0
                for n, a, f in (('Upper Torso', (.7, 0, .35), 0.0), ('Head', (1.0, 0, .8), .9), ('Left Upper Arm', (1.1, 0, -.7), .5), ('Right Upper Arm', (1.1, 0, .7), .8)):
                    pb = ch.rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; k = ('b', ch, n)
                    if ('w', ch) in p.tr and 'Arm' in n: continue
                    b = _val(p.tr[k], t) if k in p.tr else (0, 0, 0); q = m * math.sin(w + f)
                    pb.rotation_euler = [math.radians(x + y * q) for x, y in zip(b, a)]
                firma.append(round(w, 3))
        d = s.cam.data.dof; d.use_dof = p.dof is not None
        if p.dof: d.focus_object, d.aperture_fstop = p.dof
        return tuple(firma)
    crudo = False
    def ndc(s, ps):
        """donde cae cada cabeza y cada cartel en el cuadro: x e y de 0 a 1 desde arriba a la izquierda"""
        from bpy_extras.object_utils import world_to_camera_view as W
        for p in ps:
            for t in (0.0, p.d['dur'] * .5, p.d['dur'] - .05):
                s.aplica(p, t); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
                for o in [c for c in s.chs if c in p.on] + [q for q in p.on if not isinstance(q, C.Character)] + [q for q in bpy.context.scene.objects if q.name.startswith('screen')]:
                    if isinstance(o, C.Character): e = o.o['Head'].evaluated_get(dg); n = o.tag
                    else:
                        if o.hide_render or o.type != 'MESH' or not o.name.startswith('screen'): continue
                        e = o.evaluated_get(dg); n = o.data.materials[0].name if o.data.materials else o.name
                    q = [W(s.sc, s.cam, e.matrix_world @ Vector(c)) for c in e.bound_box]
                    if max(v.z for v in q) < 0: continue
                    x0, x1, y0, y1 = min(v.x for v in q), max(v.x for v in q), 1 - max(v.y for v in q), 1 - min(v.y for v in q)
                    if x1 < 0 or x0 > 1 or y1 < 0 or y0 > 1: 
                        if isinstance(o, C.Character): out.append(f'{n} FUERA')
                        continue
                    out.append(f'{n} x{x0:.2f}-{x1:.2f} y{y0:.2f}-{y1:.2f}')
                print('NDC', p.id, f'{t:.2f}', ' | '.join(dict.fromkeys(out)), flush=True)
    def listo(s):
        print(f'ESCENA {s.n} lista en {time.time() - s.t0:.0f}s', flush=True)
        sel = _arg('--planos'); ps = [p for p in s.planos if not sel or p.id in sel.split(',')]; sc = s.sc
        if '--ndc' in sys.argv: s.ndc(ps)
        if _arg('--quieto'):
            for x in _arg('--quieto').split(','):
                pid, t = x.split(':'); p = next((q for q in s.planos if q.id == pid), None)
                if not p: continue
                s.aplica(p, float(t)); sc.frame_set(1); sc.render.filepath = f'{ROOT}/out/v2/qc/{pid}_{float(t):.2f}.png'; q = time.time(); bpy.ops.render.render(write_still=True); print('QC', x, f'{time.time() - q:.1f}s', flush=True)
            return
        if _arg('--blend'): return s.blend(ps, _arg('--blend'))
        if '--ndc' in sys.argv: return
        os.makedirs(OUT, exist_ok=True); n = 0; tt = time.time()
        for p in ps:
            visto = {}; q = time.time(); m = 0
            for f in range(p.d['a'], p.d['b']):
                j = f - p.d['a']; t = j / E.FPS
                fi = s.aplica(p, t); dst = f'{OUT}/{f:04d}.png'
                if not REHACER and _entero(dst): visto.setdefault(fi, dst); continue          # retoma un render interrumpido
                if fi in visto: shutil.copyfile(visto[fi], dst); continue
                sc.frame_set(1); sc.render.filepath = dst; bpy.ops.render.render(write_still=True); visto[fi] = dst; m += 1
            n += m; print(f'PLANO {p.id}: {p.d["b"] - p.d["a"]} cuadros, {m} renderizados, {time.time() - q:.0f}s', flush=True)
        print(f'FIN {s.n}: {n} renders en {time.time() - tt:.0f}s', flush=True)
    def blend(s, ps, ruta):
        """guarda el escenario como proyecto de Blender editable: una camara por plano (con su marcador), y la actuacion,
        las luces y los objetos en keyframes. Se exporta con --final para que el zoom quede en el lente de cada camara."""
        HUE = ('L L', 'R L', 'Left Upper Arm', 'Right Upper Arm', 'Left Lower Arm', 'Right Lower Arm', 'Head', 'Upper Torso')
        base = {id(ch): {w: w.hide_render for w in ch.o['_coll'].objects} for ch in s.chs}
        for ch in s.chs:
            base[id(ch)][ch.o['Face']] = False
            for nd in ch.face_nodes.values(): nd.image_user.frame_start = 0          # el cuadro 0 tambien muestra la cara correcta
        def oculta(o, h, f):
            for d in ('hide_render', 'hide_viewport'): setattr(o, d, h); o.keyframe_insert(d, frame=f)
        cam0 = s.cam
        for p in ps:
            c = cam0.copy(); c.data = cam0.data.copy(); c.name = c.data.name = f'camara_{p.id}'; s.sc.collection.objects.link(c); s.cam = s.sc.camera = c
            m = s.sc.timeline_markers.new(p.id, frame=p.d['a']); m.camera = c; a = p.d['a']; vivos = {id(o) for o in p.on}; tr = {k[:2] for k in p.tr}
            for f in range(a, p.d['b']):
                s.aplica(p, (f - a) / E.FPS)
                if p.mov or f == a: [c.keyframe_insert(d, frame=f) for d in ('location', 'rotation_euler')]
                if p.mov or p.d['zoom'] or f == a: c.data.keyframe_insert('lens', frame=f)
                for ch in s.chs:
                    if f == a: [oculta(w, h or id(ch) not in vivos or (w is ch.o['Face'] and ch in p.nuca), f) for w, h in base[id(ch)].items()]
                    if id(ch) not in vivos: continue
                    for n in HUE: ch.rig.pose.bones[n].keyframe_insert('rotation_euler', frame=f)
                    for d in ('location', 'rotation_euler', 'scale'): ch.root.keyframe_insert(d, frame=f)
                    for nd in ch.face_nodes.values(): nd.image_user.keyframe_insert('frame_offset', frame=f)
                for o in s.props:
                    if f == a or ('v', o) in tr: oculta(o, o.hide_render, f)
                    if ('o', o) in tr: [o.keyframe_insert(d, frame=f) for d in ('location', 'rotation_euler')]
                if f == a:
                    for o in s.fijos: oculta(o, o in p.fuera, f)
                    if s.luzsol: s.luzsol.keyframe_insert('rotation_euler', frame=f)
                for l in s.luces:
                    if f == a or ('l', l) in tr: [l.data.keyframe_insert(d, frame=f) for d in ('energy', 'color')]
        bpy.data.objects.remove(cam0); primero = min(ps, key=lambda p: p.d['a'])
        for ch in s.chs: ch.o['_coll'].hide_render = False
        sc = s.sc; sc.frame_start = primero.d['a']; sc.frame_end = max(p.d['b'] for p in ps) - 1; sc['planos'] = [x for p in ps for x in (p.d['a'], p.d['b'])]
        sc.camera = bpy.data.objects[f'camara_{primero.id}']; sc.frame_set(primero.d['a']); sc.render.filepath = '//../out/v2/final/'
        sc.render.resolution_percentage = 100; sc.eevee.taa_render_samples = 32
        for im in bpy.data.images:
            if im.source != 'SEQUENCE' and not im.packed_file and im.size[0]: im.pack()
        for fu in bpy.data.fonts:
            if fu.filepath != '<builtin>' and not fu.packed_file: fu.pack()
        bpy.context.preferences.filepaths.save_version = 0                    # sin copias .blend1
        ruta = os.path.abspath(ruta); os.makedirs(os.path.dirname(ruta), exist_ok=True); bpy.ops.outliner.orphans_purge(do_recursive=True)
        bpy.ops.wm.save_as_mainfile(filepath=ruta, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
        print(f'BLEND {ruta} {os.path.getsize(ruta) / 1e6:.1f} MB en {time.time() - s.t0:.0f}s', flush=True)

def NAR(): return C.make_cast(('narrador',))['narrador']
def KEV(): return C.make_cast(('kevin',))['kevin']
def ALC(casual=False): return C.Character('alcalde', C.STYLES['alcalde_casual' if casual else 'alcalde'], hair=dict(C.HAIRS['alcalde']), seed=9)
