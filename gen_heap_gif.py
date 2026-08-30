"""Render animated GIFs of heapify building a heap, one frame per comparison/swap.

The frames come from actually running sift-down, so the animation can't drift from
the algorithm.  Run:  python3 gen_heap_gif.py
Output: study-materials/images/ds-heap-build-min.gif, ds-heap-build-max.gif
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "study-materials", "images")

# ---------------------------------------------------------------- palette (site colors)
BG      = "#0f1320"
INK     = "#e8ecf6"
MUTED   = "#9aa6c2"
DIM     = "#8892aa"
LINE    = "#2b3350"
NODE    = "#232b44"
CELL    = "#1c2236"
PANEL   = "#171c2e"
GREEN   = "#22d3a6"
ORANGE  = "#ff8a4c"
AMBER   = "#f0a742"

S = 2                      # supersample factor, downscaled at the end
W, H = 640, 364

FONTS = "/System/Library/Fonts/Supplemental/"
def font(name, size):
    return ImageFont.truetype(FONTS + name, size * S)

F_TITLE = font("Arial Bold.ttf", 16)
F_SUB   = font("Arial.ttf", 12)
F_NODE  = font("Arial Bold.ttf", 15)
F_CELL  = font("Arial.ttf", 15)
F_IDX   = font("Arial.ttf", 11)
F_CAP   = font("Arial Bold.ttf", 13)
F_CAP2  = font("Arial.ttf", 12)
F_STEP  = font("Arial.ttf", 11)

# ---------------------------------------------------------------- geometry (7 nodes)
NODE_XY = [(320, 92), (215, 152), (425, 152), (160, 212), (270, 212), (370, 212), (480, 212)]
R       = 20
CELL_W, CELL_H, CELL_Y = 52, 36, 246
CELL_X0 = 320 - (7 * CELL_W) // 2


# ---------------------------------------------------------------- the algorithm, logged
def heapify_frames(a, want_max):
    """Bottom-up heapify; yields one frame descriptor per compare / swap / stop."""
    a = list(a)
    n = len(a)
    beats = (lambda x, y: x > y) if want_max else (lambda x, y: x < y)
    word = "max" if want_max else "min"
    rel  = "≥" if want_max else "≤"
    out = []

    def emit(**kw):
        kw.setdefault("hot", None); kw.setdefault("kids", ()); kw.setdefault("pair", ())
        kw["array"] = list(a)
        out.append(kw)

    emit(l1="start at i = n/2 - 1 = 2, the last node that has children",
         l2="indices 3…6 are leaves — a lone leaf is already a valid heap",
         leaves=True, ms=1900)

    for i in range(n // 2 - 1, -1, -1):
        j = i
        while True:
            l, r = 2 * j + 1, 2 * j + 2
            if l >= n:                                   # a leaf: nothing to compare
                break
            kids = (l, r) if r < n else (l,)
            best = l
            for c in kids[1:]:
                if beats(a[c], a[best]):
                    best = c
            kidtxt = " and ".join(str(a[c]) for c in kids)
            pick = "max" if want_max else "min"
            sign = ">" if want_max else "<"
            if beats(a[best], a[j]):
                emit(hot=j, kids=kids, ms=1100,
                     l1=f"i = {j}: compare {a[j]} with {kidtxt}",
                     l2=f"{pick}({', '.join(str(a[c]) for c in kids)}) = {a[best]} {sign} {a[j]} → swap")
                x, y = a[j], a[best]
                a[j], a[best] = a[best], a[j]
                nxt = 2 * best + 1
                emit(pair=(j, best), ms=1100,
                     l1=f"swap {x} ↔ {y}",
                     l2=(f"keep sifting {x} down from index {best}" if nxt < n
                         else f"{x} is a leaf now → this subtree is a heap"))
                j = best
            else:
                emit(hot=j, kids=kids, ms=1250,
                     l1=f"i = {j}: compare {a[j]} with {kidtxt}",
                     l2=f"{a[j]} {rel} both children already → nothing to do")
                break

    emit(done=True, ms=2800,
         l1=f"{word}-heap complete — root = {a[0]} is the {word}imum",
         l2=f"{a} — heap-ordered, and note it is NOT sorted")
    return out


# ---------------------------------------------------------------- drawing
def draw_frame(fr, want_max):
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)
    a = fr["array"]
    n = len(a)

    def xy(p):    return (p[0] * S, p[1] * S)
    def box(x, y, w, h):  return [x * S, y * S, (x + w) * S, (y + h) * S]

    word = "max" if want_max else "min"
    rel  = "≥" if want_max else "≤"
    d.text(xy((20, 26)), f"Heapify — building a {word.upper()}-heap bottom-up",
           font=F_TITLE, fill=INK, anchor="ls")
    d.text(xy((20, 48)), f"every parent must end up {rel} both of its children", font=F_SUB,
           fill=MUTED, anchor="ls")
    d.text(xy((620, 30)), fr.get("badge", ""), font=F_STEP, fill=DIM, anchor="rs")

    if fr.get("leaves"):                                  # highlight the skipped leaf row
        d.rounded_rectangle(box(132, 186, 376, 52), radius=8 * S, fill=PANEL, outline=LINE, width=S)

    hot, kids, pair = fr["hot"], fr["kids"], fr["pair"]

    def color_of(i):
        if fr.get("done"):
            return GREEN if i == 0 else LINE
        if i == hot or i in pair:
            return ORANGE if i == hot else GREEN
        if i in kids:
            return AMBER
        return LINE

    for i in range(n):                                    # edges first
        for c in (2 * i + 1, 2 * i + 2):
            if c < n:
                lit = (i == hot and c in kids) or (i in pair and c in pair)
                d.line([xy(NODE_XY[i]), xy(NODE_XY[c])],
                       fill=(ORANGE if lit else LINE), width=2 * S)

    for i in range(n):                                    # nodes
        cx, cy = NODE_XY[i]
        col = color_of(i)
        d.ellipse(box(cx - R, cy - R, 2 * R, 2 * R), fill=NODE, outline=col, width=2 * S)
        d.text(xy((cx, cy)), str(a[i]), font=F_NODE,
               fill=(INK if col == LINE else col), anchor="mm")

    for i in range(n):                                    # array strip + indices
        x = CELL_X0 + i * CELL_W
        col = color_of(i)
        d.rectangle(box(x, CELL_Y, CELL_W, CELL_H), fill=CELL, outline=col, width=2 * S)
        d.text(xy((x + CELL_W // 2, CELL_Y + CELL_H // 2)), str(a[i]), font=F_CELL,
               fill=(INK if col == LINE else col), anchor="mm")
        d.text(xy((x + CELL_W // 2, CELL_Y + CELL_H + 14)), str(i), font=F_IDX,
               fill=DIM, anchor="mm")

    d.text(xy((320, 326)), fr["l1"], font=F_CAP,
           fill=(GREEN if fr.get("done") else INK), anchor="mm")
    d.text(xy((320, 350)), fr["l2"], font=F_CAP2,
           fill=(GREEN if fr.get("done") else MUTED), anchor="mm")

    return im.resize((W, H), Image.LANCZOS)


def build(name, start, want_max):
    frames = heapify_frames(start, want_max)
    for k, fr in enumerate(frames):
        fr["badge"] = f"step {k + 1} / {len(frames)}"
    imgs = [draw_frame(fr, want_max) for fr in frames]

    stack = Image.new("RGB", (W, H * len(imgs)))          # one shared palette, no flicker
    for k, im in enumerate(imgs):
        stack.paste(im, (0, k * H))
    pal = stack.convert("P", palette=Image.ADAPTIVE, colors=128)
    quant = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in imgs]

    path = os.path.join(OUT, name)
    quant[0].save(path, save_all=True, append_images=quant[1:],
                  duration=[fr["ms"] for fr in frames], loop=0, disposal=1, optimize=True)
    print(f"{name}: {len(frames)} frames, {os.path.getsize(path) / 1024:.0f} KB")


if __name__ == "__main__":
    build("ds-heap-build-min.gif", [9, 4, 7, 1, 8, 3, 6], want_max=False)
    build("ds-heap-build-max.gif", [9, 4, 7, 1, 8, 3, 6], want_max=True)
