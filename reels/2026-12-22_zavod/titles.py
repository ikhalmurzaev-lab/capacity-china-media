"""Титры и сборка 1080x1920, 24 fps. python3 titles.py FRAMES out.mp4 audio.wav  |  python3 titles.py FRAMES still OUTDIR t..."""
import sys, os, subprocess, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from make_carousel import cairo, wrap, text, rrect, ext, font, fill, NAVY, GOLD, RED, WHITE, INK, TEAL
import numpy as np, cv2
W, H, FPS, D = 1080, 1920, 24, 16.8
C = [0, 4.0, 6.7, 9.7, 13.0, D]
cl = lambda x: max(0., min(1., x))
def pop(t, a, d=.3):
    x = cl((t - a) / d); return 0 if x <= 0 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def plate(c, s, x, y, size, k, bg=NAVY, fg=WHITE, pad=34):
    if k <= 0: return
    font(c, size); w = ext(c, s).xa + pad * 2
    c.save(); c.translate(x, y); c.scale(k, k); rrect(c, -w / 2, -size * .66, w, size * 1.32, 24); fill(c, bg); text(c, s, 0, size * .36, size, fg, align="c"); c.restore()
def head(c, l1, l2, t, a=0., instant=False):
    plate(c, l1, W / 2, 232, 84, 1 if instant else pop(t, a)); 
    if l2: plate(c, l2, W / 2, 346, 84, 1 if instant else pop(t, a + .1), NAVY, GOLD)
def label(c, a, b, x, y, k, col):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); rrect(c, -190, -88, 380, 176, 30); fill(c, col); text(c, a, 0, -26, 42, WHITE, "normal", "c"); text(c, b, 0, 52, 76, WHITE, align="c"); c.restore()
def button(c, t, a, y):
    k = pop(t, a)
    if k <= 0: return
    q = k * (1 + .025 * math.sin(t * 7)); c.save(); c.translate(W / 2, y); c.scale(q, q); rrect(c, -330, -70, 660, 140, 70); fill(c, GOLD); text(c, "ЗАВОД", 0, 30, 88, NAVY, align="c"); c.restore()
def draw(c, T):
    i = max(k for k in range(5) if T >= C[k]); t = T - C[i]
    if i == 0:
        if t < 2.55: head(c, "Нашёл в Китае завод:", "5000 рабочих", t, instant=True)
        else: head(c, "Вот они", "все 5000", t, 2.55)
    if i == 1:
        head(c, "Знакомьтесь:", None, t, instant=True)
        for s, a, e in (("Директор", .25, .9), ("Цех", 1.0, 1.65), ("И склад", 1.75, 9)):
            if a <= t < e: plate(c, s, W / 2, 360, 104, pop(t, a, .22), NAVY, GOLD)
    if i == 2:
        head(c, "А предоплату", "я уже отправил", t)
        k = pop(t, 2.44, .2)
        if k > 0:
            c.save(); c.translate(800, 1010); c.scale(k, k); c.move_to(-30, 50); c.line_to(20, 130); c.line_to(50, 50); fill(c, WHITE); rrect(c, -140, -62, 280, 124, 50); fill(c, WHITE); text(c, "Ик!", 0, 26, 74, INK, align="c"); c.restore()
    if i == 3:
        head(c, "Проверьте до оплаты", None, t, instant=True)
        for n, s in enumerate(("Видеозвонок из цеха", "Бизнес-лицензия", "Выезд или инспекция")):
            k = pop(t, .35 + n * .55)
            if k <= 0: continue
            y = 400 + n * 132; c.save(); c.translate(W / 2, y); c.scale(k, k); rrect(c, -420, -56, 840, 112, 30); fill(c, WHITE); c.arc(-358, 0, 34, 0, 7); fill(c, TEAL)
            c.set_line_width(9); c.set_source_rgb(1, 1, 1); c.set_line_cap(1); c.set_line_join(1); c.move_to(-373, 1); c.line_to(-362, 13); c.line_to(-342, -12); c.stroke(); text(c, s, -300, 21, 58, INK); c.restore()
    if i == 4:
        if t < 1.5: head(c, "Нашёл другой!", "Этот настоящий", t)
        else: head(c, "Настоящий", "картон", t, 1.5); plate(c, "Проверим ваш завод", W / 2, 1335, 54, pop(t, 2.0)); button(c, t, 2.1, 1450); plate(c, "напишите в Direct", W / 2, 1562, 44, pop(t, 2.2))
_c = [None, None]
GR = [np.repeat(np.random.default_rng(q).integers(0, 5, (H, W, 1), 'uint8'), 3, 2) for q in range(4)]
def base(d, T):
    n = min(int(T * 12 + 1e-6), 201); 
    if _c[0] != n:
        im = cv2.imread(f"{d}/f_{n:04d}.png"); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        k = 1.14; L = np.array([.114, .587, .299]); im = cv2.transform(im, np.eye(3) * k + (1 - k) * np.tile(L, (3, 1)))
        x = np.arange(256) / 255.; im = cv2.LUT(im, (255 * np.clip(x + .10 * np.sin(2 * np.pi * (x - .5)) * .5 , 0, 1)).astype('uint8'))
        g = GR[n % 4]; im = cv2.subtract(cv2.add(im, g), np.full_like(im, 2))   # лёгкое зерно против полос на градиентах
        _c[:] = [n, cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)]
    return _c[1].copy()
def frame(d, T):
    im = base(d, T); s = cairo.ImageSurface.create_for_data(memoryview(im.data).cast('B'), cairo.FORMAT_RGB24, W, H, W * 4); c = cairo.Context(s); draw(c, T); s.flush(); return im[..., :3]
if __name__ == "__main__":
    d = sys.argv[1]
    if sys.argv[2] == 'still':
        os.makedirs(sys.argv[3], exist_ok=True)
        for x in sys.argv[4:]: cv2.imwrite(f"{sys.argv[3]}/t_{float(x):05.2f}.jpg", frame(d, float(x)))
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", sys.argv[3], "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", sys.argv[2]], stdin=subprocess.PIPE)
        for n in range(round(D * FPS)): p.stdin.write(np.ascontiguousarray(frame(d, n / FPS)).tobytes())
        p.stdin.close(); p.wait()
