import cairocffi as cairo, json, sys, os
from collections import namedtuple
TE = namedtuple('TE', 'xb yb w h xa ya')
W, H = 1080, 1350
NAVY = (0.075, 0.122, 0.231); NAVY2 = (0.118, 0.180, 0.322); GOLD = (0.957, 0.690, 0.235)
RED = (0.886, 0.247, 0.263); WHITE = (1, 1, 1); INK = (0.09, 0.11, 0.17); MUTED = (0.42, 0.45, 0.52)
PAPER = (0.973, 0.965, 0.945); TEAL = (0.141, 0.565, 0.510)

def font(c, size, weight="bold"):
    w = {"bold": cairo.FONT_WEIGHT_BOLD, "normal": cairo.FONT_WEIGHT_NORMAL}[weight]
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, w); c.set_font_size(size)
def ext(c, s): return TE(*c.text_extents(s))
def wrap(c, s, size, maxw, weight="bold"):
    font(c, size, weight); out = []
    for para in s.split("\n"):
        cur = ""
        for w_ in para.split(" "):
            t = (cur + " " + w_).strip()
            if ext(c, t).xa > maxw and cur: out.append(cur); cur = w_
            else: cur = t
        out.append(cur)
    return out
def text(c, s, x, y, size, col, weight="bold", align="l", a=1):
    font(c, size, weight); e = ext(c, s)
    xx = x if align == "l" else (x - e.xa / 2 if align == "c" else x - e.xa)
    c.move_to(xx, y); c.set_source_rgba(*col, a); c.show_text(s); c.new_path(); return e.xa
def para(c, s, x, y, size, col, maxw, lh=1.28, weight="bold", align="l"):
    lines = wrap(c, s, size, maxw, weight)
    for i, ln in enumerate(lines): text(c, ln, x, y + i * size * lh, size, col, weight, align)
    return y + len(lines) * size * lh
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -1.5708, 0); c.arc(x + w - r, y + h - r, r, 0, 1.5708)
    c.arc(x + r, y + h - r, r, 1.5708, 3.1416); c.arc(x + r, y + r, r, 3.1416, 4.7124); c.close_path()
def fill(c, col, a=1): c.set_source_rgba(*col, a); c.fill()

def chrome(c, i, n, dark):
    fg = WHITE if dark else NAVY
    rrect(c, 72, 64, 300, 56, 28); fill(c, GOLD if dark else NAVY)
    text(c, "CAPACITY CHINA", 222, 101, 24, NAVY if dark else WHITE, align="c")
    text(c, f"{i}/{n}", W - 72, 101, 26, fg, align="r", a=0.6)
    # progress dots
    for k in range(n):
        x = W / 2 - (n - 1) * 14 + k * 28
        c.arc(x, H - 60, 6 if k == i - 1 else 4, 0, 6.2832); fill(c, fg, 1 if k == i - 1 else 0.3)
    text(c, "@capacity.china.kz", 72, H - 52, 22, fg, "normal", a=0.55)
    if i < n: text(c, "Листайте →", W - 72, H - 52, 24, GOLD if dark else RED, align="r")

def cover(c, s, i, n):
    c.rectangle(0, 0, W, H); fill(c, NAVY)
    # decorative ring
    c.arc(W + 40, 260, 330, 0, 6.2832); c.set_source_rgba(*GOLD, 0.10); c.set_line_width(70); c.stroke()
    c.arc(-80, H - 140, 240, 0, 6.2832); c.set_source_rgba(*WHITE, 0.05); c.set_line_width(50); c.stroke()
    y = 330
    if s.get("kicker"):
        rrect(c, 72, y - 50, 40 + ext_w(c, s["kicker"], 28), 64, 32); fill(c, RED)
        text(c, s["kicker"], 92, y - 7, 28, WHITE); y += 70
    y = para(c, s["title"], 72, y + 70, s.get("size", 92), WHITE, W - 144, 1.1)
    if s.get("hl"):
        y = para(c, s["hl"], 72, y + 10, s.get("size", 92), GOLD, W - 144, 1.1)
    if s.get("sub"): para(c, s["sub"], 72, y + 60, 38, WHITE, W - 160, 1.35, "normal")
    chrome(c, i, n, True)

def ext_w(c, s, size): font(c, size); return ext(c, s).xa

def items(c, s, i, n):
    c.rectangle(0, 0, W, H); fill(c, PAPER)
    TS, BS = 46, 34
    def meas(it):
        tl = wrap(c, it[1], TS, W - 144 - 180); bl = wrap(c, it[2], BS, W - 144 - 180, "normal")
        return tl, bl, 70 + len(tl) * (TS + 10) + len(bl) * (BS + 12) + 30
    hl = wrap(c, s.get("head", ""), 60, W - 144)
    total = len(hl) * 70 + 40 + sum(meas(it)[2] + 30 for it in s["items"])
    y = max(200, 170 + (H - 290 - total) / 2) + 50
    if s.get("head"): y = para(c, s["head"], 72, y, 60, NAVY, W - 144, 1.15) + 30
    for it in s["items"]:
        num, title, body = it
        bx, bw = 72, W - 144
        tl, bl, bh = meas(it)
        rrect(c, bx, y, bw, bh, 28); fill(c, WHITE)
        c.arc(bx + 82, y + 84, 50, 0, 6.2832); fill(c, RED if s.get("red") else NAVY)
        text(c, num, bx + 82, y + 100, 42, WHITE, align="c")
        yy = y + 84
        for ln in tl: text(c, ln, bx + 165, yy, TS, INK); yy += TS + 10
        yy += 8
        for ln in bl: text(c, ln, bx + 165, yy, BS, MUTED, "normal"); yy += BS + 12
        y += bh + 30
    if s.get("note"): para(c, s["note"], 72, y + 20, 26, MUTED, W - 144, 1.3, "normal")
    chrome(c, i, n, False)

def table(c, s, i, n):
    c.rectangle(0, 0, W, H); fill(c, PAPER)
    y = para(c, s["head"], 72, 230, 60, NAVY, W - 144, 1.15) + 40
    rows = s["rows"]
    for k, (a, b) in enumerate(rows):
        last = k == len(rows) - 1
        rh = 104
        rrect(c, 72, y, W - 144, rh, 20); fill(c, NAVY if last else WHITE)
        text(c, a, 104, y + 64, 36, WHITE if last else INK, "bold" if last else "normal")
        text(c, b, W - 104, y + 64, 40, GOLD if last else NAVY, align="r")
        y += rh + 14
    if s.get("note"): para(c, s["note"], 72, y + 40, 28, MUTED, W - 144, 1.35, "normal")
    chrome(c, i, n, False)

def big(c, s, i, n):
    c.rectangle(0, 0, W, H); fill(c, PAPER)
    hl = wrap(c, s["head"], 76, W - 144); bl = wrap(c, s["body"], 44, W - 144, "normal")
    xl = wrap(c, s.get("box", ""), 40, W - 220)
    total = len(hl) * 84 + 60 + len(bl) * 62 + 40 + len(xl) * 56 + 80
    y = 170 + (H - 290 - total) / 2 + 76
    y = para(c, s["head"], 72, y, 76, NAVY, W - 144, 1.1)
    y = para(c, s["body"], 72, y + 60, 44, INK, W - 144, 1.4, "normal")
    if s.get("box"):
        lines = wrap(c, s["box"], 40, W - 220)
        bh = len(lines) * 56 + 76
        rrect(c, 72, y + 40, W - 144, bh, 28); fill(c, NAVY)
        c.rectangle(72, y + 40, 12, bh); fill(c, GOLD)
        for k, ln in enumerate(lines): text(c, ln, 116, y + 104 + k * 56, 40, WHITE)
    chrome(c, i, n, False)

def cta(c, s, i, n):
    c.rectangle(0, 0, W, H); fill(c, NAVY)
    c.arc(W / 2, 520, 300, 0, 6.2832); c.set_source_rgba(*GOLD, 0.08); c.fill()
    y = para(c, s["head"], W / 2, 380, 64, WHITE, W - 160, 1.15, align="c")
    rrect(c, 140, y + 40, W - 280, 150, 75); fill(c, GOLD)
    text(c, s["word"], W / 2, y + 140, 72, NAVY, align="c")
    text(c, "в Direct", W / 2, y + 250, 40, WHITE, "normal", align="c")
    para(c, s["body"], W / 2, y + 360, 34, WHITE, W - 200, 1.4, "normal", "c")
    chrome(c, i, n, True)

KIND = {"cover": cover, "items": items, "table": table, "big": big, "cta": cta}

def render(spec, outdir):
    os.makedirs(outdir, exist_ok=True); n = len(spec); paths = []
    for i, s in enumerate(spec, 1):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        KIND[s["kind"]](c, s, i, n); surf.flush()
        p = f"{outdir}/slide_{i:02d}.png"; surf.write_to_png(p); paths.append(p)
    return paths

if __name__ == "__main__":
    specs = json.load(open(sys.argv[1]))
    for name, spec in specs.items(): print(render(spec, f"/home/claude/car/out/{name}"))
