"""Оригинальный звук: музыка и эффекты синтезированы, голоса нет (мультяшное бормотание). python3 audio.py out.wav"""
import os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../2026-12-21_500_divanov/audio.py')).read().split('S=[0,3.4')[0]
D_ = 22.4
src = src.replace('D=27.4', f'D={D_}').replace('26.6', f'{D_ - .8}').replace('(mus,26.7', f'(mus,{D_ - .7}')
src = re.sub(r'quiet=lambda t:.*', 'quiet=lambda t: .95<t<2.4 or 7.6<t<8.7 or 13.9<t<15.0', src)
exec(src)
add(fx,.02,whoosh(.25),.5); add(fx,.36,popx(400),.6); add(fx,.75,creak(),.8); add(fx,1.0,crack(),1.1); add(fx,1.22,boom(),1.); add(fx,1.26,boing(),.5)
babble(1.35,2.15,190,1.4); add(fx,2.3,popx(320),.5); babble(2.7,3.3,140,-.4)
S=[4.0,7.6,11.4,15.8]
for i,n_ in enumerate((76,79,83,88)): add(fx,S[0]+.05+i*.07,ding(m(n_)),.22)
add(fx,S[0]+1.45,whoosh(.25),.4); babble(S[0]+1.55,S[0]+2.7,175,1.); add(fx,S[0]+2.9,ding(1760),.25)
add(fx,S[1],whoosh(.4),.6); add(fx,S[1]+.6,trom(),.40); add(fx,S[1]+2.5,popx(300),.5); babble(S[1]+2.6,S[1]+3.4,210,-.6)
add(fx,S[2],whoosh(),.4); add(fx,S[2]+.35,whoosh(.4),.5); add(fx,S[2]+.8,ding(1320),.35); add(fx,S[2]+1.6,whoosh(.35),.5); add(fx,S[2]+2.05,popx(300),.6); add(fx,S[2]+2.1,boing(),.35)
babble(S[2]+3.15,S[2]+4.0,280,.3)
add(fx,S[3],whoosh(),.4)
for i in range(3): add(fx,S[3]+.7+i*.75,popx(520),.4); add(fx,S[3]+.75+i*.75,ding(1047*1.122**(i*2)),.3)
add(fx,S[3]+3.3,popx(),.5); add(fx,S[3]+3.35,ding(1568),.35)
n=lambda x:x/np.abs(x).max()
env=lfilter([.0006],[1,-.9994],np.abs(n(vo))); duck=1-.55*np.minimum(1,env*7)
mix=.40*n(mus)*duck+.55*n(fx)+.42*n(vo); mix=np.tanh(mix*1.25); mix[-int(.15*R):]*=np.linspace(1,0,int(.15*R))
wavfile.write(sys.argv[1],R,(np.stack([mix,mix],1)*.89*32767).astype('int16'))
