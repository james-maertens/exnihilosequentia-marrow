#!/usr/bin/env python3
"""32px drawing helpers shared by the port's art tools (used by tools/make_exnihilo.py).

Everything here draws new markers; it never reads upstream artwork.
"""
import json, math, os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods/startechnology/assets/gtceu")
N, S = 32, 4
LINE = (30, 26, 38, 255)

class Pal:
    """Marker colours: hi and md go to the body layer, lo and dk to the shadow layer, sp to the line layer."""
    hi, md, lo, dk, sp = (255,) * 4, (214, 214, 214, 255), (255, 255, 254, 255), (176, 176, 175, 255), (255, 255, 253, 255)
P = Pal
LAYER = {P.hi: 0, P.md: 0, P.lo: 1, P.dk: 1, P.sp: 2}

class Art:
    def __init__(a): a.im = Image.new("RGBA", (N * S,) * 2, (0,) * 4); a.d = ImageDraw.Draw(a.im)
    def poly(a, p, c): a.d.polygon([(x * S, y * S) for x, y in p], fill=c)
    def oval(a, x, y, u, v, c): a.d.ellipse([x * S, y * S, u * S - 1, v * S - 1], fill=c)
    def box(a, x, y, u, v, c): a.d.rectangle([x * S, y * S, u * S - 1, v * S - 1], fill=c)
    def arc(a, x, y, u, v, s, e, c, w): a.d.arc([x * S, y * S, u * S, v * S], s, e, fill=c, width=int(w * S))
    def cut(a, x, y, u, v): a.oval(x, y, u, v, (0,) * 4)
    def shrink(a):
        o = Image.new("RGBA", (N, N))
        for y in range(N):
            for x in range(N):
                n = {}
                for j in range(S):
                    for i in range(S):
                        c = a.im.getpixel((x * S + i, y * S + j)); n[c] = n.get(c, 0) + 1
                o.putpixel((x, y), max(n, key=n.get))
        return o

def split(im, extra=()):
    """Separates marker colours into tint layers and adds the outline."""
    L = [Image.new("RGBA", (N, N)) for _ in range(3)]
    solid = lambda x, y: 0 <= x < N and 0 <= y < N and im.getpixel((x, y))[3]
    for y in range(N):
        for x in range(N):
            c = im.getpixel((x, y))
            if c[3]:
                k = LAYER.get(c, 2)
                if c == P.sp: L[0].putpixel((x, y), P.hi); L[2].putpixel((x, y), (255, 255, 255, 150))
                else: L[k].putpixel((x, y), (c[0],) * 3 + (255,) if k < 2 else c)
            elif any(solid(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): L[2].putpixel((x, y), LINE)
    for x, y, c in extra: L[2].putpixel((x, y), c)
    return L

def rot(cx, cy, t, pts): return [(cx + math.cos(t) * u - math.sin(t) * v, cy + math.sin(t) * u + math.cos(t) * v) for u, v in pts]
def rough(cx, cy, r, s, n=9): return [(cx + math.cos(k * math.tau / n) * r * (.76 + .06 * ((k * 7 + s * 5) % 5)), cy + math.sin(k * math.tau / n) * r * (.76 + .06 * ((k * 3 + s) % 5))) for k in range(n)]

def lumps(a, spots):
    for cx, cy, r, s in spots:
        a.poly(rough(cx, cy, r, s), P.dk); a.poly(rough(cx - .5, cy - .8, r * .86, s), P.md)
        a.poly([(cx - r * .55, cy - r * .1), (cx - r * .1, cy - r * .65), (cx + r * .3, cy - r * .3), (cx - r * .1, cy + r * .1)], P.hi); a.box(cx - 1.5, cy - r * .5, cx + .5, cy - r * .5 + 1, P.sp)
def stick(a, x0, y0, x1, y1, w):
    t = math.atan2(y1 - y0, x1 - x0); n = math.hypot(x1 - x0, y1 - y0)
    a.poly(rot(x0, y0, t, [(0, -w), (n, -w), (n, w), (0, w)]), P.lo); a.poly(rot(x0, y0, t, [(0, -w), (n, -w), (n, w * .3), (0, w * .3)]), P.md)
    a.poly(rot(x0, y0, t, [(1, -w * .65), (n - 2, -w * .65), (n - 2, -w * .15), (1, -w * .15)]), P.sp); a.oval(x1 - w, y1 - w, x1 + w, y1 + w, P.hi)
def sheet(a, y=0, thick=3):
    q = lambda p: [(u, v + y) for u, v in p]
    a.poly(q([(3, 12), (20, 4), (29, 17), (29, 17 + thick), (12, 26 + thick), (3, 12 + thick)]), P.dk); a.poly(q([(3, 12), (20, 4), (29, 17), (12, 26)]), P.md)
    a.poly(q([(3, 12), (20, 4), (21.5, 6.2), (4.5, 14.4)]), P.hi); a.poly(q([(11, 13), (19, 9), (21, 12), (13, 16)]), P.hi); a.poly(q([(6, 11.6), (12, 8.8), (12.6, 9.8), (6.6, 12.6)]), P.sp)

def tint(im, c):
    o = im.copy(); px = o.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            px[x, y] = (r * (c >> 16) // 255, g * (c >> 8 & 255) // 255, b * (c & 255) // 255, al)
    return o


