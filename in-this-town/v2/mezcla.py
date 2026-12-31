"""Mezcla de la v0.2: narracion + musica original + ambiente y efectos discretos, todo generado por codigo.
Uso: python mezcla.py   ->  out/v2/audio/{voz,musica,ambiente,efectos,mezcla}.wav
Receta medida en los videos de referencia: musica constante unos 16 dB bajo la voz y pocos efectos, pero claros.
     python mezcla.py --anterior   ->  out/v2/audio_anterior/: la mezcla de antes (requiere narracion.py --tono 1)
La musica es una composicion propia de 24 compases a 96 BPM (cuerda pulsada, bajo, marimba y escobillas suaves). Se calla en el
remate ("Preguntó si todavía...") para que el chiste caiga en silencio y solo vuelve en la tarjeta final."""
import os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import escaleta as E
SR = 48000; N = int(E.TOTAL * SR); ESTILO = '--anterior' not in sys.argv; OUT = os.path.join(ROOT, 'out', 'v2', 'audio' if ESTILO else 'audio_anterior'); rng = np.random.default_rng(24)
P = E.PLANOS
db = lambda x: 10 ** (x / 20)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def pon(buf, t, x, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, N - i)]
    if i < 0 or not len(x): return
    a = (pan + 1) * np.pi / 4; buf[i:i + len(x), 0] += x * g * np.cos(a) * 1.414; buf[i:i + len(x), 1] += x * g * np.sin(a) * 1.414
def caida(n, a, d): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)

# ------------------------------------------------------------------------------------ instrumentos
def cuerda(m, dur=1.2, brillo=.5, amort=.994):
    """cuerda pulsada (Karplus-Strong) con pua suave"""
    f = hz(m); L = int(round(SR / f - .5)); n = int(dur * SR); x = np.zeros(n); b = lp(rng.uniform(-1, 1, L * 2), 900 + 3800 * brillo)[L:]; x[:L] = b - b.mean()
    a = np.zeros(L + 2); a[0] = 1; a[L] = -amort * .5; a[L + 1] = -amort * .5
    y = lfilter([1.0], a, x); y *= np.minimum(1, (n - np.arange(n)) / (.08 * SR)); return y / (np.abs(y).max() + 1e-9)
def marimba(m, dur=.9):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .22) + .28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / .05)) * np.minimum(t / .002, 1)
def cajita(m, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .55) + .35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / .16) + .12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / .06)) * np.minimum(t / .001, 1)
def bajo(m, dur=.62): y = lp(cuerda(m, dur, .12, .992), 700); return y / np.abs(y).max()
def escobilla(dur=.09): n = int(dur * SR); return bp(rng.standard_normal(n), 4500, 11000) * caida(n, .012, .022)
def aro(): n = int(.06 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1700 * t) * .5 + bp(rng.standard_normal(n), 1200, 5200) * .5) * caida(n, .0005, .008)
def bombo(): n = int(.22 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-t * 32)) / SR) * caida(n, .003, .07)

def musica():
    """24 compases de 2,5 s. acorde -> (bajo, notas del arpegio)"""
    A = dict(Am=(45, (57, 60, 64, 67, 71)), D9=(38, (57, 60, 64, 66, 69)), C=(48, (60, 64, 67, 71, 74)), F=(41, (57, 60, 64, 65, 69)), E7=(40, (56, 59, 62, 64, 68)), G=(43, (59, 62, 65, 67, 69)))
    comp = 'Am D9 C G Am D9 Am D9 Am D9 F E7 Am D9 F E7 Am D9 Am D9 F E7'.split(); b = 60 / 96; s = b / 2; m = np.zeros((N, 2))
    patron = [(0, 0, 1), (1, 2, .6), (2, 3, .8), (3.5, 1, .55), (4.5, 2, .75), (5.5, 4, .65), (6.5, 3, .6), (7.5, 2, .45)]
    corta = E.PLANOS['Q1']['t'] - .02                                     # silencio antes del remate
    for c, ac in enumerate(comp):
        t0 = c * 4 * b; raiz, nt = A[ac]; flash = 4.75 <= t0 < 7.6; conf = 27 <= t0 < 42; fin = t0 >= 47
        for k, (q, j, v) in enumerate(patron):
            t = t0 + q * s + (.018 if int(q) % 2 else 0) + rng.uniform(-.006, .006)
            if t > corta - .25: continue
            if flash: pon(m, t, cajita(nt[j] + 24), .13 * v, .25 * (-1) ** k)
            else: pon(m, t, cuerda(nt[j], 1.1, .42 + .2 * v), .30 * v * (.8 if fin else 1), .22 * (-1) ** k)
        if not flash:
            for q, d, v in ((0, 0, 1), (3, 0, .6), (4, 7 if c % 2 else 12, .7), (7, 0 if c % 2 else 7, .45)):
                t = t0 + q * s
                if t < corta - .3 and not (fin and q in (3, 7)): pon(m, t, bajo(raiz + (d if raiz + d < 55 else d - 12)), .42 * v)
            for q in range(8):
                t = t0 + q * s + (.02 if q % 2 else 0)
                if t < corta - .1 and not (fin and q % 2): pon(m, t, escobilla(), (.075 if q % 2 else .05) * rng.uniform(.8, 1.1), .3)
            for q in (2, 6):
                if t0 + q * s < corta and not fin: pon(m, t0 + q * s, aro(), .06, -.25)
            for q in (0, 4.0) if not conf else (0, 3, 4, 7):
                if t0 + q * s < corta - .1 and not fin: pon(m, t0 + q * s, bombo(), .22 if not conf else .2)
        # motivo de marimba: tres notas, siempre igual de inexpresivo
        if c % 2 == 0 and not flash and c not in (2,):
            for q, n_, v in ((1, 76, 1), (2, 74, .8), (4, 69, .9)) if not conf else ((1, 76, 1), (2, 75, .8), (4, 72, .9)):
                if t0 + q * s < corta - .2: pon(m, t0 + q * s, marimba(n_), .12 * v, .1)
    ta = E.PLANOS['N1']['t']; st = (E.PLANOS['N1']['dur'] - .35) / 8            # nueve anos: una nota mas alta por ano
    for j, n_ in enumerate((57, 60, 62, 64, 67, 69, 72, 74, 76)): pon(m, ta + j * st, marimba(n_ + 12, .5), .10, -.4 + .1 * j)
    tf = E.PLANOS['FIN']['t']
    for j, n_ in enumerate((45, 57, 64, 71, 76)): pon(m, tf + j * .022, cuerda(n_, .95, .55, .997), .26 if j else .4, -.3 + .15 * j)
    ir = rng.standard_normal((int(1.0 * SR), 2)) * np.exp(-np.arange(int(1.0 * SR)) / SR / .24)[:, None]; ir = np.stack([bp(ir[:, k], 250, 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    rev = np.stack([fftconvolve(m[:, k], ir[:, k])[:N] for k in (0, 1)], 1); m = m + rev * .22
    a, z = int((corta - .02) * SR), int((corta + .18) * SR); g = np.ones(N); g[a:z] = np.linspace(1, 0, z - a); g[z:int(tf * SR)] = 0; m *= g[:, None]     # corte seco
    k = int(.35 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
    return m / np.abs(m).max()

# ------------------------------------------------------------------------------------ efectos
def tecla(fuerte=False):
    n = int(.16 * SR); t = np.arange(n) / SR; k = int(.011 * SR)
    x = bp(rng.standard_normal(n), 2300, 8500) * caida(n, .0004, .005) * .7
    y = np.zeros(n); y[k:] = bp(rng.standard_normal(n - k), 1000, 4600) * caida(n - k, .0004, .010) * .55
    g = np.sin(2 * np.pi * np.cumsum(55 + 110 * np.exp(-t * 22)) / SR) * caida(n, .001, .055) * (.9 if fuerte else .12); z = x + y + g; return z / np.abs(z).max()
def paso(): n = int(.12 * SR); z = lp(rng.standard_normal(n), 420) * caida(n, .002, .022) + .25 * bp(rng.standard_normal(n), 900, 3000) * caida(n, .004, .015); return z / np.abs(z).max()
def tono(f, dur, ar=(1,), d=.12): n = int(dur * SR); t = np.arange(n) / SR; z = sum(a * np.sin(2 * np.pi * f * (i + 1) * t) for i, a in enumerate(ar)) * caida(n, .004, d); return z / np.abs(z).max()
def hoja(): n = int(.09 * SR); z = bp(rng.standard_normal(n), 1800, 7500) * np.sin(np.linspace(0, np.pi, n)) ** 1.5; return z / np.abs(z).max()

def efectos():
    x = np.zeros((N, 2)); t = lambda p, s=0.0: P[p]['t'] + s
    for i in E.HITS:
        for h in E.HITS[i]: pon(x, h - .012, tecla(True), db(-19))       # la tecla Enter, debajo de la exhalacion y apenas antes
    for pid, per, v in (('C1', .66, -30), ('E1', .66, -31), ('O1', .70, -30)):  # pasos en cada apoyo
        k = 0
        while (k + .5) * per / 2 < P[pid]['dur']: pon(x, t(pid, (k + .5) * per / 2), paso(), db(v), .12 * (-1) ** k); k += 1
    for a in (.05, .19, .33, .5, .61, .78, .95, 1.09, 1.3, 1.44, 1.62, 1.8, 1.95, 2.13): pon(x, t('G1', a), tecla(), db(-31 + rng.uniform(-2, 1)), -.15)
    pon(x, t('E2', .12), tono(659, .7, (1, .3), .22), db(-31), .2); pon(x, t('E2', .42), tono(523, .8, (1, .3), .25), db(-31), .2)      # aviso del turno
    for a in (.35, 1.15): pon(x, t('H1', a), tono(988, .12, (1, .15), .06), db(-35), .3)                                              # monitor del hospital
    sw = E.pal(11, '24') - .04; pon(x, sw, hoja(), db(-26)); pon(x, sw + .02, tono(1319, .5, (1, .2), .12), db(-31))
    sk = E.pal(13, 'activado'); pon(x, sk, tecla(True), db(-20)); pon(x, sk + .05, tono(784, .25, (1, .2), .07), db(-29)); pon(x, sk + .14, tono(1047, .4, (1, .2), .1), db(-29))
    for a in [t('M1', .06)] + [h + .07 for h in E.HITS[16]]: pon(x, a, tono(196, .16, (1, .5, .33, .2), .07), db(-28)); pon(x, a + .11, tono(165, .22, (1, .5, .33, .2), .09), db(-28))
    st = (P['N1']['dur'] - .35) / 8
    for j in range(9): pon(x, t('N1', j * st), hoja(), db(-25), -.3 + .07 * j)
    return x

def soplo(dur=.32):
    """paso de aire para un cambio de escena"""
    n = int(dur * SR); u = np.linspace(0, 1, n); r = rng.standard_normal(n); z = bp(r, 500, 2500) * (1 - u) + bp(r, 1500, 8000) * u; z *= np.sin(np.pi * u) ** 1.6; return z / np.abs(z).max()
def freno():
    """el disco que se frena: la musica se corta de golpe"""
    n = int(.34 * SR); u = np.linspace(0, 1, n); f = 260 + 1500 * np.sin(np.pi * u) ** 2 * (1 - .4 * u); r = np.convolve(rng.standard_normal(n), np.ones(6) / 6, 'same')
    z = (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + r) * np.sin(np.pi * u) ** .6; z = bp(z, 400, 5200); return z / np.abs(z).max()
def grillo():
    n = int(.42 * SR); t = np.arange(n) / SR; z = np.sin(2 * np.pi * 4300 * t) * np.clip(np.sin(2 * np.pi * 28 * t), 0, 1) ** 2 * np.sin(np.pi * t / t[-1]); return z / np.abs(z).max()

def silencios():
    """tramos sin musica en la variante de estilo: desde la prohibicion hasta que Kevin activa la renovacion, y mientras nadie recuerda la contrasena"""
    return [(E.pal(12, 'prohibió') - .10, P['K1']['t']), (E.fin(14), P['N1']['t'])]
def efectos_estilo(x):
    for p in ('H1', 'C1', 'O1'): pon(x, P[p]['t'] - .20, soplo(), db(-23))                       # entra y sale el recuerdo; salto al presente
    pon(x, silencios()[0][0] - .22, freno(), db(-21))
    for k in (0, .5): pon(x, P['M1']['t'] + .02 + k, grillo(), db(-27), .3)
    for i in E.HITS:
        for h in E.HITS[i]: pon(x, h - .012, tecla(True), db(-21))                                # la tecla, por debajo del huss original
    return x

def ambiente():
    """fondo por escenario, con entradas y salidas cortas en cada corte"""
    r = lambda lo, hi: np.stack([bp(rng.standard_normal(N), lo, hi) for _ in (0, 1)], 1); norm = lambda y: y / np.sqrt((y ** 2).mean())
    tt = np.arange(N) / SR; calle = norm(r(90, 700)) * (1 + .3 * np.sin(2 * np.pi * .23 * tt))[:, None]; sala = norm(r(70, 380)); oficina = norm(r(110, 900))
    sil = np.clip(np.sin(2 * np.pi * 3.7 * tt) + np.sin(2 * np.pi * 2.3 * tt + 1) + .4 * np.sin(2 * np.pi * .7 * tt), 0, 2); voces = norm(r(220, 1100)) * sil[:, None]
    niv = dict(ciudad=((calle, -42),), cuarto=((sala, -48),), hospital=((sala, -46),), muni=((oficina, -46), (voces, -49)), concejo=((sala, -44), (voces, -51)), sala=((sala, -47),), marca=())
    x = np.zeros((N, 2)); f = int(.03 * SR)
    for p in P.values():
        a, z = int(p['t'] * SR), int((p['t'] + p['dur']) * SR); g = np.ones(z - a); g[:f] = np.linspace(0, 1, f); g[-f:] = np.linspace(1, 0, f)
        for s_, v in niv[p['esc']]: x[a:z] += s_[a:z] * db(v) * g[:, None]
        if p['esc'] == 'ciudad':                                                     # pajaros
            q = p['t'] + rng.uniform(.1, .5)
            while q < p['t'] + p['dur'] - .3:
                n = int(.09 * SR); u = np.arange(n) / SR; f0 = rng.uniform(3100, 4300); c = np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(2 * np.pi * 11 * u)) / SR) * np.sin(np.linspace(0, np.pi, n)) ** 2; pan = rng.uniform(-.8, .8)
                for k in range(rng.integers(2, 4)): pon(x, q + k * .12, c, db(-41), pan)
                q += rng.uniform(.7, 1.3)
        if p['esc'] == 'sala' and p['id'] != 'N1':                                   # reloj de pared: se oye en el silencio del remate
            q = np.ceil(p['t'] * 2) / 2
            while q < p['t'] + p['dur'] - .05: n = int(.03 * SR); pon(x, q, bp(rng.standard_normal(n), 1800, 5200) * caida(n, .0005, .005), db(-33 if int(q * 2) % 2 else -35), .35); q += .5
    return x

def acerca(v):
    """sube despacio, hasta 4 dB, las silabas dichas mas bajito. El cambio es lento (70 ms) para que no se oiga como distorsion"""
    w = int(.05 * SR); L = 10 * np.log10(np.convolve(v ** 2, np.ones(w) / w, 'same') + 1e-12); r = L - np.percentile(L[L > -50], 90)
    g = np.interp(r, [-46, -34, -24, -12, -5], [0, 3, 4, 1.5, 0]); h = np.hanning(int(.07 * SR)); return v * db(np.convolve(g, h / h.sum(), 'same'))

def voz():
    """narracion limpia -> ecualizacion leve y una compresion suave y lenta. Sin saturacion ni limitador: la voz conserva sus picos"""
    src = os.path.join(ROOT, 'assets/narracion_v2', 'narracion_v0.2.wav' if ESTILO else 'narracion_tono_original.wav'); dst = os.path.join(OUT, 'voz.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', 'aformat=sample_fmts=fltp,highpass=f=80,equalizer=f=260:t=q:w=1.0:g=-1,highshelf=f=6500:g=-1.5,'
                    'acompressor=threshold=-20dB:ratio=1.35:attack=25:release=300:knee=6dB:detection=rms', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', dst], check=True)
    v, _ = sf.read(dst); y = np.zeros(N); y[:min(N, len(v))] = v[:N]
    for l in E.L if ESTILO else ():                                     # el HUSS original no pasa por la cadena de la voz: ver huss()
        if l['text'] == 'huss': y[int((l['t0'] - .03) * SR):int(l['t1'] * SR)] = 0
    y = acerca(y); y *= (.72 if ESTILO else .62) / np.abs(y).max(); sf.write(dst, y.astype('f4'), SR, subtype='FLOAT'); return y

def huss(v):
    """efecto original entregado por el cliente, en estereo y sin procesar, 2.5 dB por encima de la voz"""
    h, _ = sf.read(os.path.join(ROOT, 'assets/huss/huss_x3.wav')); r = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)); h = h * r(v) / r(h) * db(2.5); x = np.zeros((N, 2))
    for i in E.HITS: k = int((E.ini(i) - .02) * SR); x[k:k + len(h)] += h
    return x

def main():
    os.makedirs(OUT, exist_ok=True); v = voz(); hu = huss(v) if ESTILO else np.zeros((N, 2)); m, fx, am = musica(), efectos(), ambiente()
    # la musica baja cuando hay voz y respira en las pausas
    act = np.convolve(np.abs(v), np.ones(960) / 960, 'same') > .012; k = int(.16 * SR); hab = np.convolve(np.convolve(act, np.ones(k) / k, 'same') > .05, np.ones(k) / k, 'same')
    g = db(-17) * (1 - hab) + db(-22) * hab
    if ESTILO: g = np.full(N, db(-22)); fx = efectos_estilo(fx)
    for i in (2, 10, 16): 
        for h in E.HITS[i]: a, z = int((h - .06) * SR), int((h + .22) * SR); g[a:z] *= .6
    for i, l in enumerate(E.L):                                         # la musica cede en la ultima silaba de cada frase, la mas facil de tapar
        if l['text'] != 'huss': a, z = int((l['t1'] - .40) * SR), int((l['t1'] + .05) * SR); g[a:z] *= .5
    g = np.convolve(g, np.ones(2400) / 2400, 'same'); g[int(P['FIN']['t'] * SR):] = db(-11)
    mm = m * g[:, None]; mix = v[:, None] * [1, 1] * .92 + hu * .92 + mm + fx + am
    for a, z in silencios() if ESTILO else (): mm[int(a * SR):int(z * SR)] = 0; mix = v[:, None] * [1, 1] * .92 + hu * .92 + mm + fx + am
    for n, x in (('huss', hu), ('musica', mm), ('efectos', fx), ('ambiente', am)): sf.write(os.path.join(OUT, n + '.wav'), x.astype('f4'), SR, subtype='FLOAT')
    sf.write(os.path.join(OUT, 'pre.wav'), mix.astype('f4'), SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(OUT, 'pre.wav'), '-af', 'volume=4.2dB,alimiter=limit=0.86:attack=5:release=120:level=disabled:latency=1', '-ar', str(SR), '-c:a', 'pcm_s16le', os.path.join(OUT, 'mezcla.wav')], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, 'mezcla.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]
    print(' '.join(r.split()))
    e = lambda x: 20 * np.log10(np.sqrt((x[hab > .9] ** 2).mean()) + 1e-9)
    print('con voz: voz %.1f dB, musica %.1f, efectos %.1f, ambiente %.1f' % (e(np.stack([v, v], 1)), e(mm), e(fx), e(am)))
if __name__ == '__main__': main()
