# Original procedural score for "by Aayush" (26.67 s). Synced to scene events (frame/24).
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; DUR=640/24+0.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def hz(n): return 440*2**((n-69)/12)
NOTE={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def mid(s):  # 'A4', 'C#5'
    acc=1 if '#' in s else (-1 if 'b' in s[1:] else 0)
    return 12*(int(s[-1])+1)+NOTE[s[0]]+acc
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,[a/(SR/2),b/(SR/2)],'band',output='sos'),x)
def add(sig,t0,g=1.0,pan=0.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i>=N: return
    sig=sig[:j-i]*g; l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    L[i:j]+=sig*l*1.414; R[i:j]+=sig*r*1.414
def env(n,a,rl):
    e=np.ones(n); na=int(a*SR); nr=int(rl*SR)
    if na: e[:na]=np.linspace(0,1,na)**2
    if nr: e[-nr:]*=np.linspace(1,0,nr)**1.5
    return e
# --- instruments
def pad(notes,t0,d,g=0.12,cut=900,bright=0.0,a=1.2,rl=1.5):
    t=t_(d); x=np.zeros(len(t))
    for n in notes:
        f=hz(mid(n))
        for det in (-0.07,0.0,0.06):
            ph=rng.random()*2*np.pi
            x+=sum(np.sin(2*np.pi*f*k*(1+det/100)*t+ph*k)/k**(1.3-bright*0.5) for k in range(1,9))
    x=lp(x,cut+bright*2500)/len(notes)/3
    add(x*env(len(t),a,rl),t0,g)
def piano(n,t0,g=0.25,d=3.5,pan=0.0):
    f=hz(mid(n)); t=t_(d); x=np.zeros(len(t))
    for k,amp in enumerate([1,0.5,0.3,0.18,0.1,0.06,0.04],1):
        fk=f*k*np.sqrt(1+0.0004*k*k)
        x+=amp*np.sin(2*np.pi*fk*t)*np.exp(-t*(1.1+0.9*k))
    x+=lp(rng.standard_normal(len(t))*np.exp(-t*90),3000)*0.15
    x*=np.minimum(1,t/0.003)
    add(x*env(len(t),0,0.3),t0,g*1.8,pan)
def boom(t0,g=0.9,f0=90,f1=32,d=3.0,noise=0.4):
    t=t_(d); f=f1+(f0-f1)*np.exp(-t*6); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*np.exp(-t*1.3)+lp(rng.standard_normal(len(t)),400)*np.exp(-t*7)*noise
    add(np.tanh(x*1.6)*np.minimum(1,t/0.002),t0,g)
def clank(t0,g=0.35,base=310,pan=0.0):
    t=t_(1.6); x=np.zeros(len(t))
    for r,a,dk in ((1,1,7),(2.76,0.6,9),(5.4,0.4,12),(8.93,0.25,16),(13.3,0.15,22)):
        x+=a*np.sin(2*np.pi*base*r*t)*np.exp(-t*dk)
    x+=hp(rng.standard_normal(len(t)),2000)*np.exp(-t*60)*0.6
    add(x,t0,g,pan); boom(t0,g*0.35,120,45,0.8,0.2)
def tick(t0,g=0.05,pan=0.0):
    t=t_(0.06); add(hp(rng.standard_normal(len(t)),6000)*np.exp(-t*120),t0,g,pan)
def kick(t0,g=0.4): boom(t0,g,110,42,0.45,0.1)
def riser(t0,d,g=0.25):
    t=t_(d); x=rng.standard_normal(len(t)); y=np.zeros_like(x)
    for i,s in enumerate(np.array_split(np.arange(len(t)),24)):
        fc=300*(2**(i/24*5)); y[s]=bp(x,fc*0.7,min(fc*1.4,20000))[s]
    tone=np.sin(2*np.pi*np.cumsum(110*2**(t/d*2))/SR)*0.3
    add((y+tone)*(t/d)**2.2,t0,g)
def shatter(t0,g=0.3):
    for k in range(26):
        tt=t0+rng.random()**2*0.9; piano(rng.choice(['E6','A6','C7','B6','G6']),tt,g*0.08*(1-k/30),0.5,rng.uniform(-0.8,0.8))
    t=t_(1.2); add(hp(rng.standard_normal(len(t)),3500)*np.exp(-t*5),t0,g*0.5)
def ostinato(notes,t0,t1,bpm,g=0.09,cut=1400):
    step=60/bpm/2; t=t0; i=0
    while t<t1:
        f=hz(mid(notes[i%len(notes)])); tt=t_(step*0.95)
        x=sum(np.sin(2*np.pi*f*k*tt)/k for k in range(1,7))*np.exp(-tt*9)
        add(lp(x,cut),t,g,(-0.3 if i%2 else 0.3)); t+=step; i+=1
def click(t0,g=0.35):
    t=t_(0.03); add(bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*300),t0,g,-0.4)
    t=t_(0.04); add(bp(rng.standard_normal(len(t)),800,3000)*np.exp(-t*250),t0+0.045,g*0.6,-0.4)
def strings(notes,t0,d,g=0.1,a=2.0,rl=2.0,cut=2200):
    t=t_(d); x=np.zeros(len(t))
    for n in notes:
        f=hz(mid(n)); vib=1+0.004*np.sin(2*np.pi*5.2*t+rng.random()*6)
        for det in (-0.12,0.0,0.1):
            ph=2*np.pi*np.cumsum(f*(1+det/100)*vib)/SR
            x+=sum(np.sin(k*ph)/k for k in range(1,10))
    add(lp(x,cut)/len(notes)/3*env(len(t),a,rl),t0,g)

# --- cue sheet (seconds = frame/24)
F=lambda fr: fr/24
# 1 Night desk: lonely, Am
add(lp(rng.standard_normal(N),180)*0.02,0)                     # room tone
pad(['A2','E3','A3','C4'],0.0,F(90)+0.8,g=0.14,cut=600,a=2.0)
for n,tt in (('E5',0.5),('C5',1.25),('A4',2.0),('B4',2.75),('C5',3.25)): piano(n,tt,0.2,pan=0.15)
# 2 Breakup at 84
riser(F(60),F(84)-F(60),0.12)
boom(F(84),0.8); shatter(F(84),0.5)
pad(['F2','C3','A3','C4'],F(88),F(190)-F(88)+0.6,g=0.13,cut=700)
for fr in range(84,190,6): tick(F(fr),0.035+0.04*(fr-84)/106,0.4 if fr%12 else -0.4)
piano('A4',F(115),0.15); piano('E4',F(140),0.15)
for fr in range(100,190,16): kick(F(fr),0.22+0.12*(fr-100)/90); kick(F(fr)+0.22,0.12)
strings(['A2','E3'],F(100),F(192)-F(100),g=0.09,a=1.5,rl=0.4,cut=900)
# 3 Assembly: pulse, Dm -> E
ostinato(['D3','D3','A3','D3','F3','D3','A3','C4'],F(190),F(242),110,0.08)
ostinato(['E3','E3','B3','E3','G#3','E3','B3','D4'],F(242),F(330),110,0.10,1800)
pad(['D2','A2','D3','F3'],F(190),F(242)-F(190)+0.5,g=0.12,cut=800)
pad(['E2','B2','E3','G#3'],F(242),F(330)-F(242)+0.3,g=0.13,cut=1000,a=0.3,rl=0.3)
for fr in range(190,330,13): kick(F(fr),0.25+0.25*(fr-190)/140)
for fr in range(190,330,6): tick(F(fr),0.05,0.5 if fr%12 else -0.5)
for fr,b,p in ((256,300,0.4),(283,260,0.3),(306,350,-0.2),(320,280,0.1),(327,420,0.2)): clank(F(fr),0.32,b,p)
# muffler wrap: warm cello-ish line under tension
strings(['A3'],F(293),F(330)-F(293)+0.4,g=0.08,a=0.8,rl=0.4)
riser(F(300),F(340)-F(300),0.28)
# 4 Power on at 340: impact, then major
boom(F(340),1.0,140,30,4.5,0.6); clank(F(340),0.25,520,0)
strings(['F2','C3','F3','A3','C4','F4'],F(340),F(386)-F(340)+0.5,g=0.13,a=0.05,rl=0.6,cut=3000)
add(lp(rng.standard_normal(int(SR*0.6)),300)*np.exp(-t_(0.6)*6),F(352),0.15)  # wool thump as tail drops
for n,tt in (('A5',F(352)),('C6',F(360)),('F5',F(368))): piano(n,tt,0.16,pan=-0.2)
# lamp flicker + click off at 365-385
for fr in (365,370,372,377,380): tick(F(fr),0.06,-0.4)
click(F(385),0.4)
# 5 Dawn swell to handoff (C - G/B - Am - F), peak at 495
strings(['C3','G3','C4','E4'],F(386),F(430)-F(386)+0.8,g=0.12,a=0.8,rl=0.8)
strings(['B2','G3','D4','G4'],F(430),F(458)-F(430)+0.8,g=0.13,a=0.6,rl=0.8)
strings(['A2','E3','C4','A4'],F(458),F(479)-F(458)+0.8,g=0.15,a=0.5,rl=0.8,cut=2800)
strings(['F2','C3','A3','F4','C5'],F(479),F(540)-F(479),g=0.19,a=0.4,rl=1.6,cut=3600)
pad(['C2','G2'],F(386),F(479)-F(386)+0.5,g=0.15,cut=300,a=1.0)
pad(['F1','C2'],F(479),F(540)-F(479),g=0.18,cut=300,a=0.3,rl=1.5)
ostinato(['C4','G4','E5','G4'],F(400),F(479),110,0.05,3000)
ostinato(['A4','C5','F5','C5'],F(479),F(521),110,0.06,3500)
for fr in range(400,495,13): kick(F(fr),0.18+0.22*(fr-400)/95)
riser(F(455),F(495)-F(455),0.22)
boom(F(495),0.85,120,34,4.0,0.4)
for n,tt in (('C6',F(495)),('A5',F(503)),('F5',F(511)),('E5',F(519)),('C5',F(527))): piano(n,tt,0.2,4.0,pan=0.2)
# 6 Fade to black: let it breathe
pad(['A2','E3'],F(540),F(605)-F(540)+0.5,g=0.06,cut=400,a=1.0)
# 7 "Aayush — by Aayush" then AAYUSHIFTY
for n,tt in (('E4',F(556)),('A4',F(562)),('B4',F(568)),('C5',F(574))): piano(n,tt,0.22,4.5)
boom(F(605),1.0,100,28,4.0,0.5)
strings(['F2','C3','G3','A3','E4'],F(605),DUR-F(605),g=0.16,a=0.15,rl=1.2,cut=2500)
piano('A5',F(605),0.18,4.0); piano('E5',F(605),0.14,4.0)


# --- Christmas layer: glockenspiel + sleigh bells
def glock(n,t0,g=0.14,pan=0.0):
    f=hz(mid(n)); t=t_(2.2)
    x=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d) for r,a,d in ((1,1,2.2),(2.76,0.35,6),(5.4,0.18,11),(8.9,0.08,18)))
    add(x*np.minimum(1,t/0.001),t0,g,pan)
def jingle(t0,g=0.06,pan=0.0):
    t=t_(0.18); x=np.zeros(len(t))
    for _ in range(5):
        o=int(rng.random()*0.03*SR); f=rng.uniform(4200,7800)
        x[o:]+=np.sin(2*np.pi*f*t[:len(t)-o])*np.exp(-t[:len(t)-o]*38)
    add(x*0.4+bp(rng.standard_normal(len(t)),7000,14000)*np.exp(-t*30)*0.5,t0,g,pan)
# cap drop sparkle
for i,n in enumerate(('G6','C7','E7','G7')): glock(n,F(358)+i*0.07,0.10,0.3)
# night: tiny bell answer to the piano motif
for n,tt in (('E6',0.9),('C6',2.4)): glock(n,tt,0.06,-0.3)
# dawn: sleigh bells on the pulse + glock melody over the swell
step=60/110/2
k=0
tt=F(386)
while tt<F(521):
    jingle(tt,0.05+0.03*(k%4==0)+0.04*min(1,(tt-F(386))/4),(-0.4 if k%2 else 0.4)); tt+=step; k+=1
mel=[('E6',0),('G6',1),('C7',2),('B6',3),('G6',4),('A6',6),('G6',7),('E6',8),('F6',10),('A6',11),('C7',12),('E7',14)]
for n,b in mel: glock(n,F(400)+b*step*2,0.12,0.2)
# title: one last bell with AAYUSHIFTY
glock('A6',F(605),0.12); glock('E7',F(605)+0.12,0.08)
# --- reverb (generated IR), master
def ir(d=2.6,seed=3):
    r=np.random.default_rng(seed); t=t_(d); x=r.standard_normal(len(t))*np.exp(-t*2.4)
    return lp(x,6000)
wetL=fftconvolve(L,ir(seed=3))[:N]; wetR=fftconvolve(R,ir(seed=4))[:N]
mL=L*0.8+wetL*0.045; mR=R*0.8+wetR*0.045
mL=hp(mL,28); mR=hp(mR,28)
# small-speaker mix: tame sub, lift mids, add audible harmonics of the low end
def phone(x):
    lo=lp(x,350,4); rest=x-lo
    harm=bp(np.tanh(lo*6/ (np.abs(lo).max()+1e-9)),400,2500)*np.abs(lo).max()
    pres=bp(rest,1500,5000)
    return lo*0.4+rest*3.2+harm*1.4+pres*1.2
mL=phone(mL); mR=phone(mR)
fade=np.ones(N); nf=int(SR*0.8); fade[-nf:]=np.linspace(1,0,nf)
pk=max(np.abs(mL).max(),np.abs(mR).max())
mL=np.tanh(mL/pk*1.3)/np.tanh(1.3)*0.89*fade; mR=np.tanh(mR/pk*1.3)/np.tanh(1.3)*0.89*fade
assert len(mL)==N and np.isfinite(mL).all() and np.abs(mL).max()<=0.9
wavfile.write('score.wav',SR,(np.stack([mL,mR],1)*32767).astype(np.int16))
print('SCORE OK', round(N/SR,2),'s')
