import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import sys
SR=44100; BPM=100; beat=60/BPM; DUR=float(sys.argv[1])
N=int(SR*DUR); out=np.zeros((N,2))
def note(f): return 440*2**((f-69)/12)
def add(sig, t0, ch=(1,1)):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i>=N: return
    out[i:j,0]+=sig[:j-i]*ch[0]; out[i:j,1]+=sig[:j-i]*ch[1]
def env(n,a,d,s,r,sl):
    t=np.arange(n)/SR; e=np.ones(n)*s
    A=int(a*SR); D=int(d*SR); R=int(r*SR)
    e[:A]=np.linspace(0,1,A); e[A:A+D]=np.linspace(1,s,D)
    if R: e[-R:]*=np.linspace(1,0,R)
    return e
# chords: Fmaj7 - G6 - Em7 - Am7 (I-ish pleasant, key C)
prog=[[53,57,60,64],[55,59,62,64],[52,55,59,62],[57,60,64,67]]
bar=4*beat
t=0; k=0
while t<DUR:
    ch=prog[k%4]; n=int(bar*SR); tt=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*note(m)*tt)*0.6+np.sin(2*np.pi*note(m)*1.003*tt)*0.4 for m in ch)
    add(pad*env(n,0.6,0.5,0.7,0.6,1)*0.035, t)
    # bass
    for b in range(4):
        nb=int(beat*0.9*SR); tb=np.arange(nb)/SR
        bs=np.sin(2*np.pi*note(ch[0]-12)*tb)*np.exp(-tb*3)
        add(bs*0.16, t+b*beat)
    # pluck arpeggio eighths
    arp=ch+[ch[1]+12,ch[2]+12,ch[3]+12,ch[2]+12]
    for e8 in range(8):
        np_=int(0.45*SR); tp=np.arange(np_)/SR; f=note(arp[e8%len(arp)]+12)
        pl=(np.sin(2*np.pi*f*tp)+0.3*np.sin(4*np.pi*f*tp))*np.exp(-tp*7)
        pan=(0.7,1) if e8%2 else (1,0.7)
        add(pl*0.05, t+e8*beat/2, pan)
    t+=bar; k+=1
# drums
nb=int(DUR/beat)+1
for b in range(nb):
    tb0=b*beat
    nk=int(0.25*SR); tk=np.arange(nk)/SR
    if b%2==0:
        kick=np.sin(2*np.pi*(50+80*np.exp(-tk*30))*tk)*np.exp(-tk*12); add(kick*0.35, tb0)
    else:
        ns=np.random.randn(int(0.18*SR))*np.exp(-np.arange(int(0.18*SR))/SR*25); add(ns*0.06, tb0)
    for h in (0,0.5):
        nh=int(0.05*SR); hat=np.random.randn(nh)*np.exp(-np.arange(nh)/SR*80)
        bb,aa=butter(2,7000/(SR/2),'high'); add(lfilter(bb,aa,hat)*0.05, tb0+h*beat)
# fades
fi=int(1.0*SR); fo=int(3.0*SR)
out[:fi]*=np.linspace(0,1,fi)[:,None]; out[-fo:]*=np.linspace(1,0,fo)[:,None]
out/=np.max(np.abs(out))*1.12
wavfile.write(sys.argv[2],SR,(out*32767).astype(np.int16))
print("ok")
