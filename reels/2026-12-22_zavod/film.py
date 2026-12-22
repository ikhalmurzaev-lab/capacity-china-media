"""3D-серия «Образец был идеальный» (Blender/Cycles, модуль bpy).
python3 film.py still OUTDIR t1 t2 ...   |   python3 film.py render OUTDIR start end"""
import bpy, math, sys, os, random, time
from mathutils import Vector
W, H, FPS = 720, 1280, 12          # анимация «по двойкам»; дальше собирается в 1080x1920
CUTS = [0, 4.0, 6.7, 9.7, 13.0, 16.8]
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def ez(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def back(t, a, d=.4):
    x = cl((t - a) / d); return 0. if x <= 0 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
mix = lambda a, b, k: a + (b - a) * k
MATS = {}
def mat(name, col, rough=.5, metal=0., sss=0., emit=0., coat=0.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    c = (*col, 1)
    p.inputs['Base Color'].default_value = c; p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.12, .05, .03)
    if coat: p.inputs['Coat Weight'].default_value = coat
    if emit: p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
def link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = rot; o.scale = sc if isinstance(sc, tuple) else (sc,) * 3; return o
def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)): return link(bpy.data.objects.new('e', None), parent, loc, rot)
_mesh = {}
def base(kind):
    if kind in _mesh: return _mesh[kind]
    if kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1)
    if kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1)
    if kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; me = o.data; bpy.data.objects.remove(o)
    if kind != 'cube':
        for p in me.polygons: p.use_smooth = (len(p.vertices) < 5)
    _mesh[kind] = me; return me
def put(kind, m, parent, loc, sc, rot=(0, 0, 0)):
    me = base(kind).copy(); me.materials.clear(); me.materials.append(m)
    return link(bpy.data.objects.new(kind, me), parent, loc, rot, sc)
sph = lambda m, p, loc, sc, rot=(0, 0, 0): put('sph', m, p, loc, sc, rot)
cyl = lambda m, p, loc, sc, rot=(0, 0, 0): put('cyl', m, p, loc, sc, rot)
def box(m, p, loc, size, r=.03, rot=(0, 0, 0)):
    """кубик с фаской; размеры зашиты в сетку, чтобы фаска была ровной"""
    me = base('cube').copy(); me.materials.clear(); me.materials.append(m)
    for v in me.vertices: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = link(bpy.data.objects.new('box', me), p, loc, rot)
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, min(size) * .49); b.segments = 4
    for q in me.polygons: q.use_smooth = True
    return o
def lathe(m, p, prof, loc=(0, 0, 0), sc=(1, 1, 1), n=48):
    """тело вращения с мягким сглаживанием: prof = [(r, z), ...]"""
    vs, fs = [], []
    for r, z in prof:
        for i in range(n): a = 2 * math.pi * i / n; vs.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    fs += [tuple(range(n - 1, -1, -1)), tuple(range((len(prof) - 1) * n, len(prof) * n))]
    me = bpy.data.meshes.new('l'); me.from_pydata(vs, [], fs); me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    o = link(bpy.data.objects.new('l', me), p, loc, (0, 0, 0), sc); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2; return o
def tube(m, p, pts, r):
    """гладкая трубка по точкам, радиус r; точки можно менять в кадре через set_tube"""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); cu.materials.append(m)
    o = link(bpy.data.objects.new('t', cu), p); set_tube(o, pts); return o
def set_tube(o, pts):
    for b, q in zip(o.data.splines[0].bezier_points, pts):
        b.co = q; b.handle_left_type = b.handle_right_type = 'AUTO'

# ---------- цвета (как в фирменных каруселях) ----------
SKIN = lambda: mat('skin', (.80, .40, .22), .45, sss=.25)
SKIN2 = lambda: mat('skin2', (.88, .50, .32), .45, sss=.25)
NAVY = lambda: mat('navy', (.018, .045, .16), .65)
GOLD = lambda: mat('gold', (.90, .46, .05), .45)
WHITE = lambda: mat('white', (.88, .87, .84), .5)
HAIR = lambda: mat('hair', (.018, .012, .012), .38)
EYE = lambda: mat('eye', (.93, .93, .93), .08, coat=1.)
PUP = lambda: mat('pup', (.012, .008, .008), .05, coat=1.)
GLINT = lambda: mat('glint', (1, 1, 1), .2, emit=2.5)
MOUTH = lambda: mat('mouth', (.16, .012, .018), .5)
KRAFT = lambda: mat('kraft', (.56, .33, .15), .8)
TAPE = lambda: mat('tape', (.78, .58, .32), .3)
WOOD = lambda: mat('wood', (.55, .27, .10), .35, coat=.4)
RED = lambda: mat('red', (.62, .035, .03), .55)

class Eye:
    """глаз: белок, зрачок, блик и веко, смотрит в -Y"""
    def __init__(s, p, loc, r, skin):
        s.g = empty(p, loc); s.r = r
        s.w = sph(EYE(), s.g, (0, 0, 0), (r, r * .72, r * 1.12)); s.pg = empty(s.g)
        s.p = sph(PUP(), s.pg, (0, 0, 0), (r * .52, r * .2, r * .58)); s.k = sph(GLINT(), s.pg, (r * .2, -r * .2, r * .26), r * .13)
        s.lid = sph(skin, s.g, (0, .0, 0), (r * 1.09, r * .84, r * 1.2)); s.lid2 = None
        bm = s.lid.data                       # верхняя половина сферы — веко, поворачивается вокруг X
        for v in bm.vertices:
            if v.co.y > .02 and v.co.z < 0: v.co.y *= .6
            if v.co.z < 0: v.co.z = 0
    def set(s, look=(0, 0), close=.12, wide=1.):
        r = s.r; x, z = look[0] * r * .38, look[1] * r * .4
        y = -.72 * r * math.sqrt(max(.05, 1 - (x / r) ** 2 - (z / (r * 1.12)) ** 2))
        s.pg.location = (x, y + r * .03, z); s.g.scale = (wide, 1, wide); s.pg.scale = (1 / wide ** .8, 1, 1 / wide ** .8)
        s.lid.rotation_euler = (mix(-1.15, 1.45, close), 0, 0)

class Person:
    def __init__(s, who, parent=None):
        s.who = who; s.root = empty(parent); s.body = empty(s.root); er = who == 'erlan'
        sk = SKIN() if er else SKIN2(); s.sk = sk
        coat = NAVY() if er else mat('yel', (.92, .50, .03), .6); shirt = WHITE()
        w = 1. if er else .82
        for d in (-1, 1):
            sph(HAIR(), s.root, (d * .19, -.05, .07), (.13, .2, .08)); cyl(mat('pants', (.035, .04, .06), .8), s.root, (d * .18, 0, .22), (.1, .1, .32))
        lathe(coat, s.body, [(.05, .28), (.30 * w, .29), (.41 * w, .40), (.44 * w, .58), (.40 * w, .82), (.29 * w, 1.02), (.15, 1.10), (.05, 1.11)], sc=(1, .82, 1))
        if er:
            sph(shirt, s.body, (0, -.235, .86), (.15, .12, .22), (-.25, 0, 0)); box(GOLD(), s.body, (0, -.362, .80), (.075, .03, .27), .015, (-.22, 0, 0)); box(GOLD(), s.body, (0, -.325, .955), (.1, .06, .07), .02)
        else:
            for z in (.55, .72, .88): sph(WHITE(), s.body, (0, -.345 + (z - .55) * .16, z), .025)
            s.reel = cyl(RED(), s.body, (.27, -.24, .46), (.09, .09, .07), (1.57, 0, .5))
        s.head = empty(s.body, (0, 0, 1.12)); hd = s.head
        sph(sk, hd, (0, 0, .36), (.40, .37, .40) if er else (.36, .345, .39))
        for d in (-1, 1): sph(sk, hd, (d * (.40 if er else .355), .02, .33), (.07, .05, .1))
        s.nose = sph(mat('nose' + who, (.76, .36, .24) if er else (.86, .46, .34), .45, sss=.3), hd, (0, -.385 if er else -.35, .29), (.085, .08, .075) if er else (.045, .045, .042))
        for d in (-1, 1): sph(mat('blush' + who, (.85, .24, .15) if er else (.92, .30, .24), .55, sss=.3), hd, (d * .25, -.275 if er else -.25, .245), (.085, .045, .06), (0, 0, d * .55))
        ex = .145 if er else .135
        s.eyes = [Eye(hd, (d * ex, -.285 if er else -.262, .43 if er else .41), .108 if er else .112, sk) for d in (-1, 1)]
        s.brow = [tube(HAIR(), hd, [(-.09, 0, 0), (0, -.02, .02), (.09, 0, 0)], .026 if er else .014) for _ in (0, 1)]; s.ex = ex
        if er:
            for d in (-1, 1):
                for i in range(15): k = i / 14; sph(HAIR(), hd, (d * (.03 + .15 * k), -.385 + .07 * k * k, .215 - .03 * math.sin(k * 3) - .02 * k), (.055 - .028 * k, .045 - .02 * k, .045 - .022 * k), (0, d * .3, 0))
            cap = sph(HAIR(), hd, (0, .035, .43), (.42, .385, .38)); s._cut(cap, .44, .62)
            for x, z, r in ((-.2, .75, .11), (-.06, .80, .13), (.1, .80, .12), (.23, .73, .10)): sph(HAIR(), hd, (x, -.10, z), (r * 1.25, r, r * .72), (0, x * .8, 0))
        else:
            cap = sph(HAIR(), hd, (0, .04, .40), (.405, .39, .42)); s._cut(cap, .10, .55)
            for d in (-1, 1): sph(HAIR(), hd, (d * .335, -.06, .27), (.095, .20, .27), (0, d * -.08, 0))
            for x, r in ((-.17, .15), (.03, .17), (.2, .12)): sph(HAIR(), hd, (x, -.245, .665), (r, .085, .085), (.35, x * 1.1, 0))
        s.mouth = sph(MOUTH(), hd, (0, -.33, .13 if er else .155), (.07, .04, .03)); s.smile = tube(MOUTH(), hd, [(-.07, 0, 0), (0, 0, 0), (.07, 0, 0)], .012)
        s.arm = [tube(coat, s.body, [(0, 0, 0)] * 3, .088 if er else .072) for _ in (0, 1)]; s.hand = [sph(sk, s.body, (0, 0, 0), .098 if er else .082) for _ in (0, 1)]
        s.w = w; s.pose()
    def _cut(s, o, front, back_z):
        """волосы: убираем переднюю нижнюю часть шапки, чтобы открыть лицо"""
        for v in o.data.vertices:
            lim = mix(-.35, front + .25, cl((-v.co.y + .15) / .55))
            if v.co.z < lim: v.co.z = lim; v.co.x *= .93; v.co.y *= .93
    def pose(s, look=(0, 0), close=.12, wide=1., brow=0., bz=0., mouth=0., smile=.5, L=(-.52, -.1, .42), R=(.52, -.1, .42), head=(0, 0, 0), sq=1.):
        """brow: -1 злой/испуганный излом вниз к носу, +1 домиком; sq — сжатие тела"""
        s.body.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); s.head.rotation_euler = head
        for e in s.eyes: e.set(look, close, wide)
        er = s.who == 'erlan'; y0 = -.375 if er else -.345; zb = (.585 if er else .56) + bz * .07 + (wide - 1) * .16
        for d, b in zip((-1, 1), s.brow): set_tube(b, [(d * (s.ex + .10), y0 + .07, zb - .035 - brow * .035), (d * s.ex, y0 + .01, zb + .012), (d * (s.ex - .085), y0, zb + brow * .055)])
        mz = .125 if er else .15; my = -.352 if er else -.318
        s.mouth.scale = (.05 + .035 * mouth, .035, max(.001, .085 * mouth)); s.mouth.location.z = mz - .03 * mouth; s.mouth.hide_render = mouth < .06
        s.smile.hide_render = mouth >= .06; c = smile * .045
        set_tube(s.smile, [(-.075, my + .02, mz + c), (0, my, mz - c * .55), (.075, my + .02, mz + c)])
        for d, a, h, q in zip((-1, 1), s.arm, s.hand, (L, R)):
            sh = Vector((d * .30 * s.w, 0, .93)); q = Vector(q); mid = (sh + q) / 2 + Vector((d * .10, .04, -.05)); set_tube(a, [sh, mid, q]); h.location = q + (q - mid).normalized() * .05

class Carton:
    """Коробка: молчит, играет глазами и клапанами"""
    def __init__(s, parent=None):
        s.root = empty(parent); s.b = empty(s.root); k = KRAFT()
        box(k, s.b, (0, 0, .31), (.72, .62, .60), .025); box(TAPE(), s.b, (0, -.001, .31), (.13, .628, .606), .025)
        s.flap = []
        for d in (-1, 1):
            h = empty(s.b, (d * .355, 0, .61)); box(k, h, (-d * .17, 0, .01), (.34, .60, .022), .008); s.flap.append(h)
        s.eyes = [Eye(s.b, (d * .145, -.31, .40), .125, k) for d in (-1, 1)]
        s.m = tube(MOUTH(), s.b, [(-.05, 0, 0), (0, 0, 0), (.05, 0, 0)], .014); s.o = sph(MOUTH(), s.b, (0, -.31, .19), (.05, .02, .05))
        for d in (-1, 1): sph(HAIR(), s.root, (d * .2, -.08, .03), (.1, .15, .05))
        s.pose()
    def pose(s, look=(0, 0), close=.1, wide=1., smile=.5, o=0., flap=.1, sq=1.):
        s.b.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        for e in s.eyes: e.set(look, close, wide)
        for d, f in zip((-1, 1), s.flap): f.rotation_euler = (0, d * flap * 2., 0)
        s.m.hide_render = o > .06; s.o.hide_render = o <= .06; c = smile * .035; s.o.scale = (.045 + .02 * o, .02, .02 + .055 * o)
        set_tube(s.m, [(-.06, -.316, .19 + c), (0, -.316, .19 - c * .6), (.06, -.316, .19 + c)])

class Chair:
    def __init__(s, parent=None, seed=None, legr=.036):
        r = random.Random(seed); bad = seed is not None; j = (lambda a: r.uniform(-a, a)) if bad else (lambda a: 0.)
        s.root = empty(parent); s.top = empty(s.root, (0, 0, .5)); w = WOOD()
        cu = mat('cush', (.05, .30, .27), .75) if not bad else mat('cush%d' % (seed % 3), [(.05, .30, .27), (.10, .26, .20), (.03, .24, .33)][seed % 3], .8)
        box(w, s.top, (0, 0, 0), (.52, .50, .05), .02, (j(.10), j(.10), 0)); box(cu, s.top, (j(.04), 0, .05), (.47, .44, .08), .038, (j(.10), j(.10), j(.15)))
        s.back = empty(s.top, (0, .22, .02), (j(.22) - .12, j(.16), j(.12)))
        for d in (-1, 1): cyl(w, s.back, (d * .21, 0, .28), (.026, .026, .58))
        for z in (.30, .48): box(w, s.back, (0, 0, z), (.47, .035, .11), .016, (0, j(.16), 0))
        s.legs = []
        for x in (-1, 1):
            for y in (-1, 1):
                L = .5 * (1 + j(.10)); h = empty(s.top, (x * .21, y * .2, 0), (j(.16), j(.16), 0)); cyl(w, h, (0, 0, -L / 2), (legr, legr, L)); s.legs.append((h, x, y))
    def collapse(s, k):
        """k 0..1: ножки разъезжаются, сиденье падает, спинка откидывается"""
        for h, x, y in s.legs: h.rotation_euler = (y * 1.36 * k, -x * 1.30 * k * .8, 0)
        s.top.location.z = mix(.5, .10, k); s.back.rotation_euler.x = -.12 - 1.1 * k

def area(loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = col; l.spread = 1.9
    o = link(bpy.data.objects.new('a', l), None, loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def spot(loc, target, power, ang, col=(1, 1, 1)):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = power; l.spot_size = ang; l.spot_blend = .5; l.color = col; l.shadow_soft_size = .3
    o = link(bpy.data.objects.new('s', l), None, loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
CAM = None
def cam(loc, target, lens=50, dof=None):
    global CAM
    if CAM is None or CAM.name not in bpy.data.objects:
        c = bpy.data.cameras.new('c'); CAM = link(bpy.data.objects.new('c', c)); bpy.context.scene.camera = CAM
    CAM.location = loc; CAM.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36; CAM.data.dof.use_dof = dof is not None
    if dof: CAM.data.dof.focus_distance, CAM.data.dof.aperture_fstop = dof
def world(col, s):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = s
def cove(col, y=5.5, r=2.5, name=None):
    """студийный фон с плавным переходом пола в стену"""
    m = mat(name or 'cove%s' % (col,), col, .75); pts = [(-9, 0)] + [(y - r + r * math.sin(a), r - r * math.cos(a)) for a in [i * math.pi / 24 for i in range(13)]] + [(y, 9)]
    vs = [(x, p[0], p[1]) for p in pts for x in (-12, 12)]; me = bpy.data.meshes.new('c'); me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]); me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    return link(bpy.data.objects.new('c', me))
def room():
    """комната Ерлана: пол, стена, ковёр, полка с коробками, окно"""
    wd = WOOD(); cr = mat('cream', (.80, .62, .38), .7); k = KRAFT()
    box(mat('floor', (.62, .36, .17), .5), None, (0, -2, -.05), (14, 12, .1), .005); box(mat('wall', (.045, .27, .28), .85), None, (0, 2.3, 3), (14, .1, 7), .005); box(cr, None, (0, 2.22, .12), (14, .06, .24), .02)
    cyl(mat('rug', (.80, .20, .06), .95), None, (.05, .1, .008), (1.35, 1.2, .03)); cyl(cr, None, (.05, .1, .012), (1.2, 1.06, .03)); cyl(mat('rug', (.8, .2, .06)), None, (.05, .1, .016), (1.14, 1.0, .03))
    box(wd, None, (-1.05, 2.05, 1.62), (1.15, .4, .07), .02)
    for x, w, h in ((-1.4, .34, .3), (-1.02, .3, .46), (-.68, .26, .24)): box(k, None, (x, 2.05, 1.655 + h / 2), (w, .3, h), .015); box(TAPE(), None, (x, 2.048, 1.655 + h / 2), (.06, .305, h + .004), .01)
    box(mat('win', (1, .72, .40), .5, emit=2.2), None, (1.2, 2.24, 1.95), (.95, .04, 1.25), .01)
    for l, d in (((1.2, 2.2, 2.6), (1.15, .1, .09)), ((1.2, 2.18, 1.3), (1.2, .16, .09)), ((.7, 2.2, 1.95), (.09, .1, 1.3)), ((1.7, 2.2, 1.95), (.09, .1, 1.3)), ((1.2, 2.2, 1.95), (.05, .07, 1.25)), ((1.2, 2.2, 1.95), (.95, .07, .05))): box(cr, None, l, d, .015)
    world((.55, .62, .8), .4); area((-2.6, -3.4, 4.0), (0, 0, .9), 1.8, 330, (1, .85, .68)); area((3.0, -2.6, 2.2), (0, 0, .9), 2.5, 75, (.65, .80, 1)); area((1.5, 1.7, 3.3), (0, 0, 1.2), .9, 190, (1, .74, .44))
def reset():
    global CAM
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); _mesh.clear(); CAM = None
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('SPP', 20)); c.use_adaptive_sampling = True; c.adaptive_threshold = .06
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = int(os.environ.get('PCT', 100)); sc.render.use_persistent_data = True
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THR', 2))
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 15
from scenes import SCENES
def scene_at(t):
    i = max(k for k in range(len(CUTS) - 1) if t >= CUTS[k] - 1e-6); return i, t - CUTS[i]
if __name__ == '__main__':
    mode, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    ts = [float(x) for x in sys.argv[3:]] if mode == 'still' else [f / FPS for f in range(int(sys.argv[3]), int(sys.argv[4]))]
    cur, upd = None, None
    for t in ts:
        fn = f'{out}/s_{t:05.2f}.png' if mode == 'still' else f'{out}/f_{round(t * FPS):04d}.png'
        if mode == 'render' and os.path.exists(fn): continue
        i, u = scene_at(t)
        if i != cur: reset(); upd = SCENES[i](); cur = i
        t0 = time.time(); upd(u); bpy.context.scene.render.filepath = os.path.abspath(fn); bpy.ops.render.render(write_still=True); print('KADR', fn, round(time.time() - t0, 1), flush=True)
