"""Carteles, pantallas y credenciales de la v0.2 (PIL). Estilo web y papel comun, sin interfaz futurista."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B, M = '/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
K = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
MARCA = os.path.join(ROOT, 'assets/marca/Unbounded-ExtraBold.ttf')
F = lambda p, s: ImageFont.truetype(p, s)
INK = (30, 34, 44)

def _t(d, xy, s, font, size, fill, maxw=None, anchor='mm'):
    f = F(font, size)
    while maxw and d.textlength(s, font=f) > maxw:
        size -= 2; f = F(font, size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def cartel(lineas, wh, bg, borde=None):
    """lineas: (texto, y 0..1, tamano, color, fuente)"""
    W, H = wh; im = Image.new('RGB', wh, bg); d = ImageDraw.Draw(im)
    if borde: d.rectangle([10, 10, W - 11, H - 11], outline=borde, width=10)
    for s, y, sz, c, f in lineas: _t(d, (W / 2, H * y), s, f, sz, c, W * 0.86)
    return im

def web(titulo, color=(28, 74, 140)):
    im = Image.new('RGB', (960, 600), (244, 246, 250)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 960, 92], fill=color); _t(d, (40, 46), titulo, B, 38, (255, 255, 255), 880, 'lm')
    return im, d

def vagod(vertical=True):
    wh = (600, 840) if vertical else (900, 420); W, H = wh
    im = Image.new('RGB', wh, (11, 11, 15)); d = ImageDraw.Draw(im)
    _t(d, (W / 2, H * .46), 'vaGOD', MARCA, 150, (245, 247, 250), W * .8)
    d.rectangle([W * .1, H * .62, W * .9, H * .62 + 14], fill=(123, 44, 255)); d.rectangle([W * .1, H * .62, W * .34, H * .62 + 14], fill=(166, 255, 0))
    return im

def dibujar(k):
    if k == 'banca': return cartel([('BANCA', .27, 120, (255, 255, 255), K), ('Plan Básico', .55, 70, (255, 235, 170), B), ('5 min al día', .78, 62, (255, 255, 255), M)], (640, 480), (32, 92, 78), (255, 255, 255))
    if k == 'cruce': return cartel([('CRUZAR', .25, 116, INK, K), ('solo con', .52, 58, INK, M), ('plan activo', .74, 84, (190, 40, 40), B)], (560, 560), (250, 205, 70), INK)
    if k == 'arbol': return cartel([('SOMBRA', .32, 110, (255, 255, 255), K), ('se renueva cada mes', .7, 56, (235, 245, 235), M)], (620, 360), (46, 110, 60), (255, 255, 255))
    if k == 'acceso': return cartel([('ACCESO A LA CIUDAD', .26, 96, (255, 255, 255), K), ('Menores de 25: gratis', .70, 74, (255, 226, 110), B)], (1200, 400), (28, 74, 140), (255, 255, 255))
    if k == 'madre': return cartel([('PROMOCIÓN', .22, 110, (255, 255, 255), K), ('DÍA DE LA MADRE', .5, 110, (255, 240, 170), K), ('Nace hoy y entra gratis', .79, 62, (255, 255, 255), B)], (1100, 520), (205, 72, 112), (255, 255, 255))
    if k == 'promo': return cartel([('EN', .25, 90, (255, 255, 255), K), ('PROMOCIÓN', .62, 100, (255, 255, 255), K)], (520, 260), (214, 48, 48), (255, 255, 255))
    if k == 'manana':
        im = cartel([('MAÑANA', .14, 100, (255, 255, 255), K), ('25', .54, 330, INK, K), ('Vence el acceso', .88, 54, (190, 40, 40), B)], (560, 680), (250, 249, 244)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 560, 170], fill=(201, 60, 60)); _t(d, (280, 88), 'MAÑANA', K, 96, (255, 255, 255)); d.ellipse([70, 215, 490, 545], outline=(201, 40, 40), width=14); return im
    if k == 'turno':
        im = Image.new('RGB', (900, 520), (22, 26, 34)); d = ImageDraw.Draw(im)
        _t(d, (225, 90), 'ATENDIENDO', B, 52, (170, 180, 195)); _t(d, (225, 270), '3', K, 230, (120, 230, 130)); _t(d, (675, 90), 'SU TURNO', B, 52, (170, 180, 195)); _t(d, (675, 270), '847', K, 210, (255, 205, 80))
        d.line([450, 50, 450, 390], fill=(60, 66, 80), width=4); _t(d, (450, 455), 'Premium: sin espera', M, 46, (235, 235, 235)); return im
    if k.startswith('dni'):
        im = Image.new('RGB', (960, 600), (233, 240, 246)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 960, 120], fill=(28, 74, 140)); _t(d, (480, 60), 'CREDENCIAL DE CIUDADANO', K, 56, (255, 255, 255), 880)
        d.rounded_rectangle([40, 160, 330, 540], 18, fill=(205, 222, 236)); d.rounded_rectangle([105, 235, 265, 385], 26, fill=(240, 196, 155)); d.rectangle([105, 225, 265, 270], fill=(58, 42, 30))
        d.polygon([(185, 170), (150, 228), (220, 228)], fill=(233, 78, 119)); d.rounded_rectangle([80, 400, 290, 540], 12, fill=(232, 122, 44)); d.rectangle([150, 300, 166, 330], fill=INK); d.rectangle([204, 300, 220, 330], fill=INK); d.line([165, 355, 207, 355], fill=INK, width=5)
        _t(d, (380, 195), 'KEVIN', K, 84, INK, None, 'lm'); _t(d, (380, 290), 'EDAD', B, 50, (110, 116, 128), None, 'lm'); e = k[3:]
        _t(d, (380, 430), e, K, 240, (46, 140, 70) if e == '24' else (190, 40, 40), None, 'lm'); _t(d, (925, 290), 'Prueba activa' if e == '24' else 'Vence mañana', B, 40, INK, 330, 'rm'); return im
    if k == 'informe':
        im, d = web('Municipalidad  ·  Registro de cambios'); _t(d, (60, 160), 'Kevin', K, 60, INK, None, 'lm')
        for j, (a, b_) in enumerate((('Edad anterior', '25'), ('Edad actual', '24'), ('Costo', 'gratis'))):
            _t(d, (60, 270 + j * 95), a, M, 48, INK, None, 'lm'); _t(d, (880, 270 + j * 95), b_, K, 62, (190, 40, 40), None, 'rm')
        return im
    if k == 'prohibido': return cartel([('PRUEBAS', .20, 130, INK, K), ('GRATUITAS', .36, 130, INK, K), ('PROHIBIDAS', .62, 130, (200, 30, 30), K), ('Atte. El alcalde', .87, 56, INK, M)], (720, 900), (250, 246, 232), (200, 30, 30))
    if k in ('renov0', 'renov1'):
        on = k[-1] == '1'; im, d = web('Mis suscripciones', (52, 58, 72)); _t(d, (60, 180), 'Cumpleaños de Kevin', K, 66, INK, None, 'lm'); _t(d, (60, 300), 'Renovación automática', B, 52, INK, None, 'lm')
        d.rounded_rectangle([700, 260, 860, 340], 40, fill=(46, 164, 79) if on else (170, 175, 184)); x = 820 if on else 740; d.ellipse([x - 33, 267, x + 33, 333], fill=(255, 255, 255))
        d.rounded_rectangle([60, 420, 900, 530], 18, fill=(221, 243, 226) if on else (232, 234, 238)); _t(d, (480, 475), 'ACTIVADA  ·  24 años' if on else 'Desactivada', B, 54, (30, 110, 52) if on else (110, 114, 122)); return im
    if k.startswith('clave'):
        n = k[5:]; im, d = web('Cumpleaños de Kevin  ·  Desactivar', (52, 58, 72)); _t(d, (480, 175), 'Contraseña', B, 56, INK)
        d.rounded_rectangle([170, 230, 790, 330], 16, fill=(255, 255, 255), outline=(200, 40, 40) if n else (150, 156, 168), width=6); _t(d, (480, 285), '• • • • • • • •' if n else '', K, 60, INK)
        if n: d.rounded_rectangle([110, 385, 850, 545], 18, fill=(200, 40, 40)); _t(d, (480, 435), 'CONTRASEÑA INCORRECTA', K, 54, (255, 255, 255), 700); _t(d, (480, 505), f'Intento {n}', B, 44, (255, 255, 255))
        return im
    if k.startswith('anio'): 
        im = Image.new('RGB', (560, 560), (250, 249, 244)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 560, 150], fill=(28, 74, 140)); _t(d, (280, 76), 'AÑO', K, 100, (255, 255, 255)); _t(d, (280, 350), k[4:], K, 330, INK); return im
    if k == 'vela24':
        im = Image.new('RGBA', (300, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((150, 130), '24', font=F(K, 220), fill=(255, 214, 64, 255), anchor='mm', stroke_width=14, stroke_fill=(200, 60, 90, 255)); return im
    if k == 'sol': return cartel([('SOL', .27, 130, INK, K), ('Incluido en', .57, 60, INK, M), ('Plan Premium', .78, 74, (28, 74, 140), B)], (620, 500), (250, 205, 70), INK)
    if k == 'foto':                                              # retrato anual de Kevin: la foto sale de un render del propio proyecto
        im = Image.new('RGB', (420, 500), (92, 60, 36)); d = ImageDraw.Draw(im); d.rectangle([24, 24, 395, 475], fill=(250, 247, 238))
        f = Image.open(os.path.join(ROOT, 'assets/propios/foto_kevin.png')).convert('RGB').resize((320, 330)); im.paste(f, (50, 50)); _t(d, (210, 428), '24', K, 84, INK); return im
    if k == 'vagod_v': return vagod(True)
    if k == 'vagod_h': return vagod(False)
    raise KeyError(k)

def ruta(k):
    p = os.path.join(ROOT, 'out', '_tmp', f'g_{k}.png'); os.makedirs(os.path.dirname(p), exist_ok=True)
    t = f'{p}.{os.getpid()}.png'; dibujar(k).save(t); os.replace(t, p); return p
if __name__ == '__main__':
    ks = ['banca', 'cruce', 'arbol', 'acceso', 'madre', 'promo', 'manana', 'turno', 'dni25', 'dni24', 'informe', 'prohibido', 'renov0', 'renov1', 'clave', 'clave14', 'anio9', 'vela24', 'vagod_v', 'vagod_h']
    S = Image.new('RGB', (5 * 300, 4 * 300), (90, 90, 90))
    for i, k in enumerate(ks):
        im = dibujar(k).convert('RGBA'); im.thumbnail((290, 290)); S.paste(im, (i % 5 * 300 + 5, i // 5 * 300 + 5), im)
    S.save(os.path.join(ROOT, 'out', '_tmp', 'hoja_graficos.png'))
