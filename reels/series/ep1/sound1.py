import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
R=44100;D=5.6;N=int(R*D);o=np.zeros(N);g=np.random.default_rng(2)
T=lambda d:np.arange(int(d*R))/R
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def add(t,x,v):
    i=int(t*R);n=min(len(x),N-i);o[i:i+n]+=x[:n]*v
m=lambda n:440*2**((n-69)/12)
def pl(f,d=.4):t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.7*np.exp(-t*(8+5*k)) for k in range(1,6))
# light tune until the crack, then silence
for i,n in enumerate((60,64,67,72,71,67,64)): add(.0+i*.2,pl(m(n)),.22); 
for i in range(4): add(i*.4,pl(m(48),.3),.3)
t=T(.35);add(.92,bp(g.normal(size=len(t)),250,1200)*np.exp(-t*14),.5)          # sits
t=T(.45);f=150+130*t;add(1.36,bp(np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*(.5+.5*np.sin(2*np.pi*21*t)),500,2300)*np.sin(np.pi*t/.45),.5) # creak
for a in(0,.035,.06,.12): t=T(.12);add(1.74+a,bp(g.normal(size=len(t)),400,5500)*np.exp(-t*50),1.3) # crack
t=T(.34);add(1.8,np.sin(2*np.pi*np.cumsum(900-1700*t)/R)*.6*np.sin(np.pi*t/.34),.35) # slide
t=T(.8);add(2.1,np.sin(2*np.pi*(48*t+4*(1-np.exp(-t*18))))*np.exp(-t*6),1.1); add(2.1,bp(g.normal(size=len(t)),120,900)*np.exp(-t*13),1.0) # thud
for k,a in enumerate((2.3,2.42,2.52,2.59)): t=T(.09);add(a,np.sin(2*np.pi*(620-40*k)*t)*np.exp(-t*55),.45-.08*k) # leg rattles
t=T(.09)
for a in(2.98,3.1): add(a,np.sin(2*np.pi*(700*t+2600*t*t))*np.exp(-t*30),.3) # eye pops
for i,n in enumerate((64,63,62)): add(4.05+i*.3,pl(m(n-12),.7 if i==2 else .35),.45)
o/=np.abs(o).max()*1.15;wavfile.write('s.wav',R,(o*32767).astype(np.int16))
