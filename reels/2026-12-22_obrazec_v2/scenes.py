import math, random
def _f():
    import __main__ as m; return m
def fall_scene(TC, TT, final=False):
    """Комната: Ерлан на стуле, скрип, пауза, стул складывается. TC — треск, TT — реакция после падения"""
    F = _f(); F.room(); ch = F.Chair(legr=.022); er = F.Person('erlan'); bx = F.Carton(); bx.root.location = (-.72, -.45, 0); bx.root.rotation_euler = (0, 0, .30); bx.root.scale = (.72,) * 3
    dm = F.mat('dust', (.95, .82, .62), .9); du = [F.sph(dm, None, (0, 0, -1), .01) for _ in range(12)]; R = random.Random(3); dp = [(i * .5236 + R.uniform(-.2, .2), R.uniform(.7, 1.2)) for i in range(12)]
    pc = F.cyl(F.WOOD(), None, (0, 0, -1), (.024, .024, .42)); TF = TC + .22
    def u(t):
        fall = F.cl((t - TC) / .22) ** 2; pre = F.ez(t, TC - .50, TC - .32) * (t < TC); hop = .14 * (1 - F.ez(t, 0, .22)) if not final else 0
        z = F.mix(.54, .13, fall) + (.07 * math.exp(-6 * (t - TF)) * abs(math.sin(16 * (t - TF))) if t > TF else 0); wob = pre * .045 * math.sin(t * 46)
        ch.root.location = (.24, .05, 0); ch.root.rotation_euler = (0, wob, 0); ch.collapse(max(fall, pre * .06)); er.root.location = (.24 + wob, -.04, z - .20 + hop); er.root.rotation_euler = (0, wob * 1.5, 0)
        sq = 1 - .24 * math.exp(-8 * abs(t - TF - .03)) if t > TC - .1 else (1 - .12 * math.exp(-9 * abs(t - .24)) if not final else 1); sh = .035 * math.sin(44 * t) * math.exp(-5 * (t - TF)) if t > TF else 0
        n = .06 * math.sin(t * 9)
        if t < TC - .50: er.pose(smile=1.3, close=.5, bz=.5, look=(0, .1), L=(-.44, -.27, .55), R=(.44, -.27, .55) if not final else (.52, -.42, 1.12 + n), sq=sq, head=(-.06, .08 * math.sin(t * 7), 0))
        elif t < TC: er.pose(look=(.45, -.8), wide=1.12, close=.03, bz=.7, brow=.5, smile=-.2, L=(-.60, -.2, .62), R=(.60, -.2, .62), sq=sq, head=(.10, 0, .12))
        elif t < TT: w = .10 * math.sin(t * 34); er.pose(mouth=1, wide=1.28, close=0, bz=1, brow=.7, L=(-.64, -.15, 1.28 + w), R=(.64, -.15, 1.28 - w), sq=sq)
        else:
            a = F.ez(t, TT, TT + .25)
            if final: er.pose(look=(0, .05), close=.52, brow=.9, smile=-.5, L=(-.5, -.2, .40), R=(.5, -.2, .40), head=(.10 * a, .16 * a, 0))
            else: er.pose(look=(-.8 * a, -.55 * a), close=.30, brow=-1.1, smile=-1, L=(-.5, -.2, .40), R=(.5, -.2, .40), head=(.06 * a, 0, -.34 * a))
        bx.root.location.z = .22 * max(0, math.sin((t - TF) * 9)) if TF < t < TF + .35 else 0
        bl = .95 if (t % 1.9) > 1.8 else .05
        if t < TC - .5: bx.pose(look=(.8, .5), smile=.8, flap=.05 + .03 * math.sin(t * 6), close=bl)
        elif t < TT: bx.pose(look=(.8, .3), wide=1.25, close=0, o=1 if t > TC else .5, flap=.8 + .06 * math.sin(t * 30))
        elif final: bx.pose(look=(.2, .1), close=.97, smile=-.4, flap=.02, sq=.94)
        else: bx.pose(look=(-.8, -.4) if t > TT + .55 else (.3, .5), close=.25, smile=-.7, flap=.12)
        q = max(0, t - TF)
        for o, (a, v) in zip(du, dp):
            g = 1 - math.exp(-5 * q); rr = .065 * math.sin(math.pi * min(1, q / .75)) if q > 0 else 0; o.location = (.24 + math.cos(a) * v * g, .05 + math.sin(a) * v * g * .6, .06 + .16 * g) if rr > .004 else (0, 0, -2); o.scale = (max(rr, .001),) * 3
        p = F.cl((t - TC) / .6); pc.location = (.34 + .42 * p, -.25 - .55 * p, .30 + .85 * math.sin(math.pi * p) - .27 * p) if t > TC else (0, 0, -2); pc.rotation_euler = (1.57 * p, 8.2 * p, .5)
        zm = F.ez(t, TT - .1, TT + .9); F.cam((sh, -5.8 + (.35 if final else .9) * zm, 1.40 + sh), (-.08 * zm, 0, F.mix(1.22, .80 if final else 1.06, zm)), 46, (5.4 - .7 * zm, .32))
    return u
def s1(): return fall_scene(1.45, 2.5)
def s6(): return fall_scene(.95, 1.6, True)
def s2():
    """Флешбэк: идеальный образец в луче света"""
    F = _f(); F.cove((.10, .055, .16)); F.world((.35, .22, .45), .35)
    F.spot((.45, -1.2, 5.2), (.45, 0, .7), 1500, .55, (1, .80, .45)); F.area((-2.4, -3.2, 2.8), (-.4, 0, .9), 2, 170, (1, .82, .62)); F.area((2.2, 1.7, 2.6), (.2, 0, 1), 1.2, 170, (.75, .60, 1))
    F.cyl(F.mat('ped', (.80, .70, .52), .3, coat=.6), None, (.45, .1, .14), (.52, .52, .28)); F.cyl(F.GOLD(), None, (.45, .1, .285), (.53, .53, .03)); ch = F.Chair(); ch.root.location = (.45, .1, .30)
    er = F.Person('erlan'); er.root.location = (-.52, -.05, 0); sp = [F.sph(F.mat('sp', (1, .75, .3), .3, emit=9), None, (0, 0, 0), .014) for _ in range(26)]; R = random.Random(4); P = [(R.uniform(-.25, 1.15), R.uniform(-.5, .5), R.random(), R.random()) for _ in sp]
    def u(t):
        ch.root.rotation_euler = (0, 0, .45 + t * 1.1); b = .03 * math.sin(t * 9)
        for o, (x, y, z, q) in zip(sp, P): o.location = (x, y, .35 + 1.5 * ((z + t * .16) % 1)); o.scale = (.012 * (.4 + abs(math.sin(t * 4 + q * 9))),) * 3
        er.root.rotation_euler = (0, 0, .50)
        if t < .75: er.pose(look=(.55, -.05), wide=1.18, close=.03, bz=.7, brow=.7, smile=1.2, L=(-.12, -.46, .72 + b), R=(.12, -.46, .72 + b), head=(0, .12, 0))
        else: k = F.back(t, .75, .3); m = t < 1.75; er.pose(look=(.2, .1), wide=1.12, close=.05, bz=.9, brow=.3, smile=1.2, mouth=(.55 + .4 * abs(math.sin(t * 9))) * m, L=(-.5, -.2, .5), R=(.50, -.30, F.mix(.72, 1.42, k)), sq=1 + .05 * math.sin(t * 9) * m)
        F.cam((.0, -5.9 + .35 * t, 1.35), (0, 0, 1.12), 46)
    return u
def s3():
    """Склад: партия, все стулья разные и кривые"""
    F = _f(); F.cove((.32, .36, .40), y=9); F.world((.75, .85, 1), .42); F.area((-3, -2, 6), (0, 2, 0), 4, 620, (1, .92, .80)); F.area((4, 4, 5), (0, 3, 0), 4, 380, (.8, .9, 1))
    n = 0
    for r in range(8):
        for c in range(-3 - r // 3, 4 + r // 3):
            if r == 0 and abs(c) < 2: continue
            n += 1; q = F.Chair(seed=n * 7 + 1, legr=.022); q.root.location = (c * .78 + .1 * math.sin(n), r * .95 + .15, 0); q.root.rotation_euler = (0, 0, .35 * math.sin(n * 2.3))
    er = F.Person('erlan'); er.root.location = (.22, -.55, 0); bx = F.Carton(); bx.root.location = (-.62, -.75, 0); bx.root.scale = (.72,) * 3; bx.root.rotation_euler = (0, 0, .15)
    def u(t):
        k = F.ez(t, .25, 1.35); lk = .9 * math.sin(max(0, t - .3) * 4.4)
        if t < 1.75: er.pose(look=(lk, .1), wide=1.18, close=.03, bz=.8, brow=.8, smile=-.5, head=(0, 0, lk * .45), L=(-.5, -.12, .42), R=(.5, -.12, .42))
        else: a = F.back(t, 1.75, .3); er.pose(look=(0, .1), close=.25, brow=1.1, bz=.5, mouth=.8, L=(-.40 * a - .5 * (1 - a), -.30, F.mix(.42, 1.46, a)), R=(.40 * a + .5 * (1 - a), -.30, F.mix(.42, 1.46, a)), head=(.06, 0, .10 * math.sin(t * 13)))
        bx.pose(look=(-lk, .2), close=.05 if t < 1.9 else .95, wide=1.12 if t < 1.9 else 1, smile=-.8, flap=.1)
        F.cam((0, F.mix(-4.4, -5.6, k), F.mix(1.45, 3.1, k)), (0, F.mix(-.2, .9, k), F.mix(1.28, .86, k)), F.mix(46, 40, k))
    return u
def s4():
    """Крупно: штангенциркуль сжимает ножку образца и ножку из партии, Айка выглядывает между ними"""
    F = _f(); F.cove((.40, .26, .58)); F.world((.72, .66, .95), .4); F.area((-2.2, -3, 2.8), (0, 0, .6), 1.6, 190, (1, .86, .70)); F.area((2.6, -2.2, 1.6), (0, 0, .5), 2, 55, (.75, .85, 1)); F.area((1.4, 1.8, 2.6), (0, .3, .8), 1, 130, (1, .9, .95))
    X = (-.40, .40); Y = -.62; RR = (.115, .062); w = F.WOOD(); cu = F.mat('cush', (.05, .30, .27), .75)
    for x, r in zip(X, RR): F.cyl(w, None, (x, Y, .30), (r, r, .72), (0, 0 if x < 0 else .10, 0)); F.box(w, None, (x + (-.28 if x < 0 else .28), Y + .30, .70), (.86, .8, .09), .03); F.box(cu, None, (x + (-.28 if x < 0 else .28), Y + .30, .79), (.80, .74, .12), .05)
    ai = F.Person('aika'); ai.root.location = (0, .35, -.86); g = F.mat('cal', (.95, .55, .04), .3, coat=.6); cals = []
    for x, r in zip(X, RR):
        e = F.empty(None, (x, Y - .02, .33)); bar = F.box(g, e, (0, -.16, 0), (.50, .035, .07), .01); j = [F.box(g, e, (0, -.06, 0), (.045, .24, .10), .012) for _ in (0, 1)]; cals.append((e, j, r))
    def u(t):
        for n, (e, j, r) in enumerate(cals):
            a = (.10, .90)[n]; dn = F.back(t, a, .25); cl = F.ez(t, a + .2, a + .42); e.location.z = F.mix(1.9, .50, F.cl(dn, 0, 1.1)); g_ = F.mix(.22, r + .022, cl)
            for d, o in zip((-1, 1), j): o.location.x = d * g_
        s = F.ez(t, .8, 1.05); bl = .95 if 1.9 < t < 2.0 else .04; c = F.ez(t, 1.4, 1.6)
        ai.pose(look=(F.mix(-.75, .75, s) * (1 - F.ez(t, 2.0, 2.2)), -.35 * (t < 2.0)), wide=1 + .15 * c, close=bl if t < 2.2 else .38, bz=.7 * c, brow=.3 * c if t < 2.1 else -.5, smile=F.mix(.7, -.6, c), head=(.05, 0, F.mix(.22, -.22, s) * (1 - F.ez(t, 2.0, 2.2))))
        F.cam((0, -3.75 + .06 * t, .72), (0, 0, .66), 50)
    return u
def s5():
    """Айка и Коробка довольны: список, что вписать"""
    F = _f(); F.room(); bx = F.Carton(); bx.root.location = (-.52, -.55, 0); bx.root.scale = (.80,) * 3; bx.root.rotation_euler = (0, 0, .15); ai = F.Person('aika'); ai.root.location = (.42, -.1, 0); ai.root.scale = (.86,) * 3
    pp = F.empty(ai.body, (.0, 0, 0)); sh = F.box(F.WHITE(), pp, (0, 0, 0), (.42, .02, .54), .008); ln = [F.box(F.mat('ink', (.03, .06, .2), .6), pp, (0, -.012, .16 - i * .09), (.30, .004, .022), .001) for i in range(3)]; st = F.cyl(F.RED(), pp, (.10, -.012, -.17), (.065, .065, .006), (1.57, 0, 0))
    def u(t):
        h = abs(math.sin(t * 6.4)); k = sum(math.exp(-((t - .3 - n * .45) / .09) ** 2) for n in range(3)); pp.location = (-.42, -.44, .74 + .03 * k); pp.rotation_euler = (-.08, 0, -.10 + .03 * math.sin(t * 5)); s = F.back(t, 1.65, .25); st.scale = (.065 * max(.01, s), .065 * max(.01, s), .006)
        ai.pose(look=(-.2, .5) if t < 1.6 else (0, .05), smile=1.3, close=.95 if 2.1 < t < 2.2 else .08, bz=.4, L=(-.60, -.42, .62), R=(-.20, -.46, .60), head=(-.05 * k, .07 * math.sin(t * 5), 0), sq=1 - .04 * k)
        bx.root.location.z = .10 * h * (t < 1.7); bx.pose(look=(.3, .8) if t < 1.6 else (.1, .1), smile=1.3, close=.06, flap=.12 + .22 * h, sq=1 - .08 * (1 - h) * (t < 1.7))
        F.cam((0, -5.6, 1.45), (0, 0, 1.38), 46, (5.2, .32))
    return u
SCENES = [s1, s2, s3, s4, s5, s6]
