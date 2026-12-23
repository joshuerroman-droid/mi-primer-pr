"""Genera tomas por frase con Kokoro-82M (Apache-2.0), voz em_alex, fonemas es-419 (seseo).
Uso: python narracion_tomas.py <carpeta> <velocidad>. Requiere el entorno de voz (ver README)."""
import json, os, sys
import numpy as np, soundfile as sf, torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guion import LINES, spoken
from kokoro import KPipeline
from misaki import espeak

out, spd = sys.argv[1], float(sys.argv[2])
d = os.path.join(out, f'{spd:.2f}'); os.makedirs(d, exist_ok=True)
p = KPipeline(lang_code='e', repo_id='hexgrad/Kokoro-82M')
p.g2p = espeak.EspeakG2P(language='es-419')
meta = []
for i, l in enumerate(LINES):
    r = list(p('jus.' if l == 'huss' else spoken(l), voice='em_alex', speed=spd))
    assert len(r) == 1
    ps, a, dur = r[0].phonemes, r[0].audio.numpy(), r[0].pred_dur.numpy()
    sf.write(f'{d}/{i:02d}.wav', a, 24000)
    # inicio de cada palabra: suma de duraciones de fonemas (dur[0] es el simbolo de inicio)
    k = len(a) / 24000 / dur.sum(); t = np.concatenate([[0], np.cumsum(dur)]) * k
    starts = [t[j + 1] for j, c in enumerate(ps) if c.strip() and (j == 0 or ps[j - 1] == ' ')]
    n = 1 if l == 'huss' else len(l.split())
    meta.append(dict(i=i, ps=ps, n=n, starts=[round(float(x), 3) for x in starts], dur=len(a) / 24000))
    if len(starts) != n: print('OJO', i, n, len(starts), ps)
json.dump(meta, open(f'{d}/meta.json', 'w'), ensure_ascii=False, indent=0)
print(spd, 'ok', round(sum(m['dur'] for m in meta), 1))
