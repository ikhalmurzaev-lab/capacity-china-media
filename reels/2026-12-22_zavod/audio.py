"""Оригинальный звук: музыка и эффекты синтезированы, голоса нет (мультяшное бормотание). python3 audio.py out.wav"""
import os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../2026-12-21_500_divanov/audio.py')).read().split('S=[0,3.4')[0]
D_ = 16.8
src = src.replace('D=27.4', f'D={D_}').replace('26.6', f'{D_ - .8}').replace('(mus,26.7', f'(mus,{D_ - .7}')
src = re.sub(r'quiet=lambda t:.*', 'quiet=lambda t: 1.2<t<2.5 or 8.6<t<9.4 or 13.7<t<14.8', src)
exec(src)
def fall(T0,d):
    add(fx,T0-.5,creak(),.9); add(fx,T0,whoosh(d+.05),.7); add(fx,T0+d,boom(),1.2); add(fx,T0+d,crack(),.6); add(fx,T0+d+.06,boing(),.35)
add(fx,0,popx(420),.7)
for i in range(4): add(fx,.12+i*.3,popx(240+20*(i%2)),.18)
babble(.15,1.05,180,1.); fall(1.75,.36); babble(2.2,2.8,215,1.3); add(fx,2.55,popx(320),.5); add(fx,3.0,trom(),.45)
S=[4.0,6.7,9.7,13.0]
add(fx,S[0],whoosh(.2),.3)
for a_,f_ in ((.25,88),(1.0,91),(1.75,95)): add(fx,S[0]+a_-.12,whoosh(.15),.35); add(fx,S[0]+a_,popx(300),.7); add(fx,S[0]+a_+.03,ding(m(f_)),.3)
add(fx,S[0]+2.05,creak(),.4)
for i in range(15): add(fx,S[1]+.10+i*.105,ding(m(91+(i*5)%9)),.13); add(fx,S[1]+.52+i*.105,popx(210+9*i),.3)
add(fx,S[1]+2.0,snap(),.5); add(fx,S[1]+2.42,boing(),.6); babble(S[1]+2.42,S[1]+2.58,330,1.5); add(fx,S[1]+2.95,ding(2093),.35)
for i in range(3): add(fx,S[2]+.35+i*.55,popx(520),.45); add(fx,S[2]+.38+i*.55,ding(1047*1.122**(i*2)),.32)
babble(S[2]+2.1,S[2]+2.8,280,.6)
add(fx,S[3],whoosh(.25),.35); babble(S[3]+.1,S[3]+.75,185,1.); fall(S[3]+1.05,.31); add(fx,S[3]+1.8,trom(),.4)
for a_ in (2.2,2.45): add(fx,S[3]+a_,popx(900),.2)
add(fx,S[3]+2.1,ding(1568),.35)
n=lambda x:x/np.abs(x).max()
env=lfilter([.0006],[1,-.9994],np.abs(n(vo))); duck=1-.55*np.minimum(1,env*7)
mix=.40*n(mus)*duck+.55*n(fx)+.42*n(vo); mix=np.tanh(mix*1.25); mix[-int(.15*R):]*=np.linspace(1,0,int(.15*R))
wavfile.write(sys.argv[1],R,(np.stack([mix,mix],1)*.89*32767).astype('int16'))
