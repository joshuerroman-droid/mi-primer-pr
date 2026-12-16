"""Sintetiza efectos de sonido y música original para el video (sin servicios externos).

Uso: python3 scripts/synth_audio.py
Crea archivos WAV en public/audio/.
"""
import os
import wave

import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "audio")
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, attack=0.002, decay=0.3):
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-6), 0, 1)
    return a * np.exp(-x / decay)


def lowpass(x, cutoff):
    # filtro de un polo, suficiente para dar cuerpo
    alpha = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def save(name, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


# ---------- efectos ----------

def tick():
    n = int(0.08 * SR)
    noise = rng.standard_normal(n)
    click = highpass(noise, 3000) * env(n, 0.0005, 0.006)
    body = np.sin(2 * np.pi * 1800 * t(0.08)) * env(n, 0.0005, 0.012)
    return norm(click * 0.6 + body * 0.5, 0.8)


def slam():
    d = 1.6
    n = int(d * SR)
    x = t(d)
    thud = np.sin(2 * np.pi * (55 + 60 * np.exp(-x * 25)) * x) * env(n, 0.001, 0.35)
    crack = lowpass(rng.standard_normal(n), 4000) * env(n, 0.0005, 0.04)
    metal = sum(np.sin(2 * np.pi * f * x) * env(n, 0.001, dd) * g
                for f, dd, g in [(311, 0.5, 0.25), (487, 0.4, 0.2), (743, 0.3, 0.15), (1123, 0.2, 0.1)])
    return norm(thud * 1.0 + crack * 0.7 + metal, 0.95)


def hit():
    d = 1.2
    n = int(d * SR)
    x = t(d)
    sub = np.sin(2 * np.pi * (40 + 80 * np.exp(-x * 18)) * x) * env(n, 0.001, 0.3)
    trans = lowpass(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.02)
    return norm(np.tanh(sub * 1.6) + trans * 0.5, 0.95)


def chime():
    d = 1.2
    n = int(d * SR)
    x = t(d)
    out = np.zeros(n)
    for start, f in [(0.0, 880.0), (0.07, 1318.5), (0.14, 1760.0)]:
        s = int(start * SR)
        m = n - s
        xx = x[:m]
        tone = (np.sin(2 * np.pi * f * xx) + 0.3 * np.sin(2 * np.pi * f * 2.01 * xx)) * env(m, 0.002, 0.35)
        out[s:] += tone
    sparkle = highpass(rng.standard_normal(n), 6000) * env(n, 0.01, 0.15) * 0.15
    return norm(out + sparkle, 0.7)


def counter():
    d = 3.2
    n = int(d * SR)
    out = np.zeros(n)
    pos = 0.0
    gap = 0.16
    k = 0
    while pos < d - 0.05:
        s = int(pos * SR)
        bl = int(0.025 * SR)
        f = 1200 + k * 25
        b = np.sin(2 * np.pi * f * t(0.025)) * env(bl, 0.001, 0.008)
        out[s:s + bl] += b[: n - s]
        pos += gap
        gap = max(0.035, gap * 0.93)
        k += 1
    return norm(out, 0.5)


def power_down():
    d = 1.8
    n = int(d * SR)
    x = t(d)
    f = 220 * np.exp(-x * 1.6) + 25
    phase = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((phase / (2 * np.pi)) % 1) - 1
    tone = lowpass(saw, 900) * np.clip(1 - x / d, 0, 1) ** 1.5
    zap = highpass(rng.standard_normal(n), 2000) * env(n, 0.001, 0.05) * 0.4
    return norm(tone + zap, 0.85)


def whoosh():
    d = 1.0
    n = int(d * SR)
    x = t(d)
    noise = rng.standard_normal(n)
    shape = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2
    bright = highpass(noise, 1500) * shape
    shimmer = np.sin(2 * np.pi * (2000 + 3000 * x) * x) * shape * 0.15
    return norm(bright * 0.6 + shimmer, 0.6)


# ---------- música (32 s, 120 BPM, La menor) ----------

def music():
    total = 35.0
    n = int(total * SR)
    out = np.zeros(n)
    beat = 0.5  # 120 BPM
    roots = [55.0, 55.0, 43.65, 49.0]  # La, La, Fa, Sol (graves)

    def add(sig, start):
        s = int(start * SR)
        if s >= n:
            return
        e = min(n, s + len(sig))
        out[s:e] += sig[: e - s]

    def bass_note(f, dur, gain):
        m = int(dur * SR)
        x = t(dur)
        ph = 2 * np.pi * f * x
        saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
        sig = lowpass(saw, 380) + 0.5 * np.sin(ph)
        return sig * env(m, 0.004, dur * 0.6) * gain

    def hat(gain):
        m = int(0.05 * SR)
        return highpass(rng.standard_normal(m), 7000) * env(m, 0.0005, 0.012) * gain

    def kick(gain):
        m = int(0.35 * SR)
        x = t(0.35)
        return np.sin(2 * np.pi * (45 + 90 * np.exp(-x * 30)) * x) * env(m, 0.001, 0.12) * gain

    # drone de fondo (0–16 s y 20–27 s)
    def drone(a, b, gain):
        d = b - a
        x = t(d)
        sig = (np.sin(2 * np.pi * 110 * x) + 0.6 * np.sin(2 * np.pi * 164.8 * x + 1)
               + 0.4 * np.sin(2 * np.pi * 220.5 * x)) * gain
        fade = np.minimum(1, np.minimum(x / 0.8, (d - x) / 0.3))
        add(lowpass(sig, 600) * fade, a)

    drone(0, 17, 0.05)
    drone(21.5, 28.4, 0.07)

    # 0–3 s: solo pulso suave
    for i in range(6):
        add(kick(0.25), i * beat)

    # 3–16 s: groove
    tt = 3.0
    i = 0
    while tt < 17.0 - 1e-6:
        bar = int((tt - 3.0) // 2) % 4
        f = roots[bar]
        add(bass_note(f, beat / 2 * 0.9, 0.22), tt)
        add(bass_note(f * 2, beat / 4 * 0.9, 0.08), tt + beat / 4)
        if i % 2 == 0:
            add(kick(0.5), tt)
        add(hat(0.12 if i % 2 else 0.07), tt + beat / 4)
        tt += beat / 2
        i += 1

    # 16–20 s: silencio total (lo pide el guion)

    # 20–27 s: vuelve más intensa con semicorcheas y subida
    tt = 21.5
    i = 0
    while tt < 28.4 - 1e-6:
        prog = (tt - 21.5) / 6.9
        f = roots[int((tt - 21.5) // 2) % 4]
        add(bass_note(f, beat / 4 * 0.9, 0.24 + 0.1 * prog), tt)
        if i % 4 == 0:
            add(kick(0.6), tt)
        add(hat(0.08 + 0.08 * prog), tt + beat / 8)
        tt += beat / 4
        i += 1
    # subida de ruido 22–24.5 s
    d = 2.5
    x = t(d)
    riser = highpass(rng.standard_normal(len(x)), 2500) * (x / d) ** 2 * 0.12
    add(riser, 23.8)

    # 29–32 s: cierre suave con acorde
    d = 3.6
    x = t(d)
    chord = sum(np.sin(2 * np.pi * f * x) for f in [220.0, 261.6, 329.6, 440.0]) * 0.05
    fade = np.minimum(1, np.minimum(x / 0.4, (d - x) / 0.8))
    add(lowpass(chord, 1500) * fade, 31.4)

    return norm(out, 0.8)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [("tick.wav", tick), ("slam.wav", slam), ("hit.wav", hit), ("chime.wav", chime),
                     ("counter.wav", counter), ("powerdown.wav", power_down), ("whoosh.wav", whoosh),
                     ("music.wav", music)]:
        save(name, fn())
        print("ok", name)
