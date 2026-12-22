"""Genera la linea del plano A sin creditos: Kokoro (Apache-2.0, voz em_alex) + OpenVoice v2 (MIT)
para aplicarle el timbre de la voz "Juan" tomado de las lineas B y C ya generadas en Higgsfield.

Requiere un entorno aparte con torch, kokoro, openvoice (git myshell-ai/OpenVoice, sin dependencias),
librosa, soundfile, inflect, unidecode, eng_to_ipa y espeak-ng; y acceso a huggingface.co
(HF_HUB_DISABLE_XET=1). Uso: python post/vo_line_a.py <carpeta_de_trabajo>
"""
import os
import sys

import numpy as np
import soundfile as sf
from huggingface_hub import hf_hub_download
from kokoro import KPipeline
from openvoice import api

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = 'En esta ciudad, todo funciona con suscripción.'   # texto literal del guion
work = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(work, exist_ok=True)
src = os.path.join(work, 'A_em_alex.wav')
p = KPipeline(lang_code='e', repo_id='hexgrad/Kokoro-82M')
audio = np.concatenate([a.numpy() for _, _, a in p(TEXT, voice='em_alex', speed=1.0)])
sf.write(src, audio, 24000)

cfg = hf_hub_download('myshell-ai/OpenVoiceV2', 'converter/config.json', local_dir=os.path.join(work, 'ov2'))
ckpt = hf_hub_download('myshell-ai/OpenVoiceV2', 'converter/checkpoint.pth', local_dir=os.path.join(work, 'ov2'))
c = api.ToneColorConverter.__new__(api.ToneColorConverter)
api.OpenVoiceBaseClass.__init__(c, cfg, device='cpu')          # sin marca de agua (evita bajar wavmark)
c.watermark_model = None; c.version = getattr(c.hps, '_version_', 'v1')
c.load_ckpt(ckpt)
refs = []
for k in ('B', 'C'):
    w = os.path.join(work, f'vo_{k}.wav')
    os.system(f'ffmpeg -v error -y -i {ROOT}/assets/narracion/vo_{k}.mp3 -ac 1 {w}')
    refs.append(w)
c.convert(audio_src_path=src, src_se=c.extract_se([src]), tgt_se=c.extract_se(refs),
          output_path=os.path.join(ROOT, 'assets', 'narracion', 'vo_A.wav'), tau=0.3)
print('listo: assets/narracion/vo_A.wav')
