"""Montaje de la v0.2: une los cuadros de Blender, aplica zoom y color, dibuja subtitulos y codifica con la mezcla.
Uso: python montaje.py            -> preliminar 720x1280 desde out/v2/previo
     python montaje.py --final    -> 1080x1920 desde out/v2/final (en los dos casos el zoom ya lo hizo la camara)
     --hoja  solo genera hojas de contacto del montaje, sin codificar
Tambien escribe subtitulos_v0.2.srt con los mismos cortes que se ven en pantalla."""
import math, multiprocessing, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import escaleta as E, guion
FINAL = '--final' in sys.argv
W, H = (1080, 1920) if FINAL else (720, 1280); K = W / 1080
SRC = os.path.join(ROOT, 'out', 'v2', 'final' if FINAL else 'previo'); SAL = os.path.join(ROOT, 'out', 'v2')
FUENTE = os.path.join(ROOT, 'assets/fuentes/Inter-Black.otf'); MARCA = os.path.join(ROOT, 'assets/marca/Unbounded-ExtraBold.ttf')
BLANCO, AMARILLO, TINTA = (255, 255, 255), (255, 214, 64), (14, 14, 18)
CY, TAM, BORDE = .705, 88, 11            # centro vertical, cuerpo y contorno (medidas sobre 1080)
ANCHO = .75                              # ancho util: deja libre la columna de botones de TikTok (unos 140 px a la derecha)
CY_PLANO = dict(K2=.60, N1=.60, H2=.535, Q2=.565)  # en estos planos el texto sube para no tapar las velas con el 24, el cartel de la caja ni el teclado
HUSS = '*Huss,*|*huss,*|*huss.*'
# '|' separa lo que aparece junto; *asteriscos* marcan las unicas palabras destacadas
TROZOS = ['En esta ciudad,|todo funciona|con *suscripción.*', 'Excepto *yo.*', HUSS, 'Mi amigo Kevin|nació durante|una *promoción*|del Día de la Madre.',
    'Tiene acceso *gratuito*|a la ciudad|hasta los *25* años.', 'Mañana|cumple *25.*', 'Kevin dice|que tiene un *plan.*', 'Esta mañana fuimos|a la municipalidad|para modificar|su *fecha* *de* *nacimiento.*',
    'El alcalde nos explicó|que esa función|era exclusiva|de los ciudadanos *premium.*', 'Kevin solicitó|los *siete* *días*|de prueba *gratuita.*', HUSS, 'Ahora Kevin tiene|*24* años|nuevamente.',
    'El alcalde descubrió|lo que habíamos hecho|y *prohibió*|las pruebas gratuitas.', 'Pero Kevin|ya había activado|la *renovación* *automática*|de su cumpleaños.',
    'Intentaron desactivarla|durante una sesión|extraordinaria|del concejo municipal.', 'No recordaban|la *contraseña.*', HUSS, 'Han pasado|*nueve* *años*|desde entonces.', 'Kevin sigue|teniendo *24.*',
    'Ayer, el alcalde|vino a nuestra casa.', 'No llevaba|*uniforme.*', 'Quería hablar|con Kevin|en *privado.*', 'Su esposa|cumple *50*|el próximo lunes.',
    'Preguntó|si todavía quedaba|alguna *prueba* *gratuita.*', HUSS]

def pista():
    """[(inicio, fin, [(palabra, destacada, inicio_palabra)])]"""
    out = []
    for i, tr in enumerate(TROZOS):
        lit = 'Huss, huss, huss.' if guion.LINES[i] == 'huss' else guion.LINES[i]
        assert tr.replace('|', ' ').replace('*', '') == lit, (i, tr, lit)                 # el subtitulo es el guion literal
        ts = [t for _, t in E.L[i]['words']]; k = 0; bl = []
        for b in tr.split('|'):
            ws = b.split(' '); bl.append([(w.replace('*', ''), '*' in w, ts[k + j]) for j, w in enumerate(ws)]); k += len(ws)
        assert k == len(ts), (i, k, len(ts))
        for j, b in enumerate(bl): out.append((b[0][2] - .02, bl[j + 1][0][2] - .02 if j + 1 < len(bl) else E.fin(i) + .10, b))
    for j in range(len(out) - 1):
        a, z, b = out[j]; out[j] = (a, min(z, out[j + 1][0]), b)
    cortes = [p['t'] for p in E.PLANOS.values()]                    # un subtitulo ya dicho no pasa al plano siguiente
    out = [(a, next((c for c in cortes if z - .16 <= c < z), z), b) for a, z, b in out]
    return out
_f = {}
def fuente(s, p=FUENTE): return _f.setdefault((s, p), ImageFont.truetype(p, s))

def espacio(f): return f.getlength(' ') + BORDE * K * 1.3          # el contorno se come parte del espacio entre palabras

def renglones(b, s):
    """una linea si cabe (o si cabe achicando muy poco la letra); si no, dos lineas equilibradas"""
    f = fuente(s); esp = espacio(f); an = [f.getlength(w) for w, _, _ in b]; tot = lambda a, z: sum(an[a:z]) + esp * (z - a - 1)
    if len(b) == 1 or tot(0, len(b)) <= W * ANCHO * 1.09: return [(0, len(b))]
    c = min(range(1, len(b)), key=lambda m: max(tot(0, m), tot(m, len(b)))); return [(0, c), (c, len(b))]

def subtitulo(im, b, t, cy=CY):
    huss = b[0][0].lower().startswith('huss'); s = round((TAM + (22 if huss else 0)) * K); edad = (t - b[0][2] + .02) * E.FPS
    rs = renglones(b, s)
    while max(sum(fuente(s).getlength(w) for w, _, _ in b[a:z]) + espacio(fuente(s)) * (z - a - 1) for a, z in rs) > W * ANCHO: s -= 1
    f = fuente(s); alto = s * 1.16; d = ImageDraw.Draw(im); y = H * cy - alto * (len(rs) - 1) / 2
    for a, z in rs:
        x = W / 2 - (sum(f.getlength(w) for w, _, _ in b[a:z]) + espacio(f) * (z - a - 1)) / 2
        for w, dest, tw in b[a:z]:
            an = f.getlength(w)
            g = fuente(round(s * (1 + max(0, 3 - edad) * (.07 if huss else .025))))       # entra con un golpe minimo
            d.text((x + an / 2, y), w, font=g, fill=AMARILLO if dest else BLANCO, anchor='mm', stroke_width=round(BORDE * K), stroke_fill=TINTA)
            x += an + espacio(f)
        y += alto

def tarjeta(u):
    """identificacion final, breve y sin llamada a comprar"""
    im = Image.new('RGB', (W, H), (11, 11, 15)); d = ImageDraw.Draw(im); e = 1 - (1 - min(1, u / .3)) ** 3; f = fuente(round(150 * K * (.93 + .07 * e)), MARCA); c = tuple(round(11 + (v - 11) * min(1, u / .12)) for v in (245, 247, 250))
    d.text((W / 2, H * .46), 'vaGOD', font=f, fill=c, anchor='mm'); an = 560 * K * e; x = W / 2 - 280 * K; y = H * .46 + 118 * K; g = 11 * K
    d.rectangle([x, y, x + an, y + g], fill=(123, 44, 255)); d.rectangle([x, y, x + min(an, 170 * K), y + g], fill=(166, 255, 0)); return im

_vin = None
def vineta():
    global _vin
    if _vin is None: yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .75), (yy - H / 2) / (H * .62)); _vin = np.clip(1.08 - .42 * r ** 2.4, .45, 1.0)[..., None].astype('f4')
    return _vin

def color(im, p, j):
    im = ImageEnhance.Color(im).enhance(1.10); im = ImageEnhance.Contrast(im).enhance(1.06)
    if p['esc'] == 'hospital':                                                          # recuerdo: calido y algo lavado
        x = np.asarray(ImageEnhance.Color(im).enhance(.80)).astype('f4') * vineta() * np.array([1.07, 1.0, .84], 'f4') + np.array([10, 6, 0], 'f4')
        fl = {0: .75, 1: .45, 2: .2}.get(j, 0) if p['id'] == 'H1' else 0; x = x * (1 - fl) + 255 * fl; im = Image.fromarray(np.clip(x, 0, 255).astype('u1'))
    elif p['id'] == 'C1' and j < 2: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), (.45, .2)[j])
    return im

def ffmpeg():
    """el ffmpeg del sistema o, si no hay, el que trae el paquete imageio-ffmpeg"""
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def mezcla():
    p = os.path.join(SAL, 'audio', 'mezcla.wav'); return p if os.path.exists(p) else os.path.join(ROOT, 'entregables', 'v0.2', 'mezcla_v0.2.wav')

HITS = [h for i in E.HITS for h in E.HITS[i]]
def cuadro(f, tr):
    p = next(q for q in E.PLANOS.values() if q['a'] <= f < q['b']); j = f - p['a']; t = f / E.FPS
    if p['id'] == 'FIN': return tarjeta(j / E.FPS)
    ruta = f'{SRC}/{f:04d}.png'
    if not os.path.exists(ruta): faltan.append(f); im = Image.new('RGB', (W, H), (90, 90, 90))
    else: im = Image.open(ruta).convert('RGB')
    z = 1.0
    for h in HITS:
        if h - .02 <= t < h + .35: z += .034 * math.exp(-(t - h + .02) / .085)            # golpe de tecla
    w, h_ = im.size
    if z > 1.0005 or im.size != (W, H): cw, ch = w / z, h_ / z; im = im.resize((W, H), Image.LANCZOS, box=((w - cw) / 2, (h_ - ch) / 2, (w + cw) / 2, (h_ + ch) / 2))
    im = color(im, p, j)
    for a, b, tz in tr:
        if a <= t + 1e-6 < b: subtitulo(im, tz, t, CY_PLANO.get(p['id'], CY))
    return im

def srt(tr, ruta):
    m = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
    with open(ruta, 'w', encoding='utf-8') as o:
        for i, (a, b, tz) in enumerate(tr): o.write(f'{i + 1}\n{m(max(0, a))} --> {m(b)}\n{" ".join(w for w, _, _ in tz)}\n\n')

faltan = []; _tr = None
def prepara():
    global _tr; _tr = pista()
def trabajo(f): n = len(faltan); return cuadro(f, _tr).tobytes(), len(faltan) > n

def main():
    tr = pista(); srt(tr, os.path.join(SAL, 'subtitulos_v0.2.srt')); n = round(E.TOTAL * E.FPS)
    if '--hoja' in sys.argv:
        ids = sys.argv[sys.argv.index('--hoja') + 1].split(','); fs = []
        for x in ids: pid, s = (x.split(':') + ['.5'])[:2]; p = E.PLANOS[pid]; fs.append((pid, min(p['b'] - 1, p['a'] + round(float(s) * E.FPS))))
        c = min(6, len(fs)); w = 300; h = w * 16 // 9; S = Image.new('RGB', (c * w, -(-len(fs) // c) * h))
        for i, (pid, f) in enumerate(fs): im = cuadro(f, tr).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 3), f'{pid} {f}', fill=(255, 0, 0)); S.paste(im, (i % c * w, i // c * h))
        S.save(os.path.join(SAL, 'hoja_montaje.png')); print('faltan', len(faltan)); return
    dst = os.path.join(SAL, 'in_this_town_v0.2_1080x1920.mp4' if FINAL else 'in_this_town_v0.2_preliminar_720x1280.mp4')
    q = subprocess.Popen([ffmpeg(), '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(E.FPS), '-i', '-', '-i', mezcla(),
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(E.TOTAL), '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    with multiprocessing.Pool(min(8, os.cpu_count() or 2), prepara) as pool:                    # los cuadros se componen en paralelo, por tandas para no llenar la memoria
        for a in range(0, n, 96):
            for f, (x, falta) in zip(range(a, n), pool.map(trabajo, range(a, min(n, a + 96)), chunksize=4)): q.stdin.write(x); falta and faltan.append(f)
    q.stdin.close(); assert q.wait() == 0; print('OK', dst, n, 'cuadros; faltan', len(faltan), faltan[:5])
if __name__ == '__main__': main()
