"""Оригинальный звук: музыка и эффекты синтезированы, голоса нет (мультяшное бормотание). python3 audio.py out.wav"""
import os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../2026-12-21_500_divanov/audio.py')).read().split('S=[0,3.4')[0]
D_ = 18.9
src = src.replace('D=27.4', f'D={D_}').replace('26.6', f'{D_ - .8}').replace('(mus,26.7', f'(mus,{D_ - .7}')
src = re.sub(r'quiet=lambda t:.*', 'quiet=lambda t: .9<t<2.5 or 6.3<t<7.3 or 11.1<t<12.0 or 15.9<t<17.1', src)
exec(src)
def fall(T0):
    add(fx,T0-.48,creak(),.9); add(fx,T0,crack(),1.2); add(fx,T0+.22,boom(),1.1); add(fx,T0+.26,boing(),.5)
    for k,x in enumerate((.42,.55,.64)): add(fx,T0+x,popx(260-30*k),.35-.08*k)
add(fx,0,popx(420),.7); add(fx,.02,ding(1320),.2); fall(1.45); babble(1.8,2.35,195,1.4); add(fx,2.55,popx(320),.5); babble(2.8,3.4,140,-.4)
S=[3.8,6.3,9.1,12.7,15.5]
for i,n_ in enumerate((76,79,83,88)): add(fx,S[0]+.05+i*.07,ding(m(n_)),.22)
add(fx,S[0]+.7,whoosh(.25),.4); babble(S[0]+.8,S[0]+1.7,175,1.); add(fx,S[0]+1.8,ding(1760),.25)
add(fx,S[1],whoosh(.4),.6); add(fx,S[1]+.35,trom(),.45); add(fx,S[1]+1.0,popx(300),.5); babble(S[1]+1.8,S[1]+2.5,215,-.6)
add(fx,S[2],whoosh(),.4)
for a_ in (.10,.90): add(fx,S[2]+a_,whoosh(.25),.5); add(fx,S[2]+a_+.38,popx(700),.5)
add(fx,S[2]+.55,ding(1320),.35); add(fx,S[2]+1.38,boing(),.45); add(fx,S[2]+2.0,boom(),.5); babble(S[2]+2.2,S[2]+3.0,280,.3)
add(fx,S[3],whoosh(),.4)
for i in range(3): add(fx,S[3]+.2+i*.45,popx(520),.4); add(fx,S[3]+.25+i*.45,ding(1047*1.122**(i*2)),.3)
add(fx,S[3]+1.68,boom(),.55); add(fx,S[3]+1.7,snap(),.5)
add(fx,S[4],whoosh(.2),.3); fall(S[4]+.95); add(fx,S[4]+1.6,trom(),.4); add(fx,S[4]+2.3,popx(),.5); add(fx,S[4]+2.35,ding(1568),.35)
n=lambda x:x/np.abs(x).max()
env=lfilter([.0006],[1,-.9994],np.abs(n(vo))); duck=1-.55*np.minimum(1,env*7)
mix=.40*n(mus)*duck+.55*n(fx)+.42*n(vo); mix=np.tanh(mix*1.25); mix[-int(.15*R):]*=np.linspace(1,0,int(.15*R))
wavfile.write(sys.argv[1],R,(np.stack([mix,mix],1)*.89*32767).astype('int16'))
