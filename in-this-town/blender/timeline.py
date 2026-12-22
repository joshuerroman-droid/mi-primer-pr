"""Linea de tiempo provisional del video v0.1 (30 fps). Se reajusta cuando exista la narracion real.

Cada plano define su duracion y los tiempos (en segundos, relativos al plano) de cada palabra
y de cada HUSS. Los subtitulos y los sonidos se generan desde aqui.
"""
FPS = 30

SHOTS = [
    # A: Kokoro + OpenVoice con el timbre de "Juan" (post/vo_line_a.py). Tiempos de Whisper.
    dict(id='A', frames=105, vo='vo_A.wav', vo_offset=0.30, words=[
        ('En', 0.30), ('esta', 0.56), ('ciudad,', 0.76), ('todo', 1.36), ('funciona', 1.50),
        ('con', 2.08), ('suscripción.', 2.36)], huss=[]),
    # B y C: Higgsfield (ElevenLabs, voz Juan). Tiempos de Whisper y de la envolvente; HUSS en la vocal.
    dict(id='B', frames=105, vo='vo_B.mp3', vo_offset=0.20, words=[
        ('Excepto', 0.20), ('yo.', 0.80), ('Huss,', 1.51), ('huss,', 1.99), ('huss.', 2.47)],
        huss=[1.55, 2.03, 2.51]),
    dict(id='C', frames=147, vo='vo_C.mp3', vo_offset=0.15, words=[
        ('Kevin', 0.27), ('solicitó', 0.47), ('los', 1.11), ('siete', 1.23), ('días', 1.55),
        ('de', 1.89), ('prueba', 2.05), ('gratuita.', 2.27), ('Huss,', 3.46), ('huss,', 3.90), ('huss.', 4.33)],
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
