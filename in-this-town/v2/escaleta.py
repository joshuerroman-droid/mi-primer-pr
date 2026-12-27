"""Escaleta de la v0.2: los cortes salen de la narracion real (tiempos.json)."""
import json, os
FPS = 30
TOTAL = 60.0
L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tiempos.json'), encoding='utf-8'))
def ini(i): return L[i]['t0']
def fin(i): return L[i]['t1']
def pal(i, w): return next(t for x, t in L[i]['words'] if x.lower().startswith(w.lower()))
HITS = {i: L[i]['hits'] for i in (2, 10, 16, 24)}
# (plano, escenario, inicio, (zoom_ini, zoom_fin), centro del zoom)
P = [
    ('A1', 'ciudad', 0.0, None), ('A2', 'ciudad', pal(0, 'funciona') - 0.08, (1.0, 1.07)),
    ('B1', 'cuarto', ini(1) - 0.14, (1.0, 1.05)),
    ('H1', 'hospital', ini(3) - 0.16, (1.0, 1.05)), ('H2', 'hospital', pal(3, 'promoción') - 0.06, (1.0, 1.09)),
    ('C1', 'ciudad', ini(4) - 0.08, (1.0, 1.06)),
    ('D1', 'cuarto', ini(5) - 0.10, (1.0, 1.09)), ('D2', 'cuarto', ini(6) - 0.08, (1.06, 1.0)),
    ('E1', 'muni', ini(7) - 0.18, None), ('E2', 'muni', pal(7, 'modificar') - 0.06, (1.0, 1.07)),
    ('F1', 'muni', ini(8) - 0.08, (1.0, 1.07)), ('F2', 'muni', pal(8, 'exclusiva') - 0.06, (1.0, 1.08)),
    ('G1', 'muni', ini(9) - 0.08, None), ('G2', 'muni', ini(10) - 0.14, (1.0, 1.04)),
    ('I1', 'muni', ini(11) - 0.16, (1.0, 1.07)),
    ('J1', 'muni', ini(12) - 0.08, (1.0, 1.08)), ('J2', 'muni', pal(12, 'prohibió') - 0.10, (1.07, 1.0)),
    ('K1', 'sala', ini(13) - 0.08, (1.0, 1.07)), ('K2', 'sala', pal(13, 'automática') - 0.05, (1.0, 1.05)),
    ('L1', 'concejo', ini(14) - 0.08, (1.0, 1.08)), ('L2', 'concejo', pal(14, 'extraordinaria') - 0.05, None),
    ('M1', 'concejo', ini(15) - 0.20, (1.0, 1.06)), ('M2', 'concejo', ini(16) - 0.14, (1.0, 1.03)),
    ('N1', 'sala', ini(17) - 0.16, (1.0, 1.04)), ('N2', 'sala', ini(18) - 0.10, (1.0, 1.08)),
    ('O1', 'ciudad', ini(19) - 0.16, (1.0, 1.06)), ('O2', 'ciudad', ini(20) - 0.08, None),
    ('P1', 'sala', ini(21) - 0.08, (1.0, 1.05)), ('P2', 'sala', ini(22) - 0.20, (1.0, 1.06)),
    ('Q1', 'sala', ini(23) - 0.10, (1.0, 1.05)), ('Q2', 'sala', pal(23, 'alguna') - 0.05, (1.0, 1.06)),
    ('R1', 'sala', ini(24) - 0.16, (1.0, 1.03)), ('FIN', 'marca', fin(24) + 0.45, None),
]
PLANOS = {}
for k, (pid, esc, t, z) in enumerate(P):
    a = round(t * FPS); b = round((P[k + 1][2] if k + 1 < len(P) else TOTAL) * FPS)
    PLANOS[pid] = dict(id=pid, esc=esc, a=a, b=b, t=a / FPS, dur=(b - a) / FPS, zoom=z)
def zoom(d, t):
    """zoom suave del plano en el tiempo t (1.0 = encuadre original)"""
    if not d['zoom']: return 1.0
    u = min(1.0, max(0.0, t / d['dur'])); u = u * u * (3 - 2 * u) * .5 + u * .5
    return d['zoom'][0] + (d['zoom'][1] - d['zoom'][0]) * u
if __name__ == '__main__':
    for p in PLANOS.values(): print(p['id'], p['esc'], p['a'], p['b'], round(p['dur'], 2))
