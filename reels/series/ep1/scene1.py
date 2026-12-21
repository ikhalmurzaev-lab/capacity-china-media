import bpy, sys, math, os
from math import radians as R, sin, cos, pi
from mathutils import Vector
W,H,SPP=int(os.environ.get('W',540)),int(os.environ.get('H',960)),int(os.environ.get('SPP',32))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def mat(n,c,rough=.5,sss=0,noise=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.12,.05,.03)
    if coat: b.inputs['Coat Weight'].default_value=coat
    if noise:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=6
        bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.02
        nt.links.new(t.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def hx(h): return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
SKIN=mat('skin',hx('E8A77C'),.45,.15); BLUSH=mat('blush',hx('DF8468'),.5,.2); HAIR=mat('hair',hx('241A17'),.55,noise=60)
WHITE=mat('eye',(.9,.9,.9),.12,coat=.6); IRIS=mat('iris',hx('5A3218'),.2,coat=1); PUP=mat('pup',(.005,.005,.005),.08,coat=1)
VEST=mat('vest',hx('2459A8'),.75,noise=90); SHIRT=mat('shirt',hx('F3EFE6'),.8,noise=120); PANTS=mat('pants',hx('343A4C'),.8,noise=100)
SHOE=mat('shoe',hx('5B3420'),.35,coat=.4); WOOD=mat('wood',hx('D98A43'),.4,noise=14,coat=.3); BTN=mat('btn',hx('F2B134'),.3)
CARD=mat('card',hx('C99360'),.85,noise=40); CARD2=mat('card2',hx('A87342'),.85); TAPE=mat('tape',hx('F0D9A8'),.35)
MOUTH=mat('mouth',hx('4A1016'),.5); WALL=mat('wall',hx('2C8C8A'),.9); FLOOR=mat('floor',hx('E6B577'),.45,noise=8); RUG=mat('rug',hx('F07F3C'),.95,noise=150); TEETH=mat('teeth',(.9,.88,.82),.3); ORN=mat('orn',hx('F6D9A0'),.95)
def fin(o,m,p=None,sm=True):
    o.data.materials.append(m)
    if sm: 
        for f in o.data.polygons: f.use_smooth=True
    if p: o.parent=p
    return o
def sph(m,loc,sc,p=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=loc,rotation=rot); o=bpy.context.object
    o.scale=sc if hasattr(sc,'__len__') else (sc,)*3; return fin(o,m,p)
def box(m,loc,dim,p=None,rot=(0,0,0),bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=5; fin(o,m,p); return o
def tube(m,pts,r,p=None,radii=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True; c.resolution_u=16
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for i,(b,q) in enumerate(zip(s.bezier_points,pts)):
        b.co=q; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=radii[i] if radii else 1
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); c.materials.append(m)
    if p:o.parent=p
    return o
def emp(loc=(0,0,0),p=None):
    o=bpy.data.objects.new('e',None); S.collection.objects.link(o); o.location=loc; o.parent=p; return o
# ---------- set
box(FLOOR,(0,-3,-.1),(20,24,.2),bev=.01); box(WALL,(0,3.4,4),(16,.2,9),bev=.01); box(ORN,(0,3.27,.2),(16,.1,.4),bev=.04)
bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=2.35,depth=.05,location=(.1,.1,.025)); fin(bpy.context.object,RUG,sm=False)
bpy.ops.mesh.primitive_torus_add(major_radius=2.1,minor_radius=.035,major_segments=96,location=(.1,.1,.05)); fin(bpy.context.object,ORN)
# shelf + sample boxes
box(WOOD,(-1.7,3.0,4.0),(2.2,.6,.12)); 
for x,w,h,m in((-2.3,.6,.55,CARD),(-1.6,.5,.75,CARD2),(-1.0,.45,.4,CARD)): box(m,(x,3.0,4.06+h/2),(w,.45,h),bev=.02)
# window glow
GL=mat('gl',hx('FFE3AE')); b=GL.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.78,.45,1); b.inputs['Emission Strength'].default_value=1.6
box(GL,(1.75,3.3,4.2),(1.5,.06,1.9),bev=.02); box(ORN,(1.75,3.25,4.2),(.09,.09,1.9)); box(ORN,(1.75,3.25,4.2),(1.5,.09,.09))
for d,l in(((1.7,.12,.12),(1.75,3.25,5.2)),((1.7,.2,.12),(1.75,3.22,3.2)),((.12,.12,2.1),(.95,3.25,4.2)),((.12,.12,2.1),(2.55,3.25,4.2))): box(ORN,l,d)
# ---------- chair (seat top at z=1.2)
CH=emp((0,.15,0)); seat=box(WOOD,(0,0,1.13),(1.45,1.3,.14),CH,bev=.06)
for x in(-.6,.6): box(WOOD,(x,.55,1.95),(.12,.12,1.7),CH,bev=.05)
for z in(1.75,2.2,2.65): box(WOOD,(0,.55,z),(1.2,.07,.2),CH,bev=.03)
legs={}
for k,(x,y) in{'fl':(-.58,-.5),'fr':(.58,-.5),'bl':(-.58,.5),'br':(.58,.5)}.items():
    e=emp((x,y,1.06),CH); box(WOOD,(0,0,-.5),(.13,.13,1.06),e,bev=.05); legs[k]=e
# ---------- Erlan
ER=emp((0,.05,1.2)); BODY=emp((0,0,0),ER)
sph(PANTS,(0,.02,.28),(.62,.52,.42),BODY); sph(SHIRT,(0,.03,.83),(.6,.47,.68),BODY)
# vest = slightly larger, front opening formed by shirt strip + tie-less placket
v=sph(VEST,(0,.03,.83),(.70,.565,.76),BODY)
nt=VEST.node_tree; L=nt.links; pb=nt.nodes['Principled BSDF']; N_=nt.nodes.new
def mth(op,a,b=None):
    n=N_('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L.new(q,n.inputs[i])
    return n.outputs[0]
sp=N_('ShaderNodeSeparateXYZ'); L.new(N_('ShaderNodeTexCoord').outputs['Object'],sp.inputs[0])
wd_=mth('MULTIPLY',mth('MAXIMUM',mth('ADD',sp.outputs[2],.12),0),.62)
op_=mth('MULTIPLY',mth('LESS_THAN',mth('ABSOLUTE',sp.outputs[0]),wd_),mth('LESS_THAN',sp.outputs[1],0))
mx=N_('ShaderNodeMix'); mx.data_type='RGBA'; L.new(op_,mx.inputs[0]); mx.inputs[6].default_value=(*hx('2459A8'),1); mx.inputs[7].default_value=(*hx('F3EFE6'),1); L.new(mx.outputs[2],pb.inputs['Base Color'])
for z in(.35,.58,.8): sph(BTN,(0,-.57+abs(z-.75)*.1,z),(.05,.03,.05),BODY)
tube(SHIRT,[(-.24,-.12,1.5),(-.12,-.38,1.42),(0,-.45,1.3)],.07,BODY); tube(SHIRT,[(.24,-.12,1.5),(.12,-.38,1.42),(0,-.45,1.3)],.07,BODY)
HEAD=emp((0,-.02,1.55),BODY)
sph(SKIN,(0,0,.62),(.72,.64,.68),HEAD); sph(SKIN,(0,-.05,.35),(.68,.58,.45),HEAD)
for s in(-1,1):
    sph(SKIN,(s*.71,.05,.52),(.12,.09,.18),HEAD); sph(BLUSH,(s*.43,-.44,.34),(.17,.1,.12),HEAD)
# hair
sph(HAIR,(0,.13,.86),(.73,.62,.52),HEAD); 
for i in range(7):
    a=-.55+i*.18; tube(HAIR,[(a*.85,-.1,1.32-abs(a)*.25),(a+.06,-.38,1.36-abs(a)*.3),(a+.12,-.52,1.2-abs(a)*.2)],.13,HEAD,[1,.95,.35])
for s in(-1,1): sph(HAIR,(s*.66,.06,.78),(.1,.24,.24),HEAD)
EY=[];LID=[];BR=[]
for s in(-1,1):
    e=emp((s*.25,-.5,.66),HEAD); sph(WHITE,(0,0,0),(.2,.15,.23),e)
    g=emp((0,0,0),e); sph(IRIS,(-s*.02,-.115,0),(.105,.05,.115),g); sph(PUP,(-s*.02,-.15,0),(.06,.025,.068),g); sph(WHITE,(-s*.02+.035,-.172,.045),.02,g)
    EY.append((e,g))
    b=emp((s*.27,-.58,.98),HEAD); tube(HAIR,[(-.2*s*-1*-1,0,-.02),(0,-.045,.045),(.2*s,.05,-.03)],.062,b,[1,1.1,.6]); BR.append(b)
sph(SKIN,(0,-.68,.46),(.14,.15,.12),HEAD)
for s in(-1,1): tube(HAIR,[(0,-.69,.32),(s*.2,-.68,.3),(s*.38,-.56,.22),(s*.47,-.5,.29)],.1,HEAD,[.9,1.15,.75,.15])
MO=emp((0,-.565,.14),HEAD); sph(MOUTH,(0,0,0),(.15,.07,.13),MO); sph(TEETH,(0,-.03,.075),(.1,.045,.03),MO)
# limbs: dynamic curves
def limb(m,r,n=3):
    o=tube(m,[(0,0,0)]*n,r); return o
def setl(o,pts,f):
    for b,q in zip(o.data.splines[0].bezier_points,pts):
        b.co=q
        b.keyframe_insert('co',frame=f); b.handle_left_type=b.handle_right_type='AUTO'
        b.keyframe_insert('handle_left',frame=f); b.keyframe_insert('handle_right',frame=f)
ARM=[limb(SHIRT,.17) for _ in 'ab']; HND=[]
for s in(-1,1):
    h=emp(); sph(SKIN,(0,0,0),(.17,.14,.18),h)
    for j in(-1,0,1): sph(SKIN,(j*.09,-.05,-.15),(.055,.06,.1),h)
    sph(SKIN,(-s*.16,-.05,.0),(.06,.06,.1),h); HND.append(h)
SHD=[sph(SHIRT,(0,0,0),.2) for _ in 'ab']
LEG=[limb(PANTS,.22) for _ in 'ab']; FT=[]
for s in(-1,1):
    f=emp(); sph(SHOE,(0,-.14,.12),(.2,.36,.16),f); FT.append(f)
# ---------- Box character
BX=emp((-1.32,-.95,.05)); BX.rotation_euler=(0,0,R(22)); BB=emp((0,0,0),BX)
box(CARD,(0,0,.45),(.95,.8,.85),BB,bev=.035); box(TAPE,(0,-.403,.72),(.2,.01,.32),BB,bev=.004); box(TAPE,(0,0,.879),(.2,.8,.01),BB,bev=.004)
FL=[]
for s in(-1,1):
    e=emp((s*.47,0,.87),BB); box(CARD2,(s*.22,0,0),(.44,.78,.025),e,bev=.01); FL.append((s,e))
BE=[]
for s in(-1,1):
    e=emp((s*.2,-.41,.5),BB); sph(WHITE,(0,0,0),(.155,.09,.18),e); g=emp((0,0,0),e); sph(PUP,(0,-.075,0),(.07,.03,.08),g); sph(WHITE,(.028,-.105,.035),.018,g); BE.append((e,g))
BM=emp((0,-.41,.2),BB); sph(MOUTH,(0,0,0),(.1,.03,.05),BM)
# ---------- lights & cam
def area(loc,tgt,size,e,c):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3.6,-4.2,5.6),(0,0,1.8),2.2,620,(1,.86,.7)); area((4.2,-3,3),(0,0,1.6),3,170,(.62,.78,1)); area((2.4,2.6,5.4),(0,0,2.2),1.2,420,(1,.75,.45))
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.75,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.35
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.lens=50
CT=emp((0,0,1.9)); cam.location=(.55,-10.6,2.7); k=cam.constraints.new('TRACK_TO'); k.target=CT; k.track_axis='TRACK_NEGATIVE_Z'; k.up_axis='UP_Y'
cd.dof.use_dof=True; cd.dof.focus_object=HEAD; cd.dof.aperture_fstop=1.4
# ---------- animation: pure functions of time
def ss(a,b,t): x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b)) if hasattr(a,'__len__') else a+(b-a)*x
def key(o,f,**k):
    for a,v in k.items(): setattr(o,a,v); o.keyframe_insert(a,frame=f)
FPS=24; DUR=4.0; T1=1.05; TB=1.75; TF=2.12   # sits, crack, hits floor
def pose(t,f):
    sit=ss(.25,T1,t); fall=max(0,min(1,(t-TB)/(TF-TB)))**2; sq=math.exp(-max(0,t-T1)*9)*sin(max(0,t-T1)*26)*.09 if t>T1 else 0
    im=math.exp(-max(0,t-TF)*6)*sin(max(0,t-TF)*24)*.16 if t>TF else 0
    pre=ss(TB-.42,TB-.2,t)*(1-fall)            # notices the crack
    z=lerp(lerp(2.0,1.2,sit),.2,fall); y=lerp(lerp(-.55,.05,sit),.12,fall); tilt=lerp(0,-9,fall)+sin(t*70)*pre*1.2
    key(ER,f,location=(0,y,z),rotation_euler=(R(lerp(lerp(14,0,sit),-7,fall)),0,R(0)))
    key(BODY,f,scale=(1+sq+im,1+sq+im,1-sq-im),rotation_euler=(0,R(tilt*.4),0))
    after=ss(TF+.05,TF+.35,t); smug=ss(T1-.2,T1+.1,t)*(1-ss(TB-.42,TB-.3,t))
    look=ss(TF+.75,TF+1.0,t)                   # looks at the box
    key(HEAD,f,rotation_euler=(R(-6*smug+10*pre+6*after*(1-look)+im*60),R(5*smug*sin(t*5)),R(-26*look)),location=(0,-.02,1.55-.06*im*5))
    wide=max(pre,fall if t<TF else 1-.35*look)
    blink=1-.92*math.exp(-((t-(TF+.6))/.05)**2)
    for i,(e,g) in enumerate(EY):
        key(e,f,scale=(1+.16*wide,1,(1+.3*wide)*lerp(1,.42,smug)*blink)); key(g,f,location=(-.055*look,0,-.05*pre+(.04*after*(1-look))-.02*look),scale=(1-.25*wide,1,1-.25*wide))
        s=(-1,1)[i]; key(BR[i],f,location=(s*.27,-.58,.95+.09*wide+.03*smug),rotation_euler=(0,R(s*(14*wide-6*smug)),0))
    op=max(.12,fall if t<TF else 1-.6*look,.35*pre); key(MO,f,scale=(1+.25*op-.5*smug,1,.25+1.15*op))
    # chair
    for kx,(sx,sy) in{'fl':(-1,-1),'fr':(1,-1),'bl':(-1,1),'br':(1,1)}.items():
        a=fall*(96+8*sx*sy); w=pre*9*(1 if kx=='fl' else .3)
        key(legs[kx],f,rotation_euler=(R(-sy*a*.55-sy*w),R(-sx*a*.83-sx*w),0))
    key(legs['fr'],f,location=(.58+1.0*ss(TB,TF+.35,t),-.5-.75*ss(TB,TF+.35,t),1.06+.12*fall+.9*sin(pi*ss(TB,TF+.35,t))),rotation_euler=(R(90*fall),R(-430*ss(TB,TF+.35,t)),R(35*fall)))
    key(CH,f,location=(0,.15,-.97*fall),rotation_euler=(R(-5*fall),R(tilt*.5+lerp(0,5,fall)),R(3*fall)))
    # arms: shoulders in world
    M=lambda v: tuple(Vector((v[0]*(1+im*.5),y+v[1],z+v[2]*(1-im*.6))))
    for i,s in enumerate((-1,1)):
        sh=M((s*.56,0,1.22)); knee=(s*.55,-.72,lerp(1.42,.95,fall)); 
        rest=(s*.62,-.72,lerp(2.15,1.52,sit)); 
        up=(s*(1.25+.08*sin(t*40)),-.35,z+1.9); flo=(s*1.05,-.3,.32)
        h=lerp(rest,(s*.85,-.15,1.3),pre) ; h=lerp(h,up,min(1,fall*2)); h=lerp(h,flo,ss(TF,TF+.28,t))
        if t<T1: h=lerp((s*.95,-.45,2.95-.2*sin(t*6)),rest,sit)
        mid=lerp(sh,h,.5); mid=(mid[0]+s*.24,mid[1]+.12,mid[2]-.1)
        setl(ARM[i],[sh,mid,h],f); key(SHD[i],f,location=sh); key(HND[i],f,location=h,rotation_euler=(R(170*min(1,fall*2)*(1-ss(TF,TF+.28,t))),0,R(s*10)))
        hp=M((s*.3,-.1,.22)); kick=fall*(1-0) 
        kn=lerp(lerp((s*.33,-.85,1.35),(s*.42,-1.0,1.33),sit),(s*.55,-1.0,.62+.25*math.exp(-max(0,t-TF)*5)*(t>TF)),fall)
        ft=lerp((s*.4,-1.05,.05),(s*.72,-1.75,.1+.7*math.exp(-max(0,t-TF)*6)*(t>TF)),fall)
        setl(LEG[i],[hp,kn,(ft[0],ft[1]+.05,ft[2]+.2)],f); key(FT[i],f,location=ft,rotation_euler=(R(-62*fall),0,R(s*14)))
    # box
    sc=ss(TB,TB+.15,t); jmp=.55*max(0,sin(pi*min(1,max(0,(t-TF)/.38)))); key(BX,f,location=(-1.32-.12*sc,-.95,.05+jmp))
    key(BB,f,scale=(1-.08*jmp,1,1+.16*jmp+.03*sin(t*5)),rotation_euler=(0,R(sin(t*60)*1.6*sc*(1-ss(TF+1,TF+1.5,t))),0))
    for i,(e,g) in enumerate(BE):
        bl=1-.9*math.exp(-((t-.7)/.05)**2)
        key(e,f,scale=(1+.35*sc,1,(1+.4*sc)*bl)); key(g,f,location=(.045+.01*sc,0,.03-.04*fall),scale=(1-.4*sc,1,1-.4*sc))
    key(BM,f,scale=(1+.2*sc,1,.35+2.0*sc))
    for s,e in FL: key(e,f,rotation_euler=(0,R(-s*(20+50*sc+14*sin(t*22)*sc)),0))
    p=ss(TF+.5,DUR,t); sh=math.exp(-max(0,t-TF)*8)*(t>TF)*.09
    key(CT,f,location=(-.2-.25*p,0,lerp(1.95,1.5,ss(TB,TF+.5,t))+sh*sin(t*75))); key(cam,f,location=(.55-.5*p,lerp(-10.8,-9.4,p),2.7-.5*p))
N=int(DUR*FPS)
for f in range(N): pose(f/FPS,f)
S.render.engine='CYCLES'; c=S.cycles; c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.06
c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.caustics_reflective=c.caustics_refractive=False
S.render.use_persistent_data=True; S.render.resolution_x=W; S.render.resolution_y=H; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
import time
for f in eval(sys.argv[2]):
    p=f'{out}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t0=time.time(); S.frame_set(f); S.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
