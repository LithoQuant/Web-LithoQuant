"""Composite the agent film: chat panel on the left, the real LithoQuant
screen on the right; write keyframes and an ffmpeg concat list."""
import json, sys, pathlib
from PIL import Image, ImageDraw, ImageFont
SRC = pathlib.Path(sys.argv[1]); DST = pathlib.Path(sys.argv[2]); DST.mkdir(parents=True, exist_ok=True)
FPS = 20
F = "/home/kadek/Documents/software/LithoQuant/fonts/Inter/Inter-"
def font(w, s): return ImageFont.truetype(F + w + ".otf", s)
f_body, f_who, f_ev, f_head, f_small, f_tab = font("Regular", 19), font("SemiBold", 12), font("Medium", 15), font("SemiBold", 17), font("Regular", 13), font("Medium", 16)
W, H = 1920, 1080
PANEL = 560
BG = (0, 0, 0); PANEL_BG = (22, 22, 23); USER = (10, 108, 196); AGENT = (44, 44, 46)
INK = (245, 245, 247); MUTED = (161, 161, 166)
t = json.load(open(SRC / "timeline.json"))
chat = t["chat"]

def wrap(text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if fnt.getlength(test) <= width: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

PAD, BW = 26, PANEL - 2 * 26
def layout(msg):
    """(height, draw_fn) for one message."""
    who = msg["who"]
    if who == "event":
        lines = wrap(msg["text"], f_ev, BW - 40)
        h = 20 + 22 * len(lines)
        def draw(d, y):
            d.rounded_rectangle((PAD, y, PANEL - PAD, y + h), radius=16, outline=(72, 72, 74), width=1)
            for i, l in enumerate(lines):
                d.text((PANEL / 2, y + 10 + 22 * i + 11), l, font=f_ev, fill=MUTED, anchor="mm")
        return h, draw
    maxw = int(BW * 0.86)
    lines = wrap(msg["text"], f_body, maxw - 32)
    rows = msg.get("rows") or []
    lh = 27
    textw = max([f_body.getlength(l) for l in lines] + ([maxw - 32] if rows else [0]))
    bw = int(min(maxw, textw + 32))
    top = 30 if who == "agent" else 12
    h = top + lh * len(lines) + 14 + (len(rows) * 26 + 10 if rows else 0)
    def draw(d, y):
        x0 = PAD if who == "agent" else PANEL - PAD - bw
        d.rounded_rectangle((x0, y, x0 + bw, y + h), radius=20, fill=AGENT if who == "agent" else USER)
        if who == "agent":
            d.text((x0 + 16, y + 11), "AI ASSISTANT", font=f_who, fill=(150, 150, 156))
        for i, l in enumerate(lines):
            d.text((x0 + 16, y + top + lh * i), l, font=f_body, fill=INK)
        if rows:
            ty = y + top + lh * len(lines) + 8
            cols = [x0 + 16, x0 + 16 + 170, x0 + 16 + 290]
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    d.text((cols[c], ty + 26 * r), cell, font=f_tab if r else f_small,
                           fill=MUTED if r == 0 else INK)
                if r == 0:
                    d.line((x0 + 16, ty + 21, x0 + bw - 16, ty + 21), fill=(72, 72, 74))
    return h, draw

def panel(n, typing):
    img = Image.new("RGB", (PANEL, H), PANEL_BG)
    d = ImageDraw.Draw(img)
    items = [layout(m) for m in chat[:n]]
    gap = 16
    total = sum(h for h, _ in items) + gap * len(items) + (58 if typing else 0)
    area_top, area_bot = 96, H - 40
    y = area_top + min(0, (area_bot - area_top) - total)
    for h, draw in items:
        if y + h > area_top - 400:
            draw(d, y)
        y += h + gap
    if typing:
        d.rounded_rectangle((PAD, y, PAD + 78, y + 44), radius=20, fill=AGENT)
        for i in range(3):
            cx = PAD + 22 + 17 * i
            d.ellipse((cx - 4, y + 18, cx + 4, y + 26), fill=(142, 142, 147))
    # header over scrolled content
    d.rectangle((0, 0, PANEL, 80), fill=PANEL_BG)
    d.text((PAD, 26), "AI assistant", font=f_head, fill=INK)
    d.text((PAD, 50), "connected to LithoQuant through its MCP agent server", font=f_small, fill=MUTED)
    d.line((0, 80, PANEL, 80), fill=(44, 44, 46))
    return img

rows = []
cache = {}
for i, fr in enumerate(t["frames"]):
    out = Image.new("RGB", (W, H), BG)
    key = (fr["chat"], fr["typing"])
    if key not in cache: cache[key] = panel(*key)
    out.paste(cache[key], (0, 0))
    scr = Image.open(SRC / "frames" / fr["img"]).convert("RGB")
    aw, ah = W - PANEL - 40, H - 80
    s = min(aw / scr.width, ah / scr.height)
    scr = scr.resize((round(scr.width * s), round(scr.height * s)), Image.LANCZOS)
    x = PANEL + 20 + (aw - scr.width) // 2; y = (H - scr.height) // 2
    out.paste(scr, (x, y))
    p = DST / f"c{i:04d}.png"; out.save(p)
    rows.append(f"file '{p}'\nduration {fr['hold'] / FPS:.3f}")
rows.append("file '" + str(DST / ('c%04d.png' % (len(t['frames']) - 1))) + "'")
open(DST / "list.txt", "w").write("\n".join(rows) + "\n")
print("keyframes", len(rows) - 1)
