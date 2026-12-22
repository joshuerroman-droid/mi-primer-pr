"""Sonido original sintetizado con numpy: efecto HUSS (golpe de aire + tecla Enter) y musica de fondo.

Uso: python post/audio.py   -> out/audio/sfx_huss.wav, out/audio/music.wav, out/audio/mix_sfx_music.wav
La narracion se toma de assets/narracion/ segun timeline.py (clips generados con Higgsfield, voz Juan).
Todo se genera por codigo: no hay muestras de terceros.
"""
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'blender'))
import timeline as TL  # noqa: E402

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out', 'audio')
rng = np.random.default_rng(7)


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def band(x, lo, hi):
    """Filtro pasabanda por FFT (suficiente para efectos cortos)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)


# ------------------------------------------------------------------ HUSS
def huss():
    """0.16 s de aire que sube + clic mecanico + golpe grave. El impacto ocurre en t = 0.16 s."""
    pre = int(0.16 * SR); post = int(0.35 * SR)
    # golpe de aire: ruido filtrado cuyo brillo y volumen suben hasta el impacto
    n = rng.standard_normal(pre + 4000)
    p = np.linspace(0, 1, pre)
    lowb, midb, highb = (band(n, 300, 1500)[2000:-2000], band(n, 900, 3500)[2000:-2000], band(n, 2500, 7000)[2000:-2000])
    whoosh = lowb * np.clip(1 - 2 * p, 0, 1) + midb * (1 - np.abs(2 * p - 1)) + highb * np.clip(2 * p - 1, 0, 1)
    whoosh *= np.linspace(0, 1, pre) ** 2.2 * 0.9
    # impacto
    t = np.arange(post) / SR
    click = band(rng.standard_normal(post), 2500, 9000) * env(post, 0.0005, 0.006) * 0.9
    clack = np.zeros(post); k = int(0.012 * SR)
    clack[k:] = band(rng.standard_normal(post - k), 1200, 5000) * env(post - k, 0.0005, 0.010) * 0.6
    f0 = 140 * np.exp(-t * 18) + 55
    thump = np.sin(2 * np.pi * np.cumsum(f0) / SR) * env(post, 0.001, 0.09) * 0.95
    body = band(rng.standard_normal(post), 150, 900) * env(post, 0.001, 0.04) * 0.4
    x = np.concatenate([whoosh, click + clack + thump + body])
    return x / np.abs(x).max() * 0.95, 0.16


# ------------------------------------------------------------------ musica
def pluck(freq, dur, vol=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) + 0.12 * np.sin(2 * np.pi * 3 * freq * t))
    return tone * env(n, 0.004, 0.18) * vol


def bass(freq, dur, vol=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.tanh(1.6 * np.sin(2 * np.pi * freq * t)) * env(n, 0.006, 0.35) * vol


def hat(dur=0.05, vol=0.08):
    n = int(dur * SR)
    return band(rng.standard_normal(n), 6000, 14000) * env(n, 0.001, 0.015) * vol


def music(seconds):
    """Loop original a 104 BPM: arpegio pulsado, bajo y charles, tono ligero y curioso."""
    bpm = 104; beat = 60 / bpm; step = beat / 2
    n = int(seconds * SR) + SR
    x = np.zeros(n)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    # progresion I - vi - IV - V en Do mayor, un compas cada acorde
    chords = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)]
    roots = [36, 33, 29, 31]
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    t = 0.0; bar = 0
    while t < seconds:
        ch = chords[bar % 4]
        for i, p in enumerate(pattern):
            s = int((t + i * step) * SR)
            note = pluck(midi(ch[p] + 12), 0.4, 0.16 if i % 2 else 0.2)
            x[s:s + len(note)] += note[:max(0, n - s)]
            h = hat(); x[s:s + len(h)] += h[:max(0, n - s)]
        for k in (0, 3, 4, 6):
            s = int((t + k * step) * SR)
            b = bass(midi(roots[bar % 4]), 0.45)
            x[s:s + len(b)] += b[:max(0, n - s)]
        t += 8 * step; bar += 1
    x = x[:int(seconds * SR)]
    return x / np.abs(x).max() * 0.8


def main():
    os.makedirs(OUT, exist_ok=True)
    total = TL.total_frames() / TL.FPS
    hs, lead = huss()
    write_wav(os.path.join(OUT, 'sfx_huss.wav'), hs)
    mus = music(total + 0.5)
    write_wav(os.path.join(OUT, 'music.wav'), mus)
    # mezcla: musica baja (bajo la narracion) que se silencia un instante en cada HUSS
    n = int(total * SR)
    mix = mus[:n] * 0.22
    duck = np.ones(n)
    hits = []
    for s in TL.SHOTS:
        t0 = TL.start_frame(s['id']) / TL.FPS
        hits += [t0 + h for h in s['huss']]
    for h in hits:
        a = int((h - 0.18) * SR); b = int((h + 0.30) * SR)
        duck[a:b] = np.minimum(duck[a:b], 0.15)
        s0 = int((h - lead) * SR)
        mix[s0:s0 + len(hs)] += hs[:n - s0] * 0.85
    k = int(0.03 * SR); duck = np.convolve(duck, np.ones(k) / k, 'same')
    mix = mix * 1.0
    music_ducked = mus[:n] * 0.22 * duck
    sfx = mix - mus[:n] * 0.22
    # narracion: cada clip entra en su plano segun timeline.py; la musica baja mientras hay voz
    voice = np.zeros(n)
    for s_ in TL.SHOTS:
        if not s_.get('vo'):
            continue
        p = os.path.join(ROOT, 'assets', 'narracion', s_['vo'])
        if not os.path.exists(p):
            print('falta', p); continue
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                             capture_output=True, check=True).stdout
        v = np.frombuffer(raw, '<i2').astype(float) / 32768
        # mismo volumen percibido para las tres voces (vienen de motores distintos): RMS de la parte hablada
        act = np.convolve(np.abs(v), np.ones(480) / 480, 'same') > 0.01
        v = v * (0.11 / (np.sqrt(np.mean(v[act] ** 2)) + 1e-9))
        v = np.tanh(v * 1.2) / 1.2                     # limita picos sin recortar
        a = int((TL.start_frame(s_['id']) / TL.FPS + s_['vo_offset']) * SR)
        voice[a:a + len(v)] += v[:max(0, n - a)]
    vact = np.convolve(np.abs(voice) > 0.02, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same') > 0.02
    vduck = np.convolve(np.where(vact, 0.55, 1.0), np.ones(int(0.08 * SR)) / int(0.08 * SR), 'same')
    final = music_ducked * vduck + sfx * 0.8 + voice
    final = final / (np.abs(final).max() + 1e-9) * 0.89   # pico a -1 dBFS
    # fundido de salida
    fo = int(0.6 * SR); final[-fo:] *= np.linspace(1, 0, fo)
    write_wav(os.path.join(OUT, 'mix_sfx_music.wav'), final)
    with open(os.path.join(OUT, 'huss_times.txt'), 'w') as f:
        f.write('\n'.join(f'{h:.3f}' for h in hits))
    print('HUSS en', [round(h, 2) for h in hits], 'duracion', round(total, 2))


if __name__ == '__main__':
    main()
