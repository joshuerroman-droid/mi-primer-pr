"""Genera tomas por frase con Kokoro-82M (Apache-2.0), voz em_alex, fonemas es-419 (seseo).
Uso: python narracion_tomas.py <carpeta> <velocidad> [frases, por ejemplo 20,21]. Requiere el entorno de voz (ver README)."""
import json, os, sys
import numpy as np, soundfile as sf, torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guion import LINES, spoken
from kokoro import KPipeline
from misaki import espeak

out, spd = sys.argv[1], float(sys.argv[2]); solo = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(len(LINES))
# frase previa que se genera junto y luego se descarta: sin ella Kokoro se come la «n» de «No llevaba»
CONTEXTO = {20: 'Vino a vernos. '}
d = os.path.join(out, f'{spd:.2f}'); os.makedirs(d, exist_ok=True)
p = KPipeline(lang_code='e', repo_id='hexgrad/Kokoro-82M')
p.g2p = espeak.EspeakG2P(language='es-419')
f_meta = f'{d}/meta.json'; meta = {m['i']: m for m in json.load(open(f_meta))} if os.path.exists(f_meta) else {}
for i in solo:
    l = LINES[i]; previo = CONTEXTO.get(i, '')
    r = list(p('jus.' if l == 'huss' else previo + spoken(l), voice='em_alex', speed=spd))
    assert len(r) == 1
    ps, a, dur = r[0].phonemes, r[0].audio.numpy(), r[0].pred_dur.numpy()
    # inicio de cada palabra: suma de duraciones de fonemas (dur[0] es el simbolo de inicio)
    k = len(a) / 24000 / dur.sum(); t = np.concatenate([[0], np.cumsum(dur)]) * k
    starts = [t[j + 1] for j, c in enumerate(ps) if c.strip() and (j == 0 or ps[j - 1] == ' ')]
    n = 1 if l == 'huss' else len(l.split())
    if previo:                                                    # se corta en la pausa, 0.2 s antes de la frase
        c = starts[-n] - 0.2; a = a[int(c * 24000):]; starts = [x - c for x in starts[-n:]]; f = 240; a[:f] = a[:f] * np.linspace(0, 1, f)
    sf.write(f'{d}/{i:02d}.wav', a, 24000)
    meta[i] = dict(i=i, ps=ps, n=n, starts=[round(float(x), 3) for x in starts], dur=len(a) / 24000)
    if len(starts) != n: print('OJO', i, n, len(starts), ps)
meta = [meta[i] for i in sorted(meta)]; json.dump(meta, open(f_meta, 'w'), ensure_ascii=False, indent=0)
print(spd, 'ok', round(sum(m['dur'] for m in meta), 1))
