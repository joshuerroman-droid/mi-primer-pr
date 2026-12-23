"""Arma comparacion_motores.jpg con las salidas de comparar_motores.py.
Uso: python hoja_motores.py <carpeta> <salida.jpg> P3:25.6,5.8,1.8,28.7 C1:28.9,7.6,13.3,17.8   (segundos por cuadro, en el orden de MOT)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/fuentes'); d, sal, filas = sys.argv[1], sys.argv[2], sys.argv[3:]
MOT = [('eevee_v01', 'Eevee, ajustes de la v0.1'), ('eevee_v02', 'Eevee, ajustes de la v0.2'), ('workbench', 'Workbench'), ('cycles', 'Cycles en CPU, 16 muestras')]
W, H, T = 540, 960, 96; a, b = ImageFont.truetype(F + '/Inter-Bold.otf', 27), ImageFont.truetype(F + '/Inter-Medium.otf', 25)
S = Image.new('RGB', (W * len(MOT), (H + T) * len(filas)), (18, 18, 22)); g = ImageDraw.Draw(S)
for j, fila in enumerate(filas):
    p, t = fila.split(':')
    for i, ((m, n), s) in enumerate(zip(MOT, t.split(','))):
        x, y = i * W, j * (H + T); g.text((x + 18, y + 14), n, font=a, fill=(255, 255, 255)); g.text((x + 18, y + 50), f'{s} s por cuadro'.replace('.', ','), font=b, fill=(255, 214, 64) if m == 'eevee_v02' else (190, 190, 200))
        S.paste(Image.open(f'{d}/{p}_{m}.png').convert('RGB').resize((W, H), Image.LANCZOS), (x, y + T))
S.save(sal, quality=86)
