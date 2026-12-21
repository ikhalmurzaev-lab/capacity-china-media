"""Оригинальный звук: музыка, эффекты и мультяшное бормотание, всё синтезировано. python3 audio.py out.wav"""
import numpy as np, sys
from scipy.signal import butter, sosfilt, lfilter
from scipy.io import wavfile
R=44100; D=27.4; N=int(R*D); mus=np.zeros(N); fx=np.zeros(N); vo=np.zeros(N); rng=np.random.default_rng(3)
def add(b,t,x,g=1):
    i=int(t*R); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
T=lambda d: np.arange(int(d*R))/R
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def pluck(f,d=.35): t=T(d); return sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(9+5*k)) for k in range(1,6))
def bass(f,d=.3): t=T(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-t*7)*np.minimum(1,t*200)
def kick(): t=T(.16); return np.sin(2*np.pi*(50*t+3.2*(1-np.exp(-t*35))))*np.exp(-t*22)
def hat(d=.05): t=T(d); return bp(rng.normal(size=len(t)),6000,12000)*np.exp(-t*70)
def snap(): t=T(.12); return bp(rng.normal(size=len(t)),1200,4500)*np.exp(-t*38)
m=lambda n:440*2**((n-69)/12)
bt=60/124; ch=[(45,[69,72,76]),(41,[65,69,72]),(43,[67,71,74]),(40,[64,68,71])]
mel=[76,None,72,76,None,79,76,None, 77,None,72,69,None,72,74,None, 79,None,74,71,None,74,79,None, 76,None,71,68,None,71,72,None]
quiet=lambda t: .55<t<1.25 or 2.2<t<2.42 or 12.0<t<12.6 or 13.85<t<14.5
for i in range(int(D/bt*2)):
    t=i*bt/2
    if quiet(t) or t>26.6: continue
    b,tri=ch[(i//8)%4]
    if i%4==0: add(mus,t,bass(m(b)),.55); add(mus,t,kick(),.6)
    if i%4==2: add(mus,t,bass(m(b+7)),.35); add(mus,t,snap(),.35); [add(mus,t,pluck(m(n)),.13) for n in tri]
    add(mus,t,hat(),.12)
    n=mel[i%32]
    if n: add(mus,t,pluck(m(n+0)),.26)
for n in (69,73,76,81): add(mus,26.7,pluck(m(n),.7),.25)
def whoosh(d=.3): t=T(d); return bp(rng.normal(size=len(t)),500,3500)*np.sin(np.pi*t/d)**2
def popx(f=500): t=T(.09); return np.sin(2*np.pi*(f*t+f*4*t*t))*np.exp(-t*30)
def ding(f=1320): t=T(.6); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*8)
def boing(): t=T(.6); return np.sin(2*np.pi*np.cumsum(170+90*np.exp(-t*3)*np.sin(2*np.pi*11*t))/R)*np.exp(-t*5)
def crack():
    x=np.zeros(int(.35*R))
    for a in (0,.03,.055,.11): t=T(.1); i=int(a*R); x[i:i+len(t)]+=bp(rng.normal(size=len(t)),300,5000)*np.exp(-t*55)
    return x
def creak(): t=T(.5); f=120+90*t; return bp(np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*(.5+.5*np.sin(2*np.pi*23*t)),500,2200)*np.sin(np.pi*t/.5)
def boom(): t=T(.7); return np.sin(2*np.pi*(45*t+4*(1-np.exp(-t*18))))*np.exp(-t*5)
def trom():  # «уа-уа-уа»
    o=[]
    for n,d in ((62,.2),(61,.2),(60,.2),(59,.55)):
        t=T(d); f=m(n)*(1+.012*np.sin(2*np.pi*6*t)); p=2*np.pi*np.cumsum(f)/R
        o.append(sum(np.sin(k*p)/k for k in range(1,9))*np.minimum(1,t*60)*np.minimum(1,(d-t)*30))
    return bp(np.concatenate(o),200,1800)
def purr(d): t=T(d); return bp(rng.normal(size=len(t)),60,400)*(.5+.5*np.sin(2*np.pi*24*t))**2*(.6+.4*np.sin(2*np.pi*.8*t))
V=[(750,1200),(500,1800),(320,2300),(520,950),(360,800)]
def babble(t0,t1,f0,up=1.):
    t=t0
    while t<t1-.05:
        d=rng.uniform(.085,.13); x=T(d); q=(t-t0)/(t1-t0); f=f0*(1+rng.uniform(-.1,.1)+up*.25*q)*(1+.08*np.sin(np.pi*x/d))
        p=2*np.pi*np.cumsum(f)/R; src=sum(np.sin(k*p)/k for k in range(1,22)); a,b=V[rng.integers(5)]
        y=bp(src,a*.75,a*1.3)+.6*bp(src,b*.85,b*1.2)+.1*src
        add(vo,t,y*np.minimum(1,x*90)*np.minimum(1,(d-x)*60),.5); t+=d+rng.uniform(.005,.03)
S=[0,3.4,8.4,13.8,17.4,23.6]
for k in (0,.12,.24,.36): add(fx,k,snap(),.5)
add(fx,.5,creak(),.6); add(fx,1.0,boom(),.6); add(fx,1.25,whoosh(.45),.7); add(fx,1.75,ding(1760),.3)
add(fx,2.35,boom(),.9); add(vo,0,np.zeros(1)); babble(2.45,3.2,210,1.4)
add(fx,S[1],whoosh(),.5); add(fx,S[1]+.1,popx(),.5); babble(S[1]+.15,S[1]+1.2,170,1.2)
add(fx,S[1]+1.4,popx(620),.5); babble(S[1]+1.45,S[1]+2.5,255,.5)
for i in range(26): add(fx,S[1]+2.7+i*.045,popx(rng.uniform(350,900)),.28)
add(fx,S[1]+3.85,trom(),.33)
add(fx,S[2],whoosh(),.5); add(fx,S[2]+.9,popx(400),.6); add(fx,S[2]+1.1,ding(880),.3)
babble(S[2]+2.0,S[2]+2.9,170,1); add(fx,S[2]+1.95,popx(),.5); add(fx,S[2]+3.25,popx(620),.5); babble(S[2]+3.3,S[2]+4.2,255,.3)
add(fx,S[3],whoosh(),.4); add(fx,S[3]+.35,whoosh(.36),.5); add(fx,S[3]+.72,crack(),1.); add(fx,S[3]+.78,boing(),.6)
add(fx,S[3]+1.2,whoosh(.35),.5); add(fx,S[3]+1.6,popx(),.5); add(fx,S[3]+1.7,purr(1.8),1.6)
add(fx,S[4],whoosh(),.4)
for i in range(3): add(fx,S[4]+.45+i*1.35,popx(520),.4); add(fx,S[4]+.55+i*1.35,ding(1047*1.122**(i*2)),.3)
add(fx,S[5],whoosh(),.4); add(fx,S[5]+.35,popx(),.5); add(fx,S[5]+.45,ding(1568),.3)
n=lambda x:x/np.abs(x).max()
env=lfilter([.0006],[1,-.9994],np.abs(n(vo))); duck=1-.55*np.minimum(1,env*7)
mix=.40*n(mus)*duck+.55*n(fx)+.50*n(vo); mix=np.tanh(mix*1.25); mix[-int(.15*R):]*=np.linspace(1,0,int(.15*R))
wavfile.write(sys.argv[1],R,(np.stack([mix,mix],1)*.89*32767).astype('int16'))
