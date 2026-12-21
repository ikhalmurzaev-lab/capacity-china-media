"""Мультик «500 диванов» 1080x1920, 30 fps. python3 reel.py still t1 t2 ... | python3 reel.py render out.mp4"""
import sys, math, random, subprocess, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from make_carousel import cairo, wrap, text, rrect, ext_w, NAVY, GOLD, RED, WHITE, INK, PAPER, TEAL
W, H, FPS = 1080, 1920, 30
SK = (0.96, 0.78, 0.62); HAIR = (0.16, 0.12, 0.12); SKY = (0.55, 0.80, 0.90); LW = 9
SOFA = (0.89, 0.36, 0.30); GREEN = (0.30, 0.66, 0.42)
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def pop(t, a, d=.35):
    x = cl((t - a) / d)
    return 0 if x <= 0 else 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
dark = lambda col, k=.8: tuple(v * k for v in col)

def fs(c, col, lw=LW, ol=INK):
    c.set_source_rgb(*col); c.fill_preserve()
    c.set_source_rgb(*ol); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def ell(c, x, y, rx, ry, col, lw=LW):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    if lw: fs(c, col, lw)
    else: c.set_source_rgb(*col); c.fill()
def shadow(c, x, y, rx, ry, a=.18):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(0, 0, 0, a); c.fill()
def line(c, pts, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.new_path()
    for p in pts: c.line_to(*p)
    c.set_line_width(w); c.set_source_rgb(*col); c.stroke()
def limb(c, a, b, bend, w, col):
    mx, my = (a[0] + b[0]) / 2 + bend, (a[1] + b[1]) / 2 + abs(bend) * .5
    for ww, cc in ((w + LW * 1.8, INK), (w, col)):
        c.new_path(); c.move_to(*a); c.curve_to(mx, my, mx, my, *b)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(ww); c.set_source_rgb(*cc); c.stroke()

def person(c, x, y, s, who, t, look=(0, 0), eye=1., mouth=0., mood=0, lh=(-150, -190), rh=(150, -190), sit=False):
    """who: 'buyer' | 'lin'; mood -1 злой/грустный .. 1 довольный; координаты рук от ступней"""
    c.save(); c.translate(x, y); c.scale(s, s)
    suit, leg = (NAVY, (0.2, 0.22, 0.3)) if who == 'buyer' else (TEAL, (0.25, 0.28, 0.33))
    if sit:
        for d in (-1, 1): limb(c, (d * 45, -95), (d * 150, -10), 0, 52, leg); ell(c, d * 178, -20, 34, 24, INK)
    else:
        for d in (-1, 1): limb(c, (d * 42, -160), (d * 46, -24), 0, 54, leg); ell(c, d * 56, -12, 44, 20, INK)
    b = math.sin(t * 5) * 4; c.translate(0, b)
    c.new_path(); c.move_to(-85, -395); c.curve_to(-125, -380, -118, -200, -100, -130); c.line_to(100, -130)
    c.curve_to(118, -200, 125, -380, 85, -395); c.close_path(); fs(c, suit)
    c.new_path(); c.move_to(-42, -395); c.line_to(0, -290); c.line_to(42, -395); c.close_path(); fs(c, WHITE, 6)
    if who == 'buyer':
        c.new_path(); c.move_to(-14, -385); c.line_to(14, -385); c.line_to(20, -300); c.line_to(0, -268); c.line_to(-20, -300); c.close_path(); fs(c, GOLD, 6)
    else:
        rrect(c, 34, -330, 56, 40, 6); fs(c, WHITE, 5)
    for d, hnd in ((-1, lh), (1, rh)):
        limb(c, (d * 92, -355), hnd, d * 40, 46, suit); ell(c, hnd[0], hnd[1], 30, 30, SK)
    # голова
    for d in (-1, 1): ell(c, d * 122, -500, 24, 30, SK)
    ell(c, 0, -505, 124, 128, SK)
    if who == 'buyer':
        c.new_path(); c.move_to(-126, -520); c.curve_to(-140, -680, 130, -690, 126, -520); c.curve_to(90, -590, 20, -575, -40, -598); c.curve_to(-80, -580, -110, -560, -126, -520); fs(c, HAIR)
    else:
        c.new_path(); c.move_to(-128, -545); c.curve_to(-120, -680, 120, -680, 128, -545); c.close_path(); fs(c, GOLD)
        c.new_path(); c.move_to(-135, -545); c.curve_to(-60, -575, 90, -575, 175, -535); c.line_to(170, -520); c.curve_to(90, -545, -60, -545, -135, -528); c.close_path(); fs(c, dark(GOLD))
    blink = 1.9 < (t % 2.7) < 2.0 and eye <= 1.05
    for d in (-1, 1):
        ex, ey = d * 46, -505
        if blink: line(c, [(ex - 24, ey), (ex + 24, ey)], 9, INK)
        else:
            ell(c, ex, ey, 30 * eye, 36 * eye, WHITE, 7)
            ell(c, ex + look[0] * 14, ey + look[1] * 16, 13 / max(1, eye * .85), 15 / max(1, eye * .85), INK, 0)
        if who == 'lin': c.new_path(); c.arc(ex, ey, 43, 0, 7); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        by = ey - 52 * max(1, eye * .95)
        line(c, [(ex - d * 26, by), (ex, by - 8), (ex + d * 26, by + 4)] if mood >= 0 else
             [(ex - d * 28, by + 14), (ex + d * 28, by - 8)], 13, HAIR)
    ell(c, 0, -465, 17, 13, dark(SK, .9), 0)
    my = -425
    if mouth > .05: ell(c, 0, my + 6, 34, 8 + 30 * mouth, (.45, .1, .12), 7)
    else:
        c.new_path(); c.move_to(-36, my + (-8 if mood > 0 else 12)); c.curve_to(-14, my + 20 * mood, 14, my + 20 * mood, 36, my + (-8 if mood > 0 else 12))
        c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
    if who == 'buyer':
        c.new_path(); c.move_to(0, -455); c.curve_to(-30, -468, -52, -450, -62, -434); c.curve_to(-40, -436, -20, -434, 0, -442); c.curve_to(20, -434, 40, -436, 62, -434); c.curve_to(52, -450, 30, -468, 0, -455); fs(c, HAIR, 3)
    c.restore()

def sofa(c, x, y, w, col=SOFA, rot=0.):
    """x — центр, y — низ"""
    c.save(); c.translate(x, y); c.rotate(rot); k = w / 400; c.scale(k, k); lw = max(LW, min(5 / k, 16))
    for d in (-1, 1): rrect(c, d * 150 - 12, -26, 24, 26, 5); fs(c, GOLD, lw)
    rrect(c, -170, -200, 340, 150, 40); fs(c, col, lw)
    for d in (-1, 1): rrect(c, -162 if d < 0 else 2, -112, 160, 58, 20); fs(c, tuple(min(1, v * 1.12) for v in col), lw)
    rrect(c, -170, -66, 340, 44, 12); fs(c, dark(col, .9), lw)
    for d in (-1, 1): rrect(c, d * 175 - 32, -140, 64, 118, 28); fs(c, col, lw)
    c.restore()

def cat(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); G = (.62, .62, .68); br = math.sin(t * 3) * 4
    tw = math.sin(t * 4) * 25
    for w_, cc in ((44, INK), (28, G)):
        c.new_path(); c.move_to(130, -40); c.curve_to(230, -30, 220, -120, 200 + tw, -160); c.set_line_cap(1); c.set_line_width(w_); c.set_source_rgb(*cc); c.stroke()
    ell(c, 20, -62, 140, 66 + br, G)
    for d in (-1, 1):
        c.new_path(); c.move_to(-110 + d * 66 - 6, -120); c.line_to(-110 + d * 58, -212); c.line_to(-110 + d * 14, -160); c.close_path(); fs(c, G)
    ell(c, -110, -112, 78, 66, G)
    for d in (-1, 1):
        c.new_path(); c.arc(-110 + d * 32, -122, 15, 0.2, math.pi - .2); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        for q in (-8, 6): line(c, [(-110 + d * 46, -98 + q * .5), (-110 + d * 96, -100 + q * 2)], 4, INK)
    ell(c, -110, -102, 9, 7, SOFA, 0)
    c.new_path(); c.arc(-122, -92, 12, 0, math.pi); c.new_sub_path(); c.arc(-98, -92, 12, 0, math.pi); c.set_line_width(6); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def title(c, lines, y, t, a=0., size=92, cols=None, bg=NAVY):
    """крупные плашки-строки"""
    for i, l in enumerate(lines):
        k = pop(t, a + i * .12) if a >= 0 else 1
        if k <= 0: continue
        w = ext_w(c, l, size) + 64; yy = y + i * (size + 38)
        c.save(); c.translate(W / 2, yy); c.scale(k, k)
        rrect(c, -w / 2, -size * .62, w, size * 1.24, 22); c.set_source_rgb(*bg); c.fill()
        text(c, l, 0, size * .36, size, (cols or [WHITE] * 9)[i], align="c"); c.restore()

def bubble(c, x, y, s, tail, t, a, col=WHITE, fg=INK, size=62, maxw=700):
    k = pop(t, a, .28)
    if k <= 0: return
    ls = wrap(c, s, size, maxw); w = max(ext_w(c, l, size) for l in ls) + 80; h = len(ls) * size * 1.2 + 56
    x = cl(x, w / 2 + 40, W - w / 2 - 40)
    c.save(); c.translate(tail[0], tail[1]); c.scale(k, k); c.translate(-tail[0], -tail[1])
    c.new_path(); up = tail[1] < y; ye = y - h / 2 + 8 if up else y + h / 2 - 8
    tx = cl(tail[0], x - w / 2 + 70, x + w / 2 - 70)
    c.move_to(tx - 38, ye); c.line_to(*tail); c.line_to(tx + 38, ye); c.close_path(); fs(c, col, 16)
    rrect(c, x - w / 2, y - h / 2, w, h, 44); fs(c, col, 8)
    c.new_path(); c.move_to(tx - 33, ye + (6 if up else -6)); c.line_to(tail[0], tail[1] + (14 if up else -14)); c.line_to(tx + 33, ye + (6 if up else -6)); c.close_path(); c.set_source_rgb(*col); c.fill()
    for i, l in enumerate(ls): text(c, l, x, y - h / 2 + 28 + size * .93 + i * size * 1.2, size, fg, align="c")
    c.restore()

def bg(c, top, floor, fy):
    c.rectangle(0, 0, W, H); c.set_source_rgb(*top); c.fill(); c.rectangle(0, fy, W, H - fy); c.set_source_rgb(*floor); c.fill()
def yard(c):
    bg(c, SKY, (.80, .74, .63), 1360)
    for x, y, s in ((170, 620, 1), (900, 520, .8)):
        for dx, r in ((-70, 46), (0, 66), (74, 48)):
            c.new_path(); c.arc(x + dx * s, y, r * s, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    for x0, h, cc in ((-120, 300, .86), (260, 380, .9), (700, 330, .86)):  # горы
        c.new_path(); c.move_to(x0 - 80, 1360); c.line_to(x0 + 230, 1360 - h); c.line_to(x0 + 560, 1360); c.close_path(); c.set_source_rgb(.45 * cc, .62 * cc, .72 * cc); c.fill()
        c.new_path(); c.move_to(x0 + 230, 1360 - h); c.line_to(x0 + 166, 1360 - h + 62); c.line_to(x0 + 222, 1360 - h + 46); c.line_to(x0 + 262, 1360 - h + 76); c.line_to(x0 + 304, 1360 - h + 70); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()

def container(c, op):
    X, Y, w, h = 230, 640, 620, 760
    rrect(c, X - 26, Y - 26, w + 52, h + 52, 10); fs(c, dark(RED, .8), 12)
    c.rectangle(X, Y, w, h); c.set_source_rgb(.13, .13, .19); c.fill()
    ix, iy, iw, ih = X + 130, Y + 150, w - 260, h - 330
    c.new_path(); c.move_to(X, Y + h); c.line_to(ix, iy + ih); c.line_to(ix + iw, iy + ih); c.line_to(X + w, Y + h); c.close_path(); c.set_source_rgb(.36, .29, .24); c.fill()
    c.rectangle(ix, iy, iw, ih); c.set_source_rgb(.20, .20, .28); c.fill()
    c.new_path(); c.move_to(W / 2 - 30, Y); c.line_to(W / 2 + 30, Y); c.line_to(W / 2 + 130, Y + h - 60); c.line_to(W / 2 - 130, Y + h - 60); c.close_path(); c.set_source_rgba(1, .93, .6, .28); c.fill()
    shadow(c, W / 2, Y + h - 72, 130, 26, .35); sofa(c, W / 2, Y + h - 72, 104)
    for d in (-1, 1):
        k = math.cos(op * 2.05); ww = w / 2 * k; x0 = X if d < 0 else X + w
        c.save(); c.translate(x0, 0); c.scale(-d * k if abs(k) > .02 else .02, 1)
        c.rectangle(0, Y, w / 2, h); fs(c, RED if k > 0 else dark(RED, .75), 10)
        for q in range(5): rrect(c, 28 + q * 54, Y + 34, 24, h - 68, 8); c.set_source_rgb(*dark(RED, .84)); c.fill()
        for q in (w / 2 - 46,): line(c, [(q, Y + 20), (q, Y + h - 20)], 13, (.85, .85, .88)); line(c, [(q - 60, Y + h * .55), (q, Y + h * .55)], 15, (.85, .85, .88))
        c.restore()

def talk(t, a, b): return (.35 + .65 * abs(math.sin(t * 17))) * (a < t < b)

def s1(c, t):  # 0..3.4
    z = 1 + 1.5 * ease(t, 1.25, 1.75) if t < 2.35 else 1
    c.save(); c.translate(W / 2, 1200); c.scale(z, z); c.translate(-W / 2, -1200 - 30 * (z - 1))
    yard(c); sh = math.sin(t * 60) * 5 * (t < .55); c.save(); c.translate(sh, 0); container(c, ease(t, .5, 1.05)); c.restore()
    if t < 2.35:
        j = abs(math.sin(t * 9)) * 40 * (t < 1.1)
        shadow(c, 170, 1600, 110, 22); person(c, 170, 1600 - j, .82, 'buyer', t, (.8, -.4), 1 + .3 * (t > 1.1), .7 * (t > 1.1), 1, (-140, -430 - j), (150, -430 - j))
    c.restore()
    if t >= 2.35:
        u = t - 2.35; bg(c, GOLD, GOLD, 1900)
        c.save(); c.translate(W / 2, 1050)
        for i in range(16):
            a = i * math.pi / 8 + t * .3; c.new_path(); c.move_to(0, 0); c.line_to(1700 * math.cos(a), 1700 * math.sin(a)); c.line_to(1700 * math.cos(a + .2), 1700 * math.sin(a + .2)); c.close_path(); c.set_source_rgba(1, 1, 1, .22); c.fill()
        c.restore()
        person(c, W / 2 + math.sin(t * 50) * 5, 2180, 2.1, 'buyer', 1, (0, .3), 1 + .75 * pop(u, 0.05), .9, -1, (-190, -400), (190, -400))
    if t < 2.35: title(c, ["Купил 500 диванов", "в Китае"], 350, t, -1, 90, [WHITE, GOLD])
    else: title(c, ["Приехало ЭТО"], 380, t, 2.4, 104, [GOLD])

random.seed(4); HEAP = [(cl(random.gauss(0, 120), -230, 230), random.random(), random.uniform(-.6, .6), random.choice([SOFA, dark(SOFA, .92)])) for _ in range(46)]
def s2(c, t):  # 5.0
    c.save(); c.rectangle(0, 0, W, 960); c.clip(); c.translate(0, -400); bg(c, (.96, .89, .74), (.80, .74, .63), 1240)
    pour = ease(t, 2.5, 3.6)
    for i, (dx, r, rot, col) in enumerate(HEAP):
        a = 2.5 + i * .025
        if t > a:
            ty = 1300 - max(0, 130 - abs(dx) * .55) * r; yy = 760 + (ty - 760) * cl((t - a) / .35) ** 2
            sofa(c, 800 + dx * .85, yy, 84, col, rot)
    person(c, 300, 1320, 1.08, 'buyer', t, (.9, .2) if t > 2.5 else (.2, 0), 1 + .35 * (t > 2.6), talk(t, .15, 1.2) or .5 * (t > 3), -1, (-105, -480), (170, -200))
    c.save(); c.translate(300 - 1.08 * 118, 1320 - 1.08 * 500); c.rotate(-.12); rrect(c, -20, -56, 40, 112, 10); fs(c, INK, 4); c.restore()
    c.restore()
    c.save(); c.rectangle(0, 960, W, 960); c.clip(); c.translate(0, 620); bg(c, (.75, .88, .86), (.55, .66, .66), 1130)
    for q in range(3): rrect(c, 60 + q * 340, 420, 260, 190, 14); fs(c, (.92, .97, 1), 8, dark(TEAL, .7))
    person(c, 750, 1230, 1.08, 'lin', t, (-.4, 0), 1, talk(t, 1.45, 2.5), 1, (-170, -300), (118, -480))
    c.save(); c.translate(750 + 1.08 * 128, 1230 - 1.08 * 500); c.rotate(.12); rrect(c, -20, -56, 40, 112, 10); fs(c, INK, 4); c.restore()
    c.restore()
    c.rectangle(0, 952, W, 16); c.set_source_rgb(*INK); c.fill()
    bubble(c, 660, 330, "Где мои 500 диванов?!", (440, 420), t, .1, size=60, maxw=560)
    bubble(c, 340, 1150, "Все 500 на месте. Посчитайте!", (610, 1260), t, 1.4, size=60, maxw=560)

def s3(c, t):  # 5.4
    bg(c, (.86, .82, .93), (.86, .82, .93), 1900)
    z = 1 + .12 * ease(t, .9, 1.6)
    c.save(); c.translate(W / 2, 900); c.scale(z, z); c.rotate(-.03); c.translate(-W / 2, -900)
    rrect(c, 170, 470, 740, 800, 18); fs(c, WHITE, 10)
    text(c, "ЗАКАЗ", 230, 590, 74, NAVY)
    for i, (a, b) in enumerate((("Товар", "диван"), ("Количество", "500 шт."), ("Цвет", "красный"), ("Длина", "200"))):
        y = 710 + i * 135
        if i == 3: rrect(c, 200, y - 72, 680, 110, 20); c.set_source_rgba(*GOLD, .45 * ease(t, .8, 1.1)); c.fill()
        text(c, a, 230, y, 50, INK, "normal"); text(c, b, 590, y, 58, INK)
        line(c, [(230, y + 40), (850, y + 40)], 3, (.8, .8, .85))
    k = pop(t, 1.1)
    if k > 0:
        c.save(); c.translate(800, 1096); c.scale(k, k); c.rotate(math.sin(t * 9) * .12); ell(c, 0, 0, 62, 62, RED, 7); text(c, "?", 0, 32, 92, WHITE, align="c"); c.restore()
    c.restore()
    title(c, ["200 чего?"], 350, t, .9, 104, [GOLD])
    person(c, 215, 2045, 1.0, 'buyer', t, (.6, -.3), 1.15, talk(t, 2.0, 3.0), -1)
    person(c, 860, 2045, 1.0, 'lin', t, (-.6, -.3), 1, talk(t, 3.3, 4.4), 1)
    bubble(c, 250, 1300, "Сантиметров!", (240, 1395), t, 1.95, size=54)
    bubble(c, 800, 1300, "Миллиметров", (850, 1375), t, 3.25, size=54)

def s4(c, t):  # 3.6
    bg(c, (.97, .85, .78), (.74, .56, .44), 1330)
    rrect(c, 640, 640, 300, 300, 10); fs(c, SKY, 14, WHITE)
    fall = cl((t - .35) / .35) ** 2
    shadow(c, 330, 1480, 210, 34)
    sofa(c, 330, 1480, 130 + 60 * ease(t, .68, .74), SOFA)
    sq = 1 - .22 * math.exp(-((t - .74) / .07) ** 2)
    c.save(); c.translate(330, 1475); c.scale(1.05 * (2 - sq), 1.05 * sq)
    person(c, 0, -40 - 330 * (1 - fall), 1, 'buyer', t, (1, .3) if t > 1.3 else (0, .4), 1 + .4 * (.7 < t < 1.3), .8 * (.7 < t < 1.2), 1 if t < .7 else -1, (-190, -120), (190, -120), sit=True); c.restore()
    if .72 < t < 1.3: title(c, ["ХРУСТЬ!"], 1590, t, .72, 96, [WHITE], RED)
    x = 800 + 420 * (1 - ease(t, 1.2, 1.55))
    shadow(c, x, 1480, 170, 26); sofa(c, x, 1480, 330, SOFA); cat(c, x + 5, 1424, .78, t)
    title(c, ["Зато кот", "доволен"], 360, t, 1.6, 100, [WHITE, GOLD])

def s5(c, t):  # 6.2
    c.rectangle(0, 0, W, H); c.set_source_rgb(*PAPER); c.fill()
    title(c, ["Чтобы не купить", "мебель для кота"], 330, t, -1, 80, [WHITE, GOLD])
    R = [("Единицы измерения", "Пишите «200 см», а не «200»"), ("Фото с рулеткой", "Образец до запуска партии"), ("Проверка партии", "До оплаты остатка")]
    for i, (a, b) in enumerate(R):
        k = pop(t, .45 + i * 1.35)
        if k <= 0: continue
        y = 640 + i * 270; c.save(); c.translate(W / 2, y); c.scale(k, k)
        rrect(c, -468, -108, 936, 216, 36); fs(c, WHITE, 8)
        ell(c, -365, 0, 66, 66, GREEN, 7); line(c, [(-395, 2), (-372, 26), (-332, -26)], 17, WHITE)
        text(c, a, -262, -12, 60, NAVY); text(c, b, -262, 56, 44, (.35, .38, .45), "normal"); c.restore()
    sofa(c, W / 2, 1600, 330, SOFA); cat(c, W / 2 + 5, 1544, .78, t)

def s6(c, t):  # 3.8
    c.rectangle(0, 0, W, H); c.set_source_rgb(*NAVY); c.fill()
    c.new_path(); c.arc(W / 2, 1300, 420, 0, 7); c.set_source_rgba(*GOLD, .12); c.fill()
    title(c, ["Отправьте тому, кто", "заказывает по картинке"], 380, t, -1, 72, [WHITE, GOLD])
    text(c, "Проверим вашу закупку в Китае.", W / 2, 640, 50, WHITE, "normal", "c"); text(c, "Напишите в Direct", W / 2, 710, 50, WHITE, "normal", "c")
    k = max(.01, pop(t, .35)) * (1 + .03 * math.sin(t * 7))
    c.save(); c.translate(W / 2, 850); c.scale(k, k); rrect(c, -400, -88, 800, 176, 88); c.set_source_rgb(*GOLD); c.fill(); text(c, "ПРОВЕРКА", 0, 32, 92, NAVY, align="c"); c.restore()
    person(c, 300, 1590, .88, 'buyer', t, (.6, .2), 1, 0, 1, (-140, -200), (175, -430 + 25 * math.sin(t * 12)))
    sofa(c, 730, 1590, 340, SOFA); cat(c, 735, 1532, .78, t)
    text(c, "@capacity.china.kz", W / 2, 1700, 42, WHITE, "normal", "c", .8)

SC = [(s1, 3.4), (s2, 5.0), (s3, 5.4), (s4, 3.6), (s5, 6.2), (s6, 3.8)]; TOTAL = sum(d for _, d in SC)
def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    for f, d in SC:
        if t < d or f is s6: f(c, t); break
        t -= d
    s.flush(); return s
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for i, a in enumerate(sys.argv[3:]): frame(float(a)).write_to_png(f"{sys.argv[2]}/f{i:02d}.png")
    else:
        p = subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p".split() + [sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(round(TOTAL * FPS)): p.stdin.write(bytes(frame(i / FPS).get_data()))
        p.stdin.close(); sys.exit(p.wait())
