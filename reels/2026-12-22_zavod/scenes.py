import math, random, bpy
def _f():
    import __main__ as m; return m
def word(F, m, p, s, loc, size, rot):
    cu = bpy.data.curves.new('w', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .012
    cu.font = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Bold.otf'); cu.materials.append(m); return F.link(bpy.data.objects.new('w', cu), p, loc, rot)
def facade(F, w=1.5, door=False):
    """картонный «завод»: спереди нарядный, сзади голый картон; ось падения — нижний край"""
    g = F.empty(); wall = F.mat('fac', (.86, .30, .14), .7); k = F.KRAFT(); win = F.mat('fwin', (1, .74, .32), .4, emit=1.3); cr = F.mat('cream', (.80, .62, .38), .7); dk = F.mat('dk', (.02, .10, .13), .6)
    def slab(x, z, a, b):
        F.box(wall, g, (x, -.02, z), (a, .04, b), .008); F.box(k, g, (x, .022, z), (a - .01, .04, b - .01), .008)
    if door:
        s = (w - 1.12) / 2
        for d in (-1, 1): slab(d * (w - s) / 2, 1.05, s, 2.1)
        slab(0, 2.32, w, .46); slab(0, .10, 1.12, .2); top = 2.55
    else: slab(0, .85, w, 1.7); top = 1.7
    n = 3
    for i in range(n):
        x = -w / 2 + w / n * (i + .5); slab(x - w / n * .16, top + .10, w / n * .62, .24)
    for x in (-w * .33, w * .30): F.box(wall, g, (x, .0, top + .50), (.17, .10, .58), .02); F.box(cr, g, (x, 0, top + .76), (.21, .14, .09), .02)
    if door:
        for d in (-1, 1):
            for z in (.55, 1.05, 1.55): F.box(win, g, (d * (w / 2 - (w - 1.12) / 4), -.05, z), ((w - 1.12) / 2 * .6, .03, .30), .01)
    else:
        for z in (.72, 1.08):
            for i in range(4): F.box(win, g, (-w / 2 + w / 4 * (i + .5), -.05, z), (w / 4 * .62, .03, .24), .01)
        F.box(dk, g, (0, -.05, .24), (.42, .03, .46), .01)
    zs = 2.32 if door else 1.43
    F.box(F.NAVY(), g, (0, -.055, zs), (w * .82, .04, .32), .015); word(F, F.mat('sgn', (1, .92, .75), .4, emit=.6), g, 'ЗАВОД', (0, -.085, zs), .27, (math.pi / 2, 0, 0))
    for z in (.4, 1.2): F.box(F.TAPE(), g, (0 if not door else -w * .38, .045, z), (.9 if not door else .3, .01, .10), .003, (0, .25, 0))
    return g
def smoke(F, xs, y, z):
    m = F.mat('smoke', (.93, .90, .86), .95); d = [(F.sph(m, None, (0, 0, -3), .01), x, k / 5) for x in xs for k in range(5)]
    def u(t, stop):
        for o, x, ph in d:
            age = (t * .62 + ph) % 1; born = t - age / .62
            r = .13 * math.sin(math.pi * min(1, age * 1.02)) ** .7 if born < stop and t < stop + .5 else 0
            if t > stop: r *= max(0, 1 - (t - stop) / .5)
            o.location = (x + .10 * math.sin(age * 7 + ph * 9), y, z + .75 * age) if r > .006 else (0, 0, -3); o.scale = (max(r, .001),) * 3
    return u
def dust(F, cx, cy):
    dm = F.mat('dust', (.95, .82, .62), .9); R = random.Random(5); d = [(F.sph(dm, None, (0, 0, -2), .01), i * .45 + R.uniform(-.2, .2), R.uniform(.7, 1.2)) for i in range(14)]
    def u(q):
        for o, a, v in d:
            g = 1 - math.exp(-5 * max(q, 0)); r = .085 * math.sin(math.pi * min(1, q / .8)) if q > 0 else 0
            o.location = (cx + math.cos(a) * v * g, cy + math.sin(a) * v * g * .8, .06 + .2 * g) if r > .004 else (0, 0, -2); o.scale = (max(r, .001),) * 3
    return u
def drop(F, t, T0, d=.36):
    k = F.cl((t - T0) / d); a = 1.545 * k ** 2.2
    if k >= 1: a -= .10 * math.exp(-7 * (t - T0 - d)) * abs(math.sin(15 * (t - T0 - d)))
    return a
def s1():
    F = _f(); F.room(); fa = facade(F); fa.location = (.44, .05, 0); er = F.Person('erlan'); er.root.location = (-.68, -.35, 0); er.root.scale = (.88,) * 3; sm = smoke(F, (.44 - .495, .44 + .45), .05, 2.52)
    bx = F.Carton(); bx.root.location = (.44, .75, 0); du = dust(F, .44, -.9); TC, TF = 1.75, 2.11
    def u(t):
        pre = F.ez(t, 1.2, 1.35) * (t < TC); fa.rotation_euler = (drop(F, t, TC), .035 * pre * math.sin(t * 42), 0); du(t - TF); sm(t + 2, TC + 2)
        sh = .04 * math.sin(44 * t) * math.exp(-5 * (t - TF)) if t > TF else 0; b = .04 * math.sin(t * 9)
        if t < 1.2: er.pose(look=(.5, .25), smile=1.4, close=.22, bz=.6, L=(-.46, -.24, .52), R=(.58, -.34, 1.30 + b), head=(-.05, .05 * math.sin(t * 8), .15), sq=1 + .03 * math.sin(t * 9))
        elif t < TF: er.pose(look=(.8, .1), wide=1.12, close=.03, bz=.7, brow=.6, smile=-.2, L=(-.5, -.2, .5), R=(.56, -.3, .80), head=(0, 0, .38))
        elif t < 3.0: w = .08 * math.sin(t * 34); er.pose(look=(.8, -.1), mouth=1, wide=1.28, close=0, bz=1, brow=.8, L=(-.60, -.2, 1.28 + w), R=(.52, -.25, 1.28 - w), head=(0, 0, .30), sq=1 - .16 * math.exp(-8 * (t - TF)))
        else: a = F.ez(t, 3.0, 3.25); er.pose(look=(.75 * (1 - a), 0), close=.36, brow=1, smile=-1, L=(-.5, -.2, .4), R=(.5, -.2, .4), head=(.05 * a, .1 * a, .30 * (1 - a)))
        h = .22 * max(0, math.sin((t - TF) * 9)) if TF < t < TF + .35 else 0; bx.root.location = (.44, .75, h)
        if t < 2.9: bx.pose(look=(-.2, .1), wide=1.3, close=0, o=1, flap=.8 + .05 * math.sin(t * 30))
        else: bx.pose(look=(-.8 if t < 3.4 else 0, .1), close=.95 if 3.4 < t < 3.5 else .10, smile=1.2, flap=.12 + (.35 * abs(math.sin((t - 2.9) * 9)) if t < 3.5 else 0))
        z = F.ez(t, 2.4, 3.6); F.cam((sh, -6.25 + .45 * z, 1.45 + sh), (.0, 0, F.mix(1.28, 1.02, z)), 46)
    return u
def s2():
    """Коробка одна за всех: директор, цех, склад"""
    F = _f(); F.cove((.40, .26, .58)); F.world((.72, .66, .95), .4); F.area((-2.2, -3, 2.8), (0, 0, .6), 1.6, 210, (1, .86, .70)); F.area((2.6, -2.2, 1.6), (0, 0, .5), 2, 70, (.75, .85, 1)); F.area((1.4, 1.8, 2.6), (0, .3, .8), 1, 150, (1, .9, .95))
    bx = F.Carton(); h1 = F.empty(bx.b); hr = F.mat('felt', (.02, .025, .06), .6); F.cyl(hr, h1, (0, 0, .02), (.36, .33, .035)); F.lathe(hr, h1, [(.20, .02), (.22, .05), (.215, .30), (.19, .33), (.05, .34)]); F.cyl(F.GOLD(), h1, (0, 0, .085), (.225, .225, .07))
    tie = F.empty(bx.b); F.box(F.GOLD(), tie, (0, -.325, .115), (.075, .03, .05), .012); F.box(F.GOLD(), tie, (0, -.325, .03), (.10, .03, .13), .015)
    h2 = F.empty(bx.b); y = F.mat('helm', (.95, .52, .02), .25, coat=.7); F.lathe(y, h2, [(.33, 0), (.32, .06), (.27, .20), (.16, .29), (.04, .31)]); F.cyl(y, h2, (0, -.05, .01), (.38, .40, .03)); F.box(y, h2, (0, 0, .19), (.09, .52, .24), .04)
    h3 = F.empty(bx.b); k = F.mat('kr2', (.66, .42, .20), .8)
    for x, z, s, r in ((0, .15, .30, .1), (.03, .41, .22, -.25), (-.02, .60, .16, .3)): F.box(k, h3, (x, 0, z), (s * 1.25, s, s * .86), .015, (0, 0, r)); F.box(F.TAPE(), h3, (x, 0, z), (s * .22, s + .008, s * .86 + .008), .008, (0, 0, r))
    T = (.25, 1.0, 1.75)
    def u(t):
        q = 0
        for n, (h, a) in enumerate(zip((h1, h2, h3), T)):
            on = a - .12 <= t < (T[n + 1] - .12 if n < 2 else 99); p = F.cl((t - a + .12) / .12); h.location = (0, 0, .63 + .9 * (1 - p)) if on else (0, 0, -9); h.rotation_euler = (0, .05 * math.sin(t * 7), 0); q += math.exp(-8 * (t - a)) * math.cos(22 * (t - a)) if t >= a else 0
        tie.location = (0, 0, 0) if T[0] <= t < T[1] - .12 else (0, 0, -9); i = 0 if t < T[1] - .1 else 1 if t < T[2] - .1 else 2; s = 1 - .13 * q
        if i == 0: bx.pose(look=(0, -.1), close=.42, smile=.9, flap=.0, sq=s)
        elif i == 1: bx.pose(look=(.3 * math.sin(t * 9), .1), wide=1.1, close=.03, smile=1.3, flap=.0, sq=s)
        else: bx.pose(look=(0, .75), wide=1.22, close=0, o=.6, smile=-.5, flap=.0, sq=s)
        bx.root.rotation_euler = (0, .035 * math.sin(t * 24) * (i == 2), (.22, -.2, 0)[i]); F.cam((0, -3.9 + .08 * t, .85), (0, 0, .60), 50)
    return u
def s25():
    """Предоплата улетает: монеты прыгают в Коробку, она толстеет и икает монетой"""
    F = _f(); F.room(); er = F.Person('erlan'); er.root.location = (-.56, .05, 0); er.root.scale = (.90,) * 3; er.root.rotation_euler = (0, 0, .22); bx = F.Carton(); bx.root.location = (.60, -.30, 0); bx.root.scale = (.86,) * 3; bx.root.rotation_euler = (0, 0, -.12)
    g = F.mat('coin', (1, .60, .10), .22, metal=1.); g2 = F.mat('coin2', (.95, .42, .04), .35, metal=1.); cs = []
    for i in range(15):
        e = F.empty(); F.cyl(g, e, (0, 0, 0), (.095, .095, .028)); F.cyl(g2, e, (0, 0, 0), (.070, .070, .034)); cs.append((e, .10 + i * .105))
    fa = F.empty(er.body); F.box(F.mat('wal', (.42, .10, .05), .5), fa, (0, 0, 0), (.30, .10, .22), .03); F.cyl(F.GOLD(), fa, (0, -.055, .03), (.03, .03, .02), (1.57, 0, 0))
    A, B = (-.08, -.42, .98), (.60, -.30, .62)
    def arc(p, h): return tuple(F.mix(a, b, p) for a, b in zip(A[:2], B[:2])) + (F.mix(A[2], B[2], p) + h * math.sin(math.pi * p),)
    def u(t):
        n = 0; gulp = 0
        for i, (e, a) in enumerate(cs):
            p = (t - a) / .42
            if 0 <= p <= 1: e.location = arc(p, .62 + .12 * math.sin(i * 2.1)); e.rotation_euler = (t * 13 + i, t * 7 + i, 0)
            else: e.location = (0, 0, -3)
            if p > 1: n += 1; gulp += math.exp(-14 * (t - a - .42))
        L = cs[-1][1] + .42; TB = 2.42; fat = 1 + .24 * n / 15; e = cs[0][0]
        if t > TB:
            p = (t - TB) / .55; e.rotation_euler = (t * 11, 1.2, 0); e.location = (.60 - .15 * p, -.30 - .55 * p, .72 + 1.5 * p - 1.55 * p * p) if p < 1 else (.45, -.85, .045)
            if p >= 1: e.rotation_euler = (0, 0, 0)
        bp = math.exp(-9 * (t - TB)) if t > TB else 0; hold = F.ez(t, L + .02, L + .2) * (t < TB)
        bx.root.scale = (.86 * fat, .86 * (1 + .14 * n / 15), .86); sq = 1 - .10 * min(1, gulp) + .13 * bp - .05 * hold
        if t < L: bx.pose(look=(-.6, .75), wide=1.12, close=.05, smile=1.3, flap=.95 - .12 * min(1, gulp), sq=sq)
        elif t < TB: bx.pose(look=(.0, .1), wide=1.2, close=.03, smile=.1, flap=.02, sq=sq)
        else: bx.pose(look=(0, -.1), close=.45 if t > TB + .25 else 0, o=1 if t < TB + .22 else 0, smile=1.3, flap=.02 + .6 * bp, sq=sq)
        fa.location = (.44, -.42, .74 + .03 * math.sin(t * 28) * (t < 1.6)); fa.rotation_euler = (0, .55 if t < 1.7 else 2.6 * F.ez(t, 1.7, 1.9) + .1, 0)
        if t < 1.7: er.pose(look=(.55, .1 + .3 * math.sin(t * 9)), smile=1.0 if t < .7 else -.3, close=.12, wide=1.08, bz=.5, brow=.2 if t < .7 else .8, L=(-.5, -.2, .45), R=(.42, -.38, .74), head=(0, 0, .15))
        else: er.pose(look=(.6, -.45) if t < TB else (.6, -.7), wide=1.15, close=.05, bz=.6, brow=1, smile=-1, L=(-.5, -.2, .4), R=(.42, -.38, .74), head=(.10, 0, .22))
        F.cam((0, -5.9 + .10 * t, 1.40), (0, 0, 1.24), 46)
    return u
def s3():
    """Айка с лупой: что проверить"""
    F = _f(); F.room(); bx = F.Carton(); bx.root.location = (-.55, -.5, 0); bx.root.scale = (.74,) * 3; bx.root.rotation_euler = (0, 0, .2); ai = F.Person('aika'); ai.root.location = (.36, -.1, 0); ai.root.scale = (.86,) * 3
    lp = F.empty(ai.body); bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.026, major_segments=40, minor_segments=12); to = bpy.context.object; to.data.materials.append(F.GOLD()); F.link(to, lp, (0, 0, .30), (1.57, 0, 0)); [setattr(p, 'use_smooth', True) for p in to.data.polygons]; F.cyl(F.WOOD(), lp, (0, 0, .03), (.03, .03, .24))
    def u(t):
        k = sum(math.exp(-((t - .35 - n * .55) / .10) ** 2) for n in range(3)); x = F.ez(t, 2.0, 2.3); r = (.50, -.40, F.mix(.62, .72, x) + .05 * k); lp.location = (r[0], r[1] - .06, r[2] + .02); lp.rotation_euler = (0, .10 * math.sin(t * 5), 0)
        ai.pose(look=(-.65, -.45) if t < 2.0 else (0, .05), smile=1.2, close=.95 if 2.4 < t < 2.5 else .07, bz=.4, L=(-.50, -.36, .62 + .10 * k), R=r, head=(-.05 * k, .06 * math.sin(t * 5), -.18 * (1 - x)), sq=1 - .04 * k)
        bx.pose(look=(.8 * math.sin(t * 6), .5) if t < 2 else (0, .3), smile=-.5 if t < 2 else .9, wide=1.12, close=.04, flap=.10 + .10 * k, sq=1 - .05 * k); F.cam((0, -5.6, 1.45), (0, 0, 1.40), 46, (5.2, .32))
    return u
def s4():
    """Финал: новый «завод» падает на Ерлана, он стоит ровно в проёме"""
    F = _f(); F.room(); fa = facade(F, 1.9, True); fa.location = (0, .85, 0); er = F.Person('erlan'); er.root.location = (0, -.22, 0); er.root.scale = (.84,) * 3; bx = F.Carton(); bx.root.location = (.72, 1.45, 0); bx.root.scale = (.8,) * 3; sm = smoke(F, (-.627, .57), .85, 3.37); du = dust(F, 0, -.7); TC, TF = 1.05, 1.36
    def u(t):
        fa.rotation_euler = (drop(F, t, TC, .31), .02 * math.sin(t * 40) * (.7 < t < TC), 0); du(t - TF); sm(t + 2, TC + 2); sh = .045 * math.sin(44 * t) * math.exp(-5 * (t - TF)) if t > TF else 0; b = .04 * math.sin(t * 10)
        if t < TC: er.pose(look=(0, .1), smile=1.4, close=.25, bz=.6, L=(-.46, -.26, .54), R=(.50, -.36, 1.34 + b), sq=1 + .03 * math.sin(t * 10))
        elif t < 1.8: er.pose(look=(0, .2), wide=1.28, close=0, bz=1, brow=.8, mouth=.7, L=(-.40, -.1, .45), R=(.40, -.1, .45), sq=1 - .10 * math.exp(-8 * max(0, t - TF)))
        else: er.pose(look=(0, 0), close=.95 if 2.2 < t < 2.3 or 2.45 < t < 2.55 else .42, brow=.9, smile=-.7, L=(-.5, -.2, .4), R=(.5, -.2, .4), head=(.05, .12 * F.ez(t, 1.8, 2.0), 0))
        h = .2 * max(0, math.sin((t - TF) * 9)) if TF < t < TF + .35 else 0; bx.root.location = (.72, 1.45, h); bx.pose(look=(-.5, .1) if t < 2 else (0, .1), smile=1.3, close=.08, wide=1.1, flap=.12 + .3 * abs(math.sin(t * 8)) * (t > 1.7))
        z = F.ez(t, 1.6, 2.6); F.cam((sh, -6.6 + .3 * z, 1.75 + .35 * z + sh), (0, 0, 1.32 - .30 * z), 46)
    return u
SCENES = [s1, s2, s25, s3, s4]
