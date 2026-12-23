"""Render de un escenario de la v0.2 en tu computadora.

Con Blender instalado (Windows, macOS o Linux):
    blender -b ciudad.blend --python render_local.py -- [opciones]
Con el modulo bpy de Python:
    python render_local.py ciudad.blend [opciones]

Opciones
    --medir          renderiza un cuadro de cada plano, mide y calcula cuanto tardaria el video completo
    --muestras 32    muestras por pixel (16 rapido, 32 normal, 64 mas limpio)
    --escala 100     100 = 1080x1920, 50 = 540x960
    --planos A1,B1   solo esos planos
    --rehacer        vuelve a hacer los cuadros que ya estan en disco
Los cuadros quedan en ../out/v2/final/NNNN.png. Si se corta la luz o cierras la ventana, vuelve a
ejecutarlo: sigue desde el ultimo cuadro terminado."""
import json, os, sys, time
import bpy

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
if args and args[0].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=os.path.abspath(args.pop(0)))
op = lambda n, d: args[args.index(n) + 1] if n in args else d
sc = bpy.context.scene; AQUI = os.path.dirname(bpy.data.filepath); NOMBRE = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
SAL = os.path.abspath(os.path.join(AQUI, '..', 'out', 'v2', 'final')); os.makedirs(SAL, exist_ok=True)
TOTAL_CUADROS = 1772                                              # los 28 restantes son la tarjeta final, que se dibuja en el montaje
sc.eevee.taa_render_samples = int(op('--muestras', sc.eevee.taa_render_samples)); sc.render.resolution_percentage = int(op('--escala', 100))
camaras = sorted((m.frame, m.name, m.camera) for m in sc.timeline_markers if m.camera); b = list(sc['planos']); fin = dict(zip(b[::2], b[1::2]))
planos = [(n, a, fin[a], c) for a, n, c in camaras if '--planos' not in args or n in op('--planos', '').split(',')]

def tarjeta():
    try:
        import gpu
        if bpy.app.background and hasattr(gpu, 'init'): gpu.init()
        return gpu.platform.renderer_get()
    except Exception as e: return f'no se pudo leer ({e})'

def entero(r):
    if not os.path.exists(r) or os.path.getsize(r) < 100: return False
    with open(r, 'rb') as f: f.seek(-12, 2); return b'IEND' in f.read()

def cuadro(f, cam, ruta):
    sc.frame_set(f); sc.camera = cam; sc.render.filepath = ruta; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t

hms = lambda s: f'{int(s // 3600)} h {int(s % 3600 // 60):02d} min' if s >= 3600 else f'{int(s // 60)} min {int(s % 60):02d} s'
if '--medir' in args:
    tmp = os.path.join(SAL, '..', 'medicion'); os.makedirs(tmp, exist_ok=True); cal = cuadro(planos[0][1], planos[0][3], os.path.join(tmp, 'calentamiento.png')); s = 0; n = 0
    print(f'\nTARJETA: {tarjeta()}\n{NOMBRE}: el primer cuadro tardo {cal:.1f} s porque compila materiales; no se cuenta', flush=True)
    for nom, a, z, c in planos:
        t = cuadro((a + z) // 2, c, os.path.join(tmp, f'{nom}.png')); s += t * (z - a); n += z - a; print(f'  plano {nom}: {t:.2f} s por cuadro x {z - a} cuadros = {hms(t * (z - a))}', flush=True)
    r = os.path.join(tmp, 'medicion.json'); d = json.load(open(r)) if os.path.exists(r) else {}
    d[NOMBRE] = dict(segundos=s + cal, cuadros=n, muestras=sc.eevee.taa_render_samples, escala=sc.render.resolution_percentage); json.dump(d, open(r, 'w'), indent=1)
    s, n = sum(x['segundos'] for x in d.values()), sum(x['cuadros'] for x in d.values())
    print(f'{NOMBRE} completo: {hms(d[NOMBRE]["segundos"])}. Medido hasta ahora: {n} de {TOTAL_CUADROS} cuadros, {hms(s)}' + (f'\n\nTIEMPO TOTAL DEL VIDEO EN ESTA COMPUTADORA: {hms(s)}\n' if n >= TOTAL_CUADROS else ''), flush=True)
else:
    lista = [(f, c, nom) for nom, a, z, c in planos for f in range(a, z)]; falta = [x for x in lista if '--rehacer' in args or not entero(os.path.join(SAL, f'{x[0]:04d}.png'))]
    print(f'\n{NOMBRE}: {len(lista)} cuadros, faltan {len(falta)}', flush=True); t0 = time.time()
    for i, (f, c, nom) in enumerate(falta):
        t = cuadro(f, c, os.path.join(SAL, f'{f:04d}.png')); m = (time.time() - t0) / (i + 1)
        if i % 10 == 0 or i == len(falta) - 1: print(f'  {NOMBRE} plano {nom} cuadro {f}: {i + 1}/{len(falta)}, {m:.2f} s por cuadro, faltan {hms(m * (len(falta) - i - 1))}', flush=True)
    print(f'{NOMBRE} listo en {hms(time.time() - t0)}', flush=True)
