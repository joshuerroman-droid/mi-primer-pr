"""Linea de tiempo provisional del video v0.1 (30 fps). Se reajusta cuando exista la narracion real.

Cada plano define su duracion y los tiempos (en segundos, relativos al plano) de cada palabra
y de cada HUSS. Los subtitulos y los sonidos se generan desde aqui.
"""
FPS = 30

SHOTS = [
    dict(id='A', frames=105, words=[
        ('En', 0.30), ('esta', 0.48), ('ciudad,', 0.72), ('todo', 1.30), ('funciona', 1.55),
        ('con', 2.10), ('suscripción.', 2.28)], huss=[]),
    dict(id='B', frames=114, words=[
        ('Excepto', 0.25), ('yo.', 0.80), ('Huss,', 1.70), ('huss,', 2.25), ('huss.', 2.80)],
        huss=[1.70, 2.25, 2.80]),
    dict(id='C', frames=135, words=[
        ('Kevin', 0.25), ('solicitó', 0.60), ('los', 1.15), ('siete', 1.32), ('días', 1.65),
        ('de', 1.95), ('prueba', 2.08), ('gratuita.', 2.45), ('Huss,', 3.05), ('huss,', 3.55), ('huss.', 4.05)],
        huss=[3.05, 3.55, 4.05]),
]


def shot(sid):
    return next(s for s in SHOTS if s['id'] == sid)


def start_frame(sid):
    f = 0
    for s in SHOTS:
        if s['id'] == sid:
            return f
        f += s['frames']


def total_frames():
    return sum(s['frames'] for s in SHOTS)
