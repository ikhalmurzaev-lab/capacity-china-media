"""Сторис 1080x1920: python3 tools/make_stories.py spec.json outdir
Типы: cover, items, cta. Важное держим в y 270..1560 (сверху и снизу интерфейс Instagram)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_carousel import *
from PIL import Image
H = 1920

def brand(c, dark):
    rrect(c, 72, 270, 300, 56, 28); fill(c, GOLD if dark else NAVY)
    text(c, "CAPACITY CHINA", 222, 309, 24, NAVY if dark else WHITE, align="c")
    text(c, "@capacity.china.kz", W - 72, 308, 28, WHITE if dark else NAVY, "normal", "r", 0.7)

def cover(c, s):
    c.rectangle(0, 0, W, H); fill(c, NAVY)
    c.arc(W + 40, 520, 380, 0, 6.2832); c.set_source_rgba(*GOLD, 0.10); c.set_line_width(80); c.stroke()
    c.arc(-80, 1640, 300, 0, 6.2832); c.set_source_rgba(*WHITE, 0.05); c.set_line_width(60); c.stroke()
    rrect(c, 72, 560, 56 + ext_w(c, s["kicker"], 34), 78, 39); fill(c, RED)
    text(c, s["kicker"], 100, 611, 34, WHITE)
    y = para(c, s["title"], 72, 770, 112, WHITE, W - 144, 1.12)
    y = para(c, s["hl"], 72, y + 6, 112, GOLD, W - 144, 1.12)
    para(c, s["sub"], 72, y + 40, 48, WHITE, W - 144, 1.38, "normal")
    brand(c, True)

def items(c, s):
    c.rectangle(0, 0, W, H); fill(c, PAPER)
    y = para(c, s["head"], 72, 460, 76, NAVY, W - 144, 1.12) - 20
    for num, t, b in s["items"]:
        bl = wrap(c, b, 40, W - 144 - 210, "normal"); bh = 122 + len(bl) * 54 + 28
        rrect(c, 72, y, W - 144, bh, 32); fill(c, WHITE)
        c.arc(158, y + 88, 52, 0, 6.2832); fill(c, RED); text(c, num, 158, y + 104, 46, WHITE, align="c")
        text(c, t, 242, y + 90, 50, INK)
        for k, l in enumerate(bl): text(c, l, 242, y + 158 + k * 54, 40, MUTED, "normal")
        y += bh + 32
    brand(c, False)

def cta(c, s):
    c.rectangle(0, 0, W, H); fill(c, NAVY)
    c.arc(W / 2, 900, 400, 0, 6.2832); fill(c, GOLD, 0.08)
    y = para(c, s["head"], W / 2, 600, 80, WHITE, W - 144, 1.15, align="c")
    text(c, "Напишите в Direct", W / 2, y + 50, 46, WHITE, "normal", "c")
    rrect(c, 120, y + 100, W - 240, 190, 95); fill(c, GOLD)
    text(c, s["word"], W / 2, y + 228, 92, NAVY, align="c")
    para(c, s["body"], W / 2, y + 400, 44, WHITE, W - 160, 1.4, "normal", "c")
    brand(c, True)

if __name__ == "__main__":
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for i, s in enumerate(json.load(open(sys.argv[1])), 1):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
        {"cover": cover, "items": items, "cta": cta}[s["kind"]](c, s); surf.flush()
        p = f"{out}/story_{i:02d}.png"; surf.write_to_png(p)
        Image.open(p).convert("RGB").save(p[:-3] + "jpg", quality=95); os.remove(p)
