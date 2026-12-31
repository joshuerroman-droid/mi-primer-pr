"""Une las tomas elegidas en una sola narracion y saca los tiempos exactos de cada palabra.
Entrada: carpeta con las tomas de narracion_tomas.py. Salida: narracion_v0.2.wav y tiempos.json.
Aceleracion 1.10x con rubberband.
Si ya existe tiempos.json, cada frase conserva su inicio, porque los cortes del video ya renderizado
dependen de el. Con --libre se calculan de nuevo.
El tono sube 1.3 veces, como en los videos «In this town» al acelerar un clip sin conservar el tono.
El HUSS es el efecto original que entrego el cliente (assets/huss): un grupo de tres, sin cambiarle tono ni velocidad.
--tono 1 hace la version anterior (tono original y HUSS de aire) en narracion_tono_original.wav, sin tocar la principal."""
import json, os, subprocess, sys
import numpy as np, librosa, scipy.signal as ss, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guion import LINES
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/narracion_v2')
SR, RATE, GAP = 24000, 1.10, 0.15
COLA = {8: 7, 23: 5}                                 # frase: dB que se le suben a la ultima silaba
VIVAS = {19: 1.16, 22: 1.18}                   # frases que se aceleran un poco mas: la toma lenta es la unica con el inicio limpio
GOLPES = (.03, .24, .43)                      # inicio de cada huss dentro del grupo original
X3 = os.path.join(HERE, '../assets/huss/huss_x3.wav'); HUSS_DB = 2.5      # dB sobre la voz, como en los videos de referencia
NIVEL = .10                                   # volumen medio de cada frase
TONO = float(sys.argv.pop(sys.argv.index('--tono') + 1)) if '--tono' in sys.argv else 1.3
ARG = [a for a in sys.argv[1:] if a not in ('--libre', '--tono')]; TAKES = ARG[0] if ARG else os.path.join(OUT, 'tomas'); F_T = os.path.join(HERE, 'tiempos.json')
ANCLA = {x['i']: x['t0'] for x in json.load(open(F_T, encoding='utf-8'))} if os.path.exists(F_T) and '--libre' not in sys.argv else {}
# toma (velocidad de Kokoro) por frase: la mas agil cuyo inicio no se recorta segun Whisper
PICK = {0: '1.20', 1: '1.12', 2: '1.12', 3: '1.12', 4: '1.20', 5: '1.12', 6: '1.20', 7: '1.27', 8: '1.27', 9: '1.20',
        10: '1.12', 11: '1.12', 12: '1.27', 13: '1.20', 14: '1.27', 15: '1.20', 16: '1.12', 17: '1.20', 18: '1.12',
        19: '1.12', 20: '1.00', 21: '1.27', 22: '1.12', 23: '1.27', 24: '1.12'}
# a velocidad alta Kokoro casi borra la «s» final: se toma de la misma frase dicha mas lento y cae en la pausa que sigue
ESE = {4: '1.12', 12: '1.12'}
# pausa ANTES de cada frase cuando no es la habitual de 0.15 s
PAUSE = {0: 0.12, 1: 0.26, 2: 0.18, 3: 0.28, 5: 0.18, 7: 0.42, 10: 0.18, 11: 0.28, 15: 0.34, 16: 0.2,
         17: 0.3, 18: 0.22, 19: 0.3, 22: 0.32, 23: 0.28, 24: 0.28}
rng = np.random.default_rng(4)

def whisper(y):
    """voz -> susurro: LPC por ventanas con ruido como excitacion."""
    n, h, o = 720, 180, 26; w = np.hanning(n); out = np.zeros(len(y) + n)
    y = np.append(y[0], y[1:] - 0.9 * y[:-1]); noise = rng.standard_normal(len(y) + n)
    for a in range(0, len(y) - n, h):
        fr = y[a:a + n] * w; e = np.sqrt(np.mean(fr ** 2))
        if e < 1e-4: continue
        s = ss.lfilter([1], librosa.lpc(fr + 1e-6 * noise[:n], order=o), noise[a:a + n]) * w
        out[a:a + n] += s / (np.sqrt(np.mean(s ** 2)) + 1e-9) * e
    return out[:len(y)]

def huss(y):
    y, _ = librosa.effects.trim(y, top_db=32)
    b = whisper(y); b = librosa.effects.time_stretch(b, rate=len(b) / SR / 0.25)
    sos = ss.butter(2, [260, 7000], 'band', fs=SR, output='sos'); b = ss.sosfilt(sos, b)
    n = len(b); t = np.linspace(0, 1, n)
    env = np.minimum(t / 0.10, 1) * np.clip((1 - t) / 0.45, 0, 1) ** 0.8     # ataque rapido, salida de aire
    b *= env; return b / np.abs(b).max()

def stretch(x, rate=RATE):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'rubberband=tempo={rate}:pitch={TONO}:formant={"preserved" if TONO == 1 else "shifted"}:pitchq=quality', '-f', 'f32le', '-'],
                       input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(p, '<f4').astype(float)

def sonoro(v):
    """ultimo punto con cuerdas vocales antes de la consonante final"""
    w = 240; g, a = (ss.sosfilt(ss.butter(4, f, t, fs=SR, output='sos'), v) for f, t in ((900, 'low'), (3500, 'high')))
    r = lambda x, k: np.sqrt(np.mean(x[k:k + w] ** 2)) + 1e-9
    e = librosa.effects.trim(v, top_db=45)[1][1]; pk = max(r(g, k) for k in range(max(0, e - 9600), e - w, w)); k = e - w
    while r(g, k) < pk * .16 or r(a, k) > r(g, k): k -= 60
    return k + w // 2

def ese_final(y, q):
    """pega en y la «s» final de q: empalme de 10 ms en la ultima vocal, alineado por periodo de la voz"""
    a, b, n = sonoro(y), sonoro(q), 240; ref = y[a - n:a]
    j = max(range(-120, 121), key=lambda j: np.dot(ref, q[b + j - n:b + j]) / (np.linalg.norm(q[b + j - n:b + j]) + 1e-9)); b += j
    g = np.clip(np.sqrt(np.mean(ref ** 2) / (np.mean(q[b - n:b] ** 2) + 1e-12)), .7, 1.4); u = np.linspace(0, 1, n); cola = q[b - n:].copy()
    cola *= g + (1 - g) * np.clip(np.arange(len(cola)) / 960, 0, 1)                    # la vocal iguala el volumen; la «s» queda como se dijo
    return np.concatenate([y[:a - n], ref * (1 - u) + cola[:n] * u, cola[n:]])

pista, T, info = np.zeros(int(70 * SR)), 0.0, []
def add(x, avanza=None):
    global T
    k = int(round(T * SR)); pista[k:k + len(x)] += x; T += (len(x) if avanza is None else avanza) / SR
for i, l in enumerate(LINES):
    T = ANCLA.get(i, T + PAUSE.get(i, GAP))
    sp = PICK.get(i, '1.12'); y, _ = sf.read(f'{TAKES}/{sp}/{i:02d}.wav')
    if l == 'huss':
        t0, hits = T, []
        if TONO != 1: hits = [round(T + g, 3) for g in GOLPES]; T += 1.01          # el grupo dura 0.66 s; el resto es pausa
        else:
            for k, (amp, gap) in enumerate([(0.86, 0.13), (0.93, 0.13), (1.0, 0.0)]):
                hits.append(round(T + 0.03, 3)); add(huss(y * 1.0) * 0.34 * amp * NIVEL / .115, int(.25 * SR)); add(np.zeros(int(gap * SR)))
        info.append(dict(i=i, text='huss', t0=round(t0, 3), t1=round(T, 3), hits=hits,
                         words=[[w, h] for w, h in zip(('Huss,', 'huss,', 'huss.'), hits)]))
        continue
    m = json.load(open(f'{TAKES}/{sp}/meta.json'))[i]
    _, (a, b) = librosa.effects.trim(y, top_db=38); a = max(0, int(min(a, m['starts'][0] * SR)) - 500); b = min(len(y), b + 900)   # no comerse la consonante inicial
    if i == 20: a = int((m['starts'][0] - 0.0506) * SR)                 # toma con frase previa (ver narracion_tomas.py): empieza en la «n»
    n0 = b - a
    if i in ESE:
        q, _ = sf.read(f'{TAKES}/{ESE[i]}/{i:02d}.wav'); y = ese_final(y, q); b = min(len(y), librosa.effects.trim(y, top_db=38)[1][1] + 900)
    x = y[a:b].copy(); f = 200; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    v_ = VIVAS.get(i, RATE); x = stretch(x, v_)
    act = np.abs(x) > 0.02; x = x * NIVEL / np.sqrt(np.mean(x[act] ** 2))          # volumen parejo entre frases, sin saturar
    if i in COLA:                                                       # final de frase que Kokoro deja caer: sube poco a poco
        k = min(len(x), int(.34 * SR)); x[-k:] *= 10 ** (COLA[i] * np.clip(np.arange(k) / (.16 * SR), 0, 1) / 20)
    ws = [[w, round(T + max(0, s - a / SR) / v_, 3)] for w, s in zip(l.split(), m['starts'])]
    t0 = T; add(x, len(x) * n0 // (b - a)); info.append(dict(i=i, text=l, t0=round(t0, 3), t1=round(T, 3), words=ws))
v = pista[:int(np.ceil((T + .05) * SR))]
v = librosa.resample(v, orig_sr=SR, target_sr=48000)
if TONO != 1:                                                               # el efecto entra a 48 kHz, despues de procesar la voz
    h = sf.read(X3)[0].mean(1); h *= NIVEL * 10 ** (HUSS_DB / 20) / np.sqrt(np.mean(h[np.abs(h) > .02] ** 2))
    for x in info:
        if x['text'] == 'huss': k = int((x['t0'] - .02) * 48000); v[k:k + len(h)] += h[:len(v) - k]
sf.write(os.path.join(OUT, 'narracion_tono_original.wav' if TONO == 1 else 'narracion_v0.2.wav'), v, 48000, subtype='PCM_16')
if TONO != 1: json.dump(info, open(os.path.join(HERE, 'tiempos.json'), 'w'), ensure_ascii=False, indent=1)
for x in info: print(x['i'], x['t0'], x['t1'], x['text'][:45])
