"""Hoja con un cuadro de cada plano, su nombre, su tiempo y lo que dice la voz. Uso: python hoja_planos.py salida.jpg"""
import sys; sal = sys.argv[1]; sys.argv = sys.argv[:1]
import montaje as M, escaleta as E
from PIL import Image, ImageDraw, ImageFont
MIRA = dict(A1=.8, A2=1.0, B1=1.55, H1=1.5, H2=.9, C1=1.9, D1=.9, D2=1.1, E1=1.5, E2=1.0, F1=1.1, F2=1.2, G1=1.6, G2=.55, I1=1.9, J1=1.1, J2=1.1, K1=1.7, K2=.7, L1=1.3, L2=1.3, M1=1.2, M2=.9, N1=1.95, N2=1.6, O1=1.7, O2=1.1, P1=1.4, P2=1.6, Q1=.9, Q2=.9, R1=1.2, FIN=.6)
w, h, pie, c = 270, 480, 34, 8; ps = list(E.PLANOS.values()); r = -(-len(ps) // c); S = Image.new('RGB', (c * w, r * (h + pie)), (18, 18, 22)); d = ImageDraw.Draw(S); tr = M.pista()
for i, p in enumerate(ps):
    f = min(p['b'] - 1, p['a'] + round(MIRA[p['id']] * E.FPS)); x, y = i % c * w, i // c * (h + pie); S.paste(M.cuadro(f, tr).resize((w, h), Image.LANCZOS), (x, y))
    d.text((x + 8, y + h + pie / 2), f"{p['id']}  {int(p['t'] // 60)}:{p['t'] % 60:04.1f}", font=ImageFont.truetype(M.FUENTE, 18), fill=(245, 247, 250), anchor='lm')
S.save(sal, quality=88); print('faltan', len(M.faltan))
