import cairocffi as C,cv2,numpy as np,subprocess,glob
W,H=1080,1920
def card(lines,y0,size):
    s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);c.select_font_face('Inter Display',0,1);c.set_font_size(size);y=y0
    for tx,bg,fg in lines:
        xb,yb,w,h,_,_=c.text_extents(tx);pw=w+70;ph=size*1.35;x=(W-pw)/2;r=24
        c.new_sub_path()
        for cx,cy,a in((x+pw-r,y+r,-1.5708),(x+pw-r,y+ph-r,0),(x+r,y+ph-r,1.5708),(x+r,y+r,3.14159)): c.arc(cx,cy,r,a,a+1.5708)
        c.close_path();c.set_source_rgb(*bg);c.fill();c.set_source_rgb(*fg);c.move_to(x+35-xb,y+size*1.02);c.show_text(tx);y+=ph+12
    return np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).copy()
NV=(.055,.11,.22);OR=(.98,.68,.22);WH=(1,1,1)
A=card([('Образец',NV,WH),('был идеальный',OR,NV)],150,84); B=card([('Серия 1',OR,NV),('Скоро',NV,WH)],150,84)
def ov(im,l,a):
    al=(l[...,3:]/255.*a).astype(np.float32); return (im*(1-al)+l[...,:3]*a).astype(np.uint8)
fr=[cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4) for p in sorted(glob.glob('shot1/*.jpg'))]
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -i s.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart test3d.mp4'.split(),stdin=subprocess.PIPE)
for i in range(int(5.5*24)):
    t=i/24;im=fr[min(i//2,len(fr)-1)]
    if .95<=t<3.9: im=ov(im,A,min(1,(t-.95)/.12))
    elif t>=4.05: im=ov(im,B,min(1,(t-4.05)/.12))
    p.stdin.write(im.tobytes())
p.stdin.close();p.wait()
