"""Une las tomas elegidas en una sola narracion y saca los tiempos exactos de cada palabra.
Entrada: carpeta con las tomas de narracion_tomas.py. Salida: narracion_v0.2.wav y tiempos.json.
Aceleracion 1.09x con rubberband (conserva el tono). Las exhalaciones HUSS se hacen susurrando
la propia voz: se conserva la forma del tracto vocal (LPC) y se cambia la vibracion por aire."""
import json, os, subprocess, sys
import numpy as np, librosa, scipy.signal as ss, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guion import LINES
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/narracion_v2')
SR, RATE, GAP = 24000, 1.10, 0.15
TAKES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'tomas')
# toma (velocidad de Kokoro) por frase: la mas agil cuyo inicio no se recorta segun Whisper
PICK = {0: '1.20', 1: '1.12', 2: '1.12', 3: '1.12', 4: '1.20', 5: '1.12', 6: '1.20', 7: '1.27', 8: '1.27', 9: '1.20',
        10: '1.12', 11: '1.12', 12: '1.27', 13: '1.20', 14: '1.27', 15: '1.20', 16: '1.12', 17: '1.20', 18: '1.12',
        19: '1.12', 20: '1.20', 21: '1.20', 22: '1.00', 23: '1.12'}
# pausa ANTES de cada frase cuando no es la habitual de 0.15 s
PAUSE = {0: 0.12, 1: 0.26, 2: 0.18, 3: 0.28, 5: 0.18, 7: 0.42, 10: 0.18, 11: 0.28, 15: 0.34, 16: 0.2,
         17: 0.3, 18: 0.22, 19: 0.3, 22: 0.5, 23: 0.32}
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

def stretch(x):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'rubberband=tempo={RATE}:formant=preserved:pitchq=quality', '-f', 'f32le', '-'],
                       input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(p, '<f4').astype(float)

track, T, info = [], 0.0, []
def add(x):
    global T
    track.append(x); T += len(x) / SR
for i, l in enumerate(LINES):
    add(np.zeros(int(PAUSE.get(i, GAP) * SR)))
    sp = PICK.get(i, '1.12'); y, _ = sf.read(f'{TAKES}/{sp}/{i:02d}.wav')
    if l == 'huss':
        t0, hits = T, []
        for k, (amp, gap) in enumerate([(0.86, 0.13), (0.93, 0.13), (1.0, 0.0)]):
            h = huss(y * 1.0); hits.append(round(T + 0.03, 3)); add(h * 0.34 * amp); add(np.zeros(int(gap * SR)))
        info.append(dict(i=i, text='huss', t0=round(t0, 3), t1=round(T, 3), hits=hits,
                         words=[[w, h] for w, h in zip(('Huss,', 'huss,', 'huss.'), hits)]))
        continue
    m = json.load(open(f'{TAKES}/{sp}/meta.json'))[i]
    _, (a, b) = librosa.effects.trim(y, top_db=38); a = max(0, int(min(a, m['starts'][0] * SR)) - 500); b = min(len(y), b + 900)   # no comerse la consonante inicial
    x = y[a:b].copy(); f = 200; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    x = stretch(x)
    act = np.abs(x) > 0.02; x = np.tanh(x * 0.115 / np.sqrt(np.mean(x[act] ** 2)) * 1.1) / 1.1
    ws = [[w, round(T + max(0, s - a / SR) / RATE, 3)] for w, s in zip(l.split(), m['starts'])]
    t0 = T; add(x); info.append(dict(i=i, text=l, t0=round(t0, 3), t1=round(T, 3), words=ws))
v = np.concatenate(track)
sf.write(os.path.join(OUT, 'narracion_v0.2.wav'), librosa.resample(v, orig_sr=SR, target_sr=48000), 48000, subtype='PCM_16')
json.dump(info, open(os.path.join(HERE, 'tiempos.json'), 'w'), ensure_ascii=False, indent=1)
for x in info: print(x['i'], x['t0'], x['t1'], x['text'][:45])
