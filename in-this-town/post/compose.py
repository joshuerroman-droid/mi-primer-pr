"""Montaje final: une los planos A, B y C, dibuja subtitulos palabra por palabra y codifica el MP4.

Uso: python post/compose.py   (la narracion ya viene en out/audio/mix_sfx_music.wav)
Entrada:  out/frames/A|B|C/0001.png ...  (renders de Blender)
Salida:   out/final/ (cuadros con subtitulos) y out/in_this_town_v0.1.mp4
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'blender'))
import timeline as TL  # noqa: E402

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fuentes', 'Inter-Black.otf')
W, H = 1080, 1920
SIZE = 116
STROKE = 11
Y = int(H * 0.70)
WHITE = (255, 255, 255); YELLOW = (255, 214, 64); BLACK = (0, 0, 0)


def word_track():
    """Lista (cuadro_inicio, cuadro_fin, palabra) en cuadros globales del video."""
    out = []
    for s in TL.SHOTS:
        f0 = TL.start_frame(s['id'])
        ws = s['words']
        for i, (w, t) in enumerate(ws):
            a = f0 + int(round(t * TL.FPS))
            if i + 1 < len(ws):
                b = f0 + int(round(ws[i + 1][1] * TL.FPS))
            else:
                b = min(f0 + s['frames'], a + int(0.6 * TL.FPS))
            out.append((a, b, w))
    return out


def draw_word(im, word, age):
    d = ImageDraw.Draw(im)
    pop = 1.0 + max(0, 3 - age) * 0.06          # aparece con un pequeno "pop"
    font = ImageFont.truetype(FONT, int(SIZE * pop))
    huss = word.lower().startswith('huss')
    fill = YELLOW if huss else WHITE
    d.text((W // 2, Y), word, font=font, fill=fill, anchor='mm', stroke_width=STROKE, stroke_fill=BLACK)


def main():
    narration = None
    if '--narration' in sys.argv:
        narration = sys.argv[sys.argv.index('--narration') + 1]
    final = os.path.join(ROOT, 'out', 'final'); os.makedirs(final, exist_ok=True)
    track = word_track()
    g = 0
    for s in TL.SHOTS:
        src = os.path.join(ROOT, 'out', 'frames', s['id'])
        for k in range(1, s['frames'] + 1):
            p = os.path.join(src, f'{k:04d}.png')
            im = Image.open(p).convert('RGB')
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            for a, b, w in track:
                if a <= g < b:
                    draw_word(im, w, g - a)
            im.save(os.path.join(final, f'{g + 1:04d}.png'), compress_level=1)
            g += 1
    mix = os.path.join(ROOT, 'out', 'audio', 'mix_sfx_music.wav')
    out = os.path.join(ROOT, 'out', 'in_this_town_v0.1.mp4')
    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-framerate', str(TL.FPS),
           '-i', os.path.join(final, '%04d.png'), '-i', mix]
    if narration:
        cmd += ['-i', narration, '-filter_complex', '[1:a][2:a]amix=inputs=2:normalize=0[a]', '-map', '0:v', '-map', '[a]']
    else:
        cmd += ['-map', '0:v', '-map', '1:a']
    cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('OK', out, g, 'cuadros')


if __name__ == '__main__':
    main()
