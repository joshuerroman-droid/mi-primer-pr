"""Corta la voz en frases, la coloca en la línea de tiempo y escribe src/voz.json.
Voz A: Kokoro (licencia Apache 2.0, uso comercial permitido). Voz B: ElevenLabs (Nestor).
Uso: python3 scripts/voz.py eleven.wav kokoro.onnx voices.bin"""
import sys, json, os
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR=48000
OUT=os.path.join(os.path.dirname(__file__),'..')
# inicio en el video, corte en la toma de ElevenLabs, texto para Kokoro, palabras en pantalla [palabra, seg en la toma]
P=[
(0.10,0.06,1.8,'Se acaba el dos mil veintiséis.',[['Se',.07],['acaba',.16],['el',.52],['2026.',.64]]),
(2.05,1.98,3.3,'¿Y tu lista de propósitos?',[['¿Y',2],['tu',2.16],['lista',2.36],['de',2.52],['propósitos?',2.68]]),
(3.75,3.62,4.5,'Intacta.',[['Intacta.',3.68]]),
(4.75,4.66,6.2,'Todos los años, lo mismo.',[['Todos',4.9],['los',5.04],['años,',5.28],['lo',5.68],['mismo:',5.84]]),
(6.50,6.35,7.26,'Doce uvas.',[['doce',6.48],['uvas,',6.8]]),
(7.50,7.26,8.3,'Calzón amarillo.',[['calzón',7.28],['amarillo,',7.6]]),
(8.95,8.38,10.1,'Y la vuelta a la manzana con la maleta.',[['y',8.4],['la',8.48],['vuelta',8.6],['a',8.84],['la',8.92],['manzana',9.04],['con',9.36],['la',9.48],['maleta.',9.6]]),
(11.10,10.26,11.1,'¿Y en enero?',[['¿Y',10.37],['en',10.4],['enero?',10.64]]),
(12.10,11.2,13.5,'Otra vez, haciendo todo a mano.',[['Otra',11.28],['vez,',11.68],['haciendo',12.08],['todo',12.72],['a',12.92],['mano.',13.04]]),
(14.75,13.56,15.45,'Este año, pide algo distinto.',[['Este',13.81],['año,',13.92],['pide',14.32],['algo',14.6],['distinto:',14.84]]),
(17.00,15.47,16.75,'¡Menos esfuerzo!',[['¡menos',15.72],['esfuerzo!',16]]),
(18.50,16.84,18.05,'Herramientas de i a.',[['Herramientas',16.88],['de',17.44],['IA.',17.6]]),
(20.00,18.1,18.68,'Cursos.',[['Cursos.',18.12]]),
(21.00,18.72,19.42,'¡Y bots!',[['¡Y',18.76],['bots!',18.88]]),
(22.05,19.43,20.6,'Que chambéen ellos.',[['Que',19.48],['chambeen',19.6],['ellos.',20.08]]),
(23.55,20.67,21.76,'¡Ya viene, ya viene!',[['¡Ya',20.71],['viene,',20.88],['ya',21.16],['viene!',21.28]]),
(25.0,21.77,22.53,'¡Cinco!',[['¡Cinco!',21.87]]),
(26.0,22.54,23.26,'¡Cuatro!',[['¡Cuatro!',22.59]]),
(27.0,23.26,23.9,'¡Tres!',[['¡Tres!',23.38]]),
(28.0,23.91,24.66,'¡Dos!',[['¡Dos!',24.1]]),
(29.0,24.66,25.35,'¡Uno!',[['¡Uno!',24.8]]),
(30.45,25.38,27.35,'¡Feliz dos mil veintisiete!',[['¡Feliz',25.54],['2027!',25.76]]),
(33.40,27.38,28.1,'Vagód.',[['vaGOD.',27.58]]),
(34.40,28.19,29.29,'Menos esfuerzo.',[['Menos',28.32],['esfuerzo.',28.56]]),
(35.75,29.29,30.04,'Más god.',[['Más',29.4],['GOD.',29.6]]),
]
def trim(x,th=0.02):
    i=np.where(np.abs(x)>th*np.abs(x).max())[0]; a=max(0,i[0]-int(.015*SR)); return x[a:i[-1]+int(.05*SR)],a
def fade(x):
    n=int(.008*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
def rms(x,t=.13):
    v=x[np.abs(x)>.02*np.abs(x).max()]; return x*t/np.sqrt((v**2).mean())
def place(clips,name):
    y=np.zeros(int(38*SR))
    for s,c in clips:
        a=int(s*SR); e=min(len(y),a+len(c)); y[a:e]+=c[:e-a]
    y=np.tanh(y*1.1)/1.1
    sf.write(f'{OUT}/public/audio/{name}.wav',y/np.abs(y).max()*.92,SR,subtype='PCM_16')
src,_=sf.read(sys.argv[1]); 
from kokoro_onnx import Kokoro
k=Kokoro(sys.argv[2],sys.argv[3])
A=[];B=[];SA=[];SB=[]
for i,(s,a,b,txt,ws) in enumerate(P):
    c=fade(src[int(a*SR):int(b*SR)]); B.append((s,rms(c)))
    SB.append(dict(at=s,end=s+b-a,words=[dict(w=w,t=round(s+t-a,3)) for w,t in ws]))
    room=(P[i+1][0] if i+1<len(P) else 38)-s-.06
    sp=1.05
    for _ in range(4):
        z,sr=k.create(txt,voice='em_santa',speed=sp,lang='es-419')
        z,_a=trim(resample_poly(z,2,1))
        if len(z)/SR<=room: break
        sp=min(1.6,sp*len(z)/SR/room*1.04)
    d=len(z)/SR; print(f'{i:2d} {s:6.2f} B {b-a:.2f} A {d:.2f} room {room:.2f} sp {sp:.2f} {txt}')
    A.append((s,rms(fade(z))))
    q=d/(b-a-.08); SA.append(dict(at=s,end=s+d,words=[dict(w=w,t=round(s+(t-a)*q,3)) for w,t in ws]))
place(A,'voz-a');place(B,'voz-b')
json.dump(dict(a=SA,b=SB),open(f'{OUT}/src/voz.json','w'),ensure_ascii=False)
