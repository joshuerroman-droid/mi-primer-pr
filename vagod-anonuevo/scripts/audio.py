"""Música y efectos originales, sintetizados y sincronizados con el video (38 s, 120 BPM)."""
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; R=os.path.join(os.path.dirname(__file__),'../public/audio/'); L=38; N=L*SR
rg=np.random.default_rng(27)
T=lambda d: np.arange(int(d*SR))/SR
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def noise(d): return rg.standard_normal(int(d*SR))
mus=np.zeros((N,2)); fx=np.zeros((N,2)); wet=np.zeros((N,2))
def add(b,x,at,g=1,pan=0,rev=0):
    a=int(at*SR); e=min(N,a+len(x))
    if a>=N: return
    st=np.outer(x[:e-a]*g,[np.cos((pan+1)*np.pi/4)*1.41,np.sin((pan+1)*np.pi/4)*1.41]); b[a:e]+=st
    if rev: wet[a:e]+=st*rev
hz=lambda m:440*2**((m-69)/12)
def kick(): x=T(.4); return np.tanh(1.8*np.sin(2*np.pi*(48*x+95/28*(1-np.exp(-28*x))))*np.exp(-x/.13))
def snare(): x=T(.22); return flt(noise(.22),1400,'high')*np.exp(-x/.06)*.6+np.sin(2*np.pi*190*x)*np.exp(-x/.04)*.6
def hat(d=.02): x=T(.09); return flt(noise(.09),8000,'high')*np.exp(-x/d)
def saw(f,d,det=.006):
    x=T(d); y=0
    for q in(-1,-.4,.3,1): y=y+(((x*f*(1+det*q)+rg.random())%1)*2-1)
    return y/4
def pluck(m,d=.3,c=2600): x=T(d); return flt(saw(hz(m),d),c,'low')*np.exp(-x/(d*.35))
def bell(m,d=1.): x=T(d); f=hz(m); return (np.sin(2*np.pi*f*x+1.6*np.sin(2*np.pi*f*3.5*x)*np.exp(-x/.12)))*np.exp(-x/(d*.3))
def bass(m,d): x=T(d); f=hz(m); return np.tanh(1.5*(flt(saw(f,d,.002),420,'low')+.8*np.sin(2*np.pi*f*x)))*np.minimum(1,np.minimum(x/.005,(d-x)/.03))
def pad(ms,d,c=1800):
    x=T(d); y=sum(saw(hz(m),d,.009) for m in ms)/len(ms); return flt(y,c,'low')*np.minimum(1,np.minimum(x/.03,(d-x)/.08))
# acordes: Am F C G
CH=[[57,60,64],[53,57,60],[55,60,64],[55,59,62]]; RT=[33,29,36,31]
bt=.5
def dembow(a,b,g=1,hats=True):
    t=a;i=0
    while t<b-1e-6:
        if i%4==0: add(mus,kick(),t,.6*g)
        if i%8 in(3,6): add(mus,snare(),t,.34*g,.1)
        if hats: add(mus,hat(),t,.10*g*(1 if i%2 else .6),.3 if i%2 else -.3)
        t+=bt/4;i+=1
def chord(t): return int(t//2)%4
# 0 a 4.5: reloj y pulso
for i in range(9): add(fx,flt(noise(.03),3500,'high')*np.exp(-T(.03)/.004),i*bt,.5 if i%2 else .7,.3*(-1)**i,.2)
for i in range(18): add(mus,pluck([57,64,60,64][i%4],.3,900+i*90),i*bt/2,.20,.4*np.sin(i))
for i in range(5): add(mus,bass(33,.42),i*1.0-(0 if i else 0),.26); add(mus,kick(),i*1.0,.4)
# 4.5 a 11: juguetón
dembow(4.5,11,.8)
mel=[69,None,72,69,None,76,None,74,72,None,69,None,67,69,None,None]
t=4.5;i=0
while t<11:
    m=mel[i%16]
    if m: add(mus,pluck(m,.28,3200),t,.22,.35*np.sin(i),.25)
    if i%2==0: add(mus,bass(RT[chord(t)],.2),t,.24)
    t+=bt/2;i+=1
# 11 a 14.5: enero agobiante
dembow(11,14.5,.9)
for i in range(28): add(mus,bass(33+(i%4==3)+(i>=20),.11),11+i*.125,.22); add(mus,pluck(81+(i%3)-(i%2)*6,.12,2500),11+i*.125,.05+.004*i,.5*(-1)**i)
# 14.5 a 17: vacío
add(mus,pad([57,64,71],2.4,700)*np.linspace(.3,1,int(2.4*SR)),14.6,.18,0,.4)
# 17 a 23.5: drop
def full(a,b,g,lead):
    dembow(a,b,g)
    t=a;i=0
    while t<b-1e-6:
        c=chord(t-a); add(mus,bass(RT[c],.22),t,.30*g)
        if i%8 in(0,3,6): add(mus,pad([m+12 for m in CH[c]],.3,3800),t,.24*g,0,.2)
        m=lead[i%len(lead)]
        if m: add(mus,pluck(m+12,.3,5000),t,.15*g,.4*np.sin(i*2),.35)
        t+=bt/2;i+=1
full(17,23.5,.95,[69,0,72,0,76,0,74,72,0,69,0,72,74,0,72,0])
# 23.5 a 30: cuenta regresiva
d=6.3; x=T(d); rz=noise(d); 
sw=np.zeros(len(x)); bl=2400
for k in range(0,len(x),bl):
    p=k/len(x); sw[k:k+bl]=rz[k:k+bl]*(.2+p)
add(mus,flt(sw,1800,'high')*(x/d)**2,23.6,.16)
add(mus,np.sin(2*np.pi*np.cumsum(180*2**(x/d*2.4))/SR)*(x/d)**1.5,23.6,.10,0,.3)
for n in range(5):
    add(mus,kick(),25+n,.8); add(mus,bass(33+[0,0,2,3,5][n],.8),25+n,.30); add(fx,bell(76+n*2,.9),25+n,.22,0,.4)
    q=[2,2,4,4,8][n]
    for j in range(q): add(mus,snare(),25+n+j/q,.10+.03*n+.08*j/q)
# 30 a 36.5: celebración
full(30,36.0,1.05,[76,0,79,76,0,81,0,79,76,0,74,0,72,74,76,0])
for m in CH[0]+[69,72,76]: add(mus,bell(m,2.6),36,.10,0,.6)
add(mus,pad([45,57,60,64,69],1.9,2200)*np.linspace(1,0,int(1.9*SR))**.7,36,.32,0,.5); add(mus,kick(),36,.8)
# ---- efectos ----
def whoosh(d=.45,lo=500,hi=5000):
    x=T(d); n=noise(d); e=np.sin(np.pi*(x/d)**.8)**2; return (flt(n,[lo,lo*4],'band')*(1-x/d)+flt(n,[hi*.4,hi],'band')*(x/d))*e
def boom(d=1.6): x=T(d); return np.tanh(2*np.sin(2*np.pi*(34*x+70/14*(1-np.exp(-14*x))))*np.exp(-x/.42))+flt(noise(d),2200,'low')*np.exp(-x/.09)*.8
def pop(f): x=T(.09); return np.sin(2*np.pi*np.cumsum(f*(1+1.3*x/.09))/SR)*np.exp(-x/.025)
def ding(m): return bell(m,.35)
def crackle(d):
    y=np.zeros(int(d*SR))
    for _ in range(int(70*d)):
        a=int(rg.beta(1.3,2)*(len(y)-900)); y[a:a+500]+=noise(500/SR)[:500]*np.exp(-np.arange(500)/70)*rg.random()
    return flt(y,2500,'high')
for t in(1.85,4.4,6.4,7.4,8.8,10.9,18.35,19.85,20.85,21.9,23.4): add(fx,whoosh(),t-.1,.55,.0,.15)
add(fx,boom(.8),3.8,.55); add(fx,snare(),3.8,.4)
for i in range(12): add(fx,pop(420+i*55),6.5+i*2/30,.32,.6*np.sin(i*np.pi/6))
x=T(.5); add(fx,np.sin(2*np.pi*np.cumsum(260+90*np.sin(2*np.pi*11*x)*np.exp(-x/.2))/SR)*np.exp(-x/.18),7.5,.32)
x=T(1.9); add(fx,flt(noise(1.9),[200,900],'band')*(.6+.4*np.sign(np.sin(2*np.pi*13*x)))*np.sin(np.pi*x/1.9),8.95,.35)
add(fx,boom(.7),11.05,.45)
for i in range(22): add(fx,ding([84,88,81,86][i%4]),12+2.4*(i/22)**.75,.11,.7*(-1)**i); add(fx,flt(noise(.05),2000,'low')*np.exp(-T(.05)/.012),12+2.4*(i/22)**.75,.35)
x=whoosh(.6)[::-1]; add(fx,x,14.4,.8,0,.2)
for i in range(14): add(fx,flt(noise(.03),[1500,6000],'band')*np.exp(-T(.03)/.006),15.1+i*.105,.55,.1*(-1)**i)
add(fx,pop(900),16.93,.5); add(fx,boom(),17,.9,0,.3); add(fx,whoosh(.9),17,.5,0,.4)
for t,m in((18.55,81),(20.05,84),(21.05,88)): add(fx,ding(m),t,.2,0,.4); add(fx,ding(m+7),t+.08,.14,0,.4)
for i in range(5): add(fx,whoosh(.35,800,8000),24.72+i,.45)
add(fx,boom(2.4),30,1.1,0,.5); add(fx,whoosh(1.4),30,.7,0,.5); add(fx,boom(.9),30.87,.8); add(fx,ding(93),31.5,.2,0,.5)
FW=[30.0,30.4,30.75,31.2,31.6,32.0,32.45,32.9,33.5,34.2,35.0,35.7,36.4]
for i,t in enumerate(FW):
    p=[-.6,.6,0,-.4,.7][i%5]; add(fx,boom(1.),t,.32,p,.4); add(fx,crackle(1.),t+.12,.45 if t<33 else .25,p,.3)
add(fx,whoosh(.6),32.75,.6); add(fx,boom(.7),33.17,.5); add(fx,boom(.7),33.4,.5); add(fx,ding(88),33.9,.25,0,.5); add(fx,ding(95),33.97,.18,0,.5)
add(fx,boom(.8),35.8,.5); add(fx,pop(500),36.6,.4)
# reverb
ir=noise(1.6)*np.exp(-T(1.6)/.38); ir2=noise(1.6)*np.exp(-T(1.6)/.38)
w=np.stack([fftconvolve(wet[:,0],ir)[:N],fftconvolve(wet[:,1],ir2)[:N]],1); w*=.02
# la música baja cuando hay voz
v=np.maximum(np.abs(sf.read(R+'voz-a.wav')[0]),np.abs(sf.read(R+'voz-b.wav')[0]))
env=np.clip(flt(v,5,'low')*7,0,1)[:,None]
late=(np.arange(N)>24.9*SR)[:,None]*1.
y=(mus/np.abs(mus).max()*.62+w)*(1-(.62+.16*late)*env)+np.tanh(fx)*.5*(1-(.4+.38*late)*env)
y[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]
sf.write(R+'fondo.wav',np.tanh(y*1.1)*.8,SR,subtype='PCM_16')
