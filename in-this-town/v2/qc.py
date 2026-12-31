"""Control de calidad del video terminado: python qc.py <video.mp4> [carpeta_de_salida]
Revisa formato, cuadros negros, repetidos o congelados, volumen, y compara lo que Whisper escucha en el
audio del propio MP4 (palabra y momento) con el guion y con los subtitulos."""
import difflib, json, os, re, subprocess, sys
os.environ['HF_HUB_DISABLE_XET'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, escaleta as E, guion
v = sys.argv[1]; sal = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(v)
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v], capture_output=True, text=True).stdout)
for s in j['streams']: print('PISTA', s['codec_type'], s['codec_name'], s.get('width', ''), s.get('height', ''), s.get('r_frame_rate', ''), s.get('nb_frames', ''), s.get('sample_rate', ''), 'dur', s.get('duration'))
print('ARCHIVO %.1f MB, %s kb/s' % (int(j['format']['size']) / 1e6, int(j['format']['bit_rate']) // 1000))
w, h = 90, 160; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
f = np.frombuffer(raw, 'u1').reshape(-1, h, w).astype('f4'); print('CUADROS', len(f), 'esperados', round(E.TOTAL * E.FPS))
neg = [i for i in range(len(f)) if f[i].mean() < 8 and i < E.PLANOS['FIN']['a']]; print('NEGROS antes de la tarjeta:', neg)
d = np.abs(np.diff(f[:, :int(h * .62)], axis=0)).mean((1, 2)); cortes = {p['a'] for p in E.PLANOS.values()}
q = 0; peor = (0, 0)
for i, x in enumerate(d):
    q = q + 1 if x < .02 else 0
    if q > peor[0]: peor = (q, i + 1)
print('CONGELADO mas largo: %d cuadros, termina en %d' % peor)
sal_ = [i + 1 for i, x in enumerate(d) if x > 9]; print('SALTOS fuera de un corte:', [i for i in sal_ if i not in cortes], '| cortes que no se notan:', [i for i in cortes if i and i - 1 < len(d) and d[i - 1] < 2])
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]; print('VOLUMEN', ' '.join(r.split()))
from faster_whisper import WhisperModel
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout; x = np.frombuffer(pcm, '<f4').copy()
for l in E.L:                                              # sin los HUSS: Whisper los toma por risas y pierde lo que sigue
    if l['text'] == 'huss': x[int((l['t0'] - .03) * 16000):int((l['t0'] + .70) * 16000)] = 0
seg, _ = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4).transcribe(x, language='es', beam_size=5, word_timestamps=True, condition_on_previous_text=False)
ws = [(p.word.strip(), p.start) for s in seg for p in s.words]; n = lambda t: re.sub(r'[^a-záéíóúñü0-9]', '', t.lower()); NUM = {'7': 'siete', '9': 'nueve', 'consejo': 'concejo'}
ref = [(n(a), t, i) for i, l in enumerate(guion.LINES) if l != 'huss' for a, t in E.L[i]['words']]; hyp = [(NUM.get(n(a), n(a)), t) for a, t in ws]
sm = difflib.SequenceMatcher(None, [a for a, *_ in ref], [a for a, _ in hyp], autojunk=False); ok = [(ref[a + k], hyp[b + k]) for a, b, c in sm.get_matching_blocks() for k in range(c)]
print(f'GUION {len(ok)} de {len(ref)} palabras reconocidas'); [print('  distinto:', [a for a, *_ in ref[a:b]], '->', [a for a, _ in hyp[c:d]]) for op, a, b, c, d in sm.get_opcodes() if op != 'equal' and b > a]
e = np.array([b[1] - a[1] for a, b in ok]); print('SINCRONIA subtitulo contra voz: mediana %+.0f ms, 90 %% dentro de %.0f ms' % (np.median(e) * 1000, np.percentile(np.abs(e - np.median(e)), 90) * 1000))
