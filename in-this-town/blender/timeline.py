"""Linea de tiempo provisional del video v0.1 (30 fps). Se reajusta cuando exista la narracion real.

Cada plano define su duracion y los tiempos (en segundos, relativos al plano) de cada palabra
y de cada HUSS. Los subtitulos y los sonidos se generan desde aqui.
"""
FPS = 30

SHOTS = [
    # A: sin narracion generada todavia (la cuenta se quedo sin creditos); tiempos estimados.
    dict(id='A', frames=105, vo=None, vo_offset=0.30, words=[
        ('En', 0.30), ('esta', 0.48), ('ciudad,', 0.72), ('todo', 1.30), ('funciona', 1.55),
        ('con', 2.10), ('suscripción.', 2.28)], huss=[]),
    # B y C: tiempos medidos sobre la envolvente de la narracion real (out/audio/vo/vo_B|C.mp3)
    dict(id='B', frames=105, vo='vo_B.mp3', vo_offset=0.20, words=[
        ('Excepto', 0.23), ('yo.', 0.85), ('Huss,', 1.51), ('huss,', 1.99), ('huss.', 2.47)],
        huss=[1.55, 2.03, 2.51]),
    dict(id='C', frames=147, vo='vo_C.mp3', vo_offset=0.15, words=[
        ('Kevin', 0.27), ('solicitó', 0.59), ('los', 1.24), ('siete', 1.40), ('días', 1.72),
        ('de', 2.04), ('prueba', 2.20), ('gratuita.', 2.53), ('Huss,', 3.46), ('huss,', 3.90), ('huss.', 4.33)],
        huss=[3.50, 3.94, 4.37]),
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
