"""Hoja de control: python hoja.py salida.png ancho_miniatura a.png b.png ..."""
import sys, os
from PIL import Image, ImageDraw
o, w, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; h = w * 16 // 9; c = min(6, len(fs)); r = -(-len(fs) // c)
S = Image.new('RGB', (c * w, r * h)); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    S.paste(Image.open(f).convert('RGB').resize((w, h)), (i % c * w, i // c * h)); d.text((i % c * w + 4, i // c * h + 3), os.path.basename(f)[:-4], fill=(255, 0, 0))
S.save(o)
