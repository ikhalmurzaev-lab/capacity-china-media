import math, random
def _f():
    import __main__ as m; return m
def studio(F, bgc, key=300, warm=(1, .93, .84), w=.38):
    F.cove(bgc); F.world(tuple(.6 + .4 * c for c in bgc), w)
    F.area((-2.6, -3.4, 4.2), (0, 0, .8), 2.2, key, warm); F.area((3.2, -2.6, 2.2), (0, 0, .8), 2.5, key * .25, (.80, .90, 1)); F.area((1.6, 1.9, 3.6), (0, 0, 1), 1.3, key * .6, (1, .97, .92))
def s1():
    """Ерлан садится, стул складывается"""
    F = _f(); studio(F, (.30, .60, .72)); ch = F.Chair(legr=.022); ch.root.location = (.24, .05, 0); er = F.Person('erlan'); bx = F.Carton(); bx.root.location = (-.70, -.45, 0); bx.root.rotation_euler = (0, 0, .30); bx.root.scale = (.72,) * 3
    def u(t):
        up = F.back(t, .15, .3); fall = F.cl((t - 1.0) / .22) ** 2; k = fall
        z = .54 if t < 1.0 else F.mix(.54, .13, fall); z += .06 * math.exp(-6 * max(0, t - 1.22)) * abs(math.sin(16 * (t - 1.22))) if t > 1.22 else 0
        hop = .35 * (1 - F.ez(t, 0, .35)); ch.collapse(k); er.root.location = (.24, -.04, z - .20 + hop)
        sq = 1 - .22 * math.exp(-7 * abs(t - 1.26)) if t > .9 else 1 - .12 * math.exp(-9 * abs(t - .38)); sh = .02 * math.sin(40 * t) * math.exp(-3 * max(0, t - 1.22)) if t > 1.22 else 0
        if t < 1.0: er.pose(smile=1, close=.42, bz=.4, look=(0, .1), L=(-.46, -.25, .55), R=(.46, -.25, .55), sq=sq)
        elif t < 2.3: er.pose(mouth=1, wide=1.22, close=0, bz=1, brow=.6, L=(-.62, -.15, 1.25), R=(.62, -.15, 1.25), sq=sq)
        else: a = F.ez(t, 2.3, 2.6); er.pose(look=(-.8 * a, -.55 * a), close=.33, brow=-1.1, smile=-1, L=(-.5, -.2, .40), R=(.5, -.2, .40), head=(.06 * a, 0, -.30 * a))
        bx.root.location.z = .16 * max(0, math.sin((t - 1.25) * 9)) if 1.25 < t < 1.6 else 0
        if t < 1.1: bx.pose(look=(.8, .5), smile=.8, flap=.03)
        elif t < 2.4: bx.pose(look=(.8, .3), wide=1.2, close=0, o=1, flap=.75)
        else: bx.pose(look=(-.8, -.4) if t > 2.9 else (.3, .5), close=.25, smile=-.7, flap=.12)
        F.cam((.0 + sh, -5.7 + .5 * F.ez(t, 1.0, 4), 1.45 + sh), (0, 0, 1.10), 46)
    return u
def s2():
    """Флешбэк: идеальный образец в луче света"""
    F = _f(); F.cove((.10, .055, .16)); F.world((.35, .22, .45), .35)
    F.spot((.45, -1.2, 5.2), (.45, 0, .7), 1500, .55, (1, .80, .45)); F.area((-2.4, -3.2, 2.8), (-.4, 0, .9), 2, 170, (1, .82, .62)); F.area((2.2, 1.7, 2.6), (.2, 0, 1), 1.2, 170, (.75, .60, 1))
    F.cyl(F.mat('ped', (.80, .70, .52), .3, coat=.6), None, (.45, .1, .14), (.52, .52, .28)); F.cyl(F.GOLD(), None, (.45, .1, .285), (.53, .53, .03)); ch = F.Chair(); ch.root.location = (.45, .1, .30)
    er = F.Person('erlan'); er.root.location = (-.52, -.05, 0); sp = [F.sph(F.mat('sp', (1, .75, .3), .3, emit=9), None, (0, 0, 0), .014) for _ in range(26)]; R = random.Random(4); P = [(R.uniform(-.25, 1.15), R.uniform(-.5, .5), R.random(), R.random()) for _ in sp]
    def u(t):
        ch.root.rotation_euler = (0, 0, .45 + t * .55); b = .03 * math.sin(t * 7)
        for o, (x, y, z, q) in zip(sp, P): o.location = (x, y, .35 + 1.5 * ((z + t * .12) % 1)); o.scale = (.012 * (.4 + abs(math.sin(t * 4 + q * 9))),) * 3
        er.root.rotation_euler = (0, 0, .50)
        if t < 1.5: er.pose(look=(.55, -.05), wide=1.14, close=.05, bz=.7, brow=.7, smile=1.1, L=(-.12, -.46, .72 + b), R=(.12, -.46, .72 + b), head=(0, .10, 0))
        else: k = F.back(t, 1.5, .3); er.pose(look=(.2, .1), wide=1.1, close=.05, bz=.9, brow=.3, mouth=.55 + .4 * abs(math.sin(t * 9)) * (t < 2.7), L=(-.5, -.2, .5), R=(.50, -.30, F.mix(.72, 1.42, k)), sq=1 + .05 * math.sin(t * 9) * (t < 2.7))
        F.cam((.0, -5.7 + .16 * t, 1.35), (0, 0, 1.08), 46)
    return u
def s3():
    """Склад: партия, все стулья разные и кривые"""
    F = _f(); F.cove((.32, .36, .40), y=9); F.world((.75, .85, 1), .42); F.area((-3, -2, 6), (0, 2, 0), 4, 620, (1, .95, .88)); F.area((4, 4, 5), (0, 3, 0), 4, 380, (.8, .9, 1))
    n = 0
    for r in range(8):
        for c in range(-3 - r // 3, 4 + r // 3):
            if r == 0 and abs(c) < 2: continue
            n += 1; q = F.Chair(seed=n * 7 + 1, legr=.022); q.root.location = (c * .78 + .1 * math.sin(n), r * .95 + .15, 0); q.root.rotation_euler = (0, 0, .35 * math.sin(n * 2.3))
    er = F.Person('erlan'); er.root.location = (.22, -.55, 0); bx = F.Carton(); bx.root.location = (-.62, -.75, 0); bx.root.scale = (.72,) * 3; bx.root.rotation_euler = (0, 0, .15)
    def u(t):
        k = F.ez(t, .5, 2.2); lk = .9 * math.sin(max(0, t - .6) * 3.2)
        if t < 2.5: er.pose(look=(lk, .1), wide=1.15, close=.03, bz=.8, brow=.8, smile=-.5, head=(0, 0, lk * .45), L=(-.5, -.12, .42), R=(.5, -.12, .42))
        else: a = F.back(t, 2.5, .3); er.pose(look=(0, .1), close=.45, brow=1.1, bz=.2, smile=-1.1, L=(-.33 * a - .5 * (1 - a), -.38, F.mix(.42, 1.42, a)), R=(.33 * a + .5 * (1 - a), -.38, F.mix(.42, 1.42, a)), head=(.10, 0, .06 * math.sin(t * 8)))
        bx.pose(look=(-lk, .2), close=.05 if t < 2.6 else .95, wide=1.12 if t < 2.6 else 1, smile=-.8, flap=.1)
        F.cam((0, F.mix(-4.2, -5.6, k), F.mix(1.45, 3.1, k)), (0, F.mix(-.2, .9, k), F.mix(1.22, .80, k)), F.mix(50, 40, k))
    return u
def s4():
    """Айка сравнивает образец и партию"""
    F = _f(); studio(F, (.62, .50, .76)); 
    a = F.Chair(legr=.040); a.root.location = (-.66, .0, 0); a.root.rotation_euler = (0, 0, .35); b = F.Chair(seed=12, legr=.017); b.root.location = (.66, .0, 0); b.root.rotation_euler = (0, 0, -.35)
    ai = F.Person('aika'); ai.root.location = (0, .12, .0); er = F.Person('erlan'); er.root.location = (.80, 1.25, 0); er.root.scale = (.86,) * 3
    tp = F.box(F.mat('tpy', (.95, .72, .04), .4), None, (0, 0, 0), (1, .012, .055), .003); hub = F.cyl(F.RED(), None, (0, 0, 0), (.075, .075, .05), (1.57, 0, 0))
    def u(t):
        j = F.ez(t, .3, .8); side = -1 if t < 1.6 else 1; w = F.ez(t, 1.6, 2.0); x = F.mix(-.62, .62, w); pk = .02 * math.sin(t * 5)
        ai.pose(look=(F.mix(-.7, .7, w), -.55 if t < 3.1 else .0), close=.15, bz=.2 if t < 3.1 else .8, brow=0 if t < 3.1 else -.3, smile=.3 if t < 3.1 else -.1, L=(x - .22, -.56, .50 + pk), R=(x + .22, -.56, .50 + pk), head=(.10 if t < 3.1 else 0, 0, F.mix(.2, -.2, w) * (t < 3.1)))
        L = .40 * j; tp.scale = (max(.01, L), 1, 1); hub.location = (x + .22, -.53, .50 + pk); tp.location = (x + .20 - L / 2, -.52, .50 + pk)
        c = F.ez(t, 2.4, 2.8); er.pose(look=(-.7, -.3), wide=F.mix(1, 1.2, c), close=.05, bz=c, brow=.8 * c, smile=F.mix(.2, -1, c), mouth=0 if t < 2.6 or t > 3.4 else .8, head=(0, 0, -.25))
        F.cam((0, -5.9 + .10 * t, 1.45), (0, 0, 1.05), 46)
    return u
def s5():
    """Коробка и список: что вписать в договор"""
    F = _f(); studio(F, (.02, .045, .15), key=420, w=.45)
    bx = F.Carton(); bx.root.location = (-.42, -.2, 0); bx.root.scale = (.95,) * 3; ch = F.Chair(legr=.040); ch.root.location = (.50, .0, 0); ch.root.rotation_euler = (0, 0, -.4)
    tag = F.box(F.GOLD(), None, (.48, -.36, .47), (.24, .02, .15), .02, (.1, .1, -.4))
    def u(t):
        h = abs(math.sin(t * 5.2)) if t < 1.3 else 0; bx.root.location.z = .14 * h; bl = 1 if (t % 2.1) > 1.98 else .1
        bx.pose(look=(.1, .75) if t < 3 else (0, .1), smile=1.2, close=bl, flap=.12 + .2 * h, sq=1 - .1 * (1 - h) * (t < 1.3)); tag.rotation_euler = (.1, .1 + .12 * math.sin(t * 4), -.4)
        F.cam((0, -5.4, 1.35), (0, 0, 1.24), 46)
    return u
SCENES = [s1, s2, s3, s4, s5]
