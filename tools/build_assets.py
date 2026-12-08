#!/usr/bin/env python3
"""
Generates every image in assets/ for the profile README.

    pip install numpy pillow
    python tools/build_assets.py

Method: draw a grayscale scene -> Bayer 8x8 ordered dither to 3 ink levels
-> run-length merge into SVG <path> rects. Each ink level is its own group,
so CSS can "breathe" the levels out of phase and the dither shimmers.
Edit PROJECTS below to change card text, then re-run and commit assets/.
"""
import math
import pathlib
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

# cyanotype: prussian ground, pale-cyan ink, one amber accent
BG, K1, K2, K3 = "#0A2342", "#1D4E7E", "#4F8FBF", "#D9EEF7"
AMBER, EDGE, SOFT = "#FFB703", "#2A5C8A", "#8DBBDD"
FONT = "'SF Mono','JetBrains Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"

REPOS = "https://github.com/omhome16?tab=repositories"
PROJECTS = [
    dict(slug="metis", name="Metis", art="metis",
         url="https://github.com/omhome16/Metis",
         blurb=["Self-organizing knowledge library. Hybrid RAG,",
                "graph boosting, cited answers over SSE."],
         tags="fastapi / pgvector / neo4j / redis / bge-m3"),
    dict(slug="iris", name="Iris", art="iris",
         url="https://github.com/omhome16/Iris",
         blurb=["Agent harness: swap how it thinks, remembers",
                "and speaks without forking the runtime."],
         tags="python / sqlite / postgres / mcp / evals"),
    dict(slug="xeno", name="Xeno AI", art="xeno",
         url="https://github.com/omhome16/Xeno-AI--mini-CRM-agent",
         blurb=["Mini CRM agent that runs customer segments",
                "and campaigns from first prompt to delivery."],
         tags="langgraph / fastapi / postgres / redis / sqlglot"),
    dict(slug="neuromem", name="NeuroMem", art="mem",
         url="https://github.com/omhome16/NeuroMem",
         blurb=["Human-inspired persistent memory engine",
                "for LLMs."],
         tags="python / agent memory"),
    dict(slug="lgg", name="lgg-MRI segmentation", art="lgg",
         url="https://github.com/omhome16/lgg-MRI-medical-image-segmentation",
         blurb=["Low-grade glioma segmentation from multi-modal",
                "MRI with U-Net and attention U-Net."],
         tags="python / u-net / attention u-net / mri"),
    dict(slug="hinglish", name="Hinglish-AI", art="hing",
         url="https://github.com/omhome16/Hinglish-AI",
         blurb=["Code-mixed Hindi-English conversational agent",
                "with a voice interface."],
         tags="python / voice / hindi + english"),
    # TODO: fill in the real one-liner, tags and repo URL for Biyoo
    dict(slug="biyoo", name="Biyoo", art="plasma", url=REPOS,
         blurb=["one line about Biyoo goes here.",
                "edit PROJECTS in tools/build_assets.py"],
         tags="stack / goes / here"),
    dict(slug="more", name="and more", art="more", url=REPOS,
         blurb=["The rest of the repositories,",
                "one click away."],
         tags="github.com/omhome16"),
]

# ------------------------------------------------------------------ dither
def bayer(n=8):
    m = np.array([[0, 2], [3, 1]])
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size

B8 = bayer(8)

def dither(v, k=3):
    h, w = v.shape
    t = np.tile(B8, (h // 8 + 1, w // 8 + 1))[:h, :w]
    s = np.clip(v, 0, 1) * k
    base = np.floor(s)
    return np.clip(base + ((s - base) > t), 0, k).astype(int)

def runs(mask):
    d = []
    for y, row in enumerate(mask):
        x, w = 0, len(row)
        while x < w:
            if row[x]:
                x0 = x
                while x < w and row[x]:
                    x += 1
                d.append(f"M{x0} {y}h{x - x0}v1h-{x - x0}z")
            else:
                x += 1
    return "".join(d)

def cells(field, accent=None, cell=5, ox=0, oy=0):
    lv = dither(field)
    out = [f'<g transform="translate({ox} {oy}) scale({cell})" shape-rendering="crispEdges">']
    for i, col in zip((1, 2, 3), (K1, K2, K3)):
        m = lv == i
        if accent is not None:
            m = m & ~accent
        d = runs(m)
        if d:
            out.append(f'<path class="a{i}" fill="{col}" d="{d}"/>')
    if accent is not None:
        d = runs(accent)
        if d:
            out.append(f'<path class="ac" fill="{AMBER}" d="{d}"/>')
    out.append("</g>")
    return "".join(out)

# ------------------------------------------------------------------ svg shell
CSS = """<style>
text{font-family:__FONT__}
.a1{animation:br 5s ease-in-out infinite}
.a2{animation:br 7s ease-in-out -2s infinite}
.a3{animation:br2 9s ease-in-out -4s infinite}
.ac{animation:pl 3.2s ease-in-out infinite}
@keyframes br{0%,100%{opacity:1}50%{opacity:.5}}
@keyframes br2{0%,100%{opacity:1}50%{opacity:.8}}
@keyframes pl{0%,100%{opacity:1}50%{opacity:.4}}
@keyframes tw{0%,55%{opacity:1}56%,100%{opacity:0}}
@keyframes sc{from{transform:translateY(-90px)}to{transform:translateY(470px)}}
@keyframes ty{0%{transform:translateX(0)}22%{transform:translateX(340px)}92%{transform:translateX(340px)}93%,100%{transform:translateX(0)}}
.tw1{animation:tw 3.6s steps(1,end) infinite}
.tw2{animation:tw 3.6s steps(1,end) -1.8s infinite}
.sc{animation:sc 9s linear infinite}
.cv{animation:ty 12s steps(22,end) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.cv,.sc{display:none}}
</style>""".replace("__FONT__", FONT)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def doc(w, h, title, desc, body, frame=False):
    fr = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{EDGE}"/>'
          if frame else "")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title>'
            f'<desc id="d">{esc(desc)}</desc>{CSS}<rect width="{w}" height="{h}" fill="{BG}"/>'
            f'{body}{fr}</svg>\n')

def save(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{name:22s}{len(svg) / 1024:7.1f} KB")

# ------------------------------------------------------------------ drawing helpers
SS = 4
CW, CH = 90, 32          # card art grid (cells of 5px -> 450x160)

def canvas(w=CW, h=CH):
    img = Image.new("L", (w * SS, h * SS), 0)
    return img, ImageDraw.Draw(img)

def P(x, y):
    return (x * SS, y * SS)

def arr(img, w=CW, h=CH):
    return np.asarray(img.resize((w, h), Image.LANCZOS), dtype=float) / 255

def load_font(px):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
              "/Library/Fonts/Menlo.ttc", "C:/Windows/Fonts/consolab.ttf"]:
        try:
            return ImageFont.truetype(p, px)
        except OSError:
            pass
    return ImageFont.load_default(px)

def sphere(h, w, cx, cy, R, light=(-0.5, -0.6, 0.62), bands=True):
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    r2 = dx * dx + dy * dy
    inside = r2 < R * R
    nz = np.sqrt(np.clip(1 - r2 / (R * R), 0, 1))
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    I = np.clip(dx / R * L[0] + dy / R * L[1] + nz * L[2], 0, 1)
    b = 0.86 + 0.14 * np.sin(dy / R * 16 + np.sin(dx / R * 3) * 1.5) if bands else 1
    return np.where(inside, np.clip(I ** 0.9 * b * 1.05 + 0.04, 0, 1), 0), inside, dx, dy

# ------------------------------------------------------------------ card art
def art_metis():
    rng = random.Random(11)
    img, d = canvas()
    acc, ad = canvas()
    clusters = [(17, 16), (46, 11), (73, 19)]
    nodes = []
    for cx, cy in clusters:
        pts = [(cx, cy)]
        for _ in range(7):
            a, r = rng.uniform(0, 6.283), rng.uniform(4, 10)
            pts.append((cx + r * math.cos(a) * 1.4, cy + r * math.sin(a) * 0.9))
        nodes.append(pts)
    for pts in nodes:
        for p in pts:
            near = sorted(range(len(pts)), key=lambda j: (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2)[1:3]
            for j in near:
                d.line([P(*p), P(*pts[j])], fill=150, width=SS)
    hubs = [n[0] for n in nodes]
    for a, b in [(0, 1), (1, 2)]:
        d.line([P(*hubs[a]), P(*hubs[b])], fill=110, width=SS)
    for pts in nodes:
        for i, p in enumerate(pts):
            r = 2.6 if i == 0 else 1.4
            d.ellipse([P(p[0] - r, p[1] - r), P(p[0] + r, p[1] + r)], fill=255)
    path = [nodes[0][3], hubs[0], hubs[1], hubs[2], nodes[2][2]]   # the retrieval path
    ad.line([P(*q) for q in path], fill=255, width=int(SS * 1.1))
    glow = img.filter(ImageFilter.GaussianBlur(SS * 1.6))
    return np.clip(np.maximum(arr(img), arr(glow) * 1.4), 0, 1), arr(acc) > 0.3

def art_iris():
    yy, xx = np.mgrid[0:CH, 0:CW]
    f, acc = np.zeros((CH, CW)), np.zeros((CH, CW), bool)
    cx, cy = CW / 2, CH / 2
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    r, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    R, Rp = 14.5, 5.2
    fib = 0.5 + 0.5 * np.sin(th * 34 + np.sin(th * 5) * 2) * np.sin(th * 13 + 1)
    prof = 1 - np.clip((r - Rp) / (R - Rp), 0, 1)
    iris = np.clip((0.25 + 0.6 * fib) * (0.65 + 0.5 * prof), 0, 1)
    half = 13 * np.clip(1 - (dx / 31) ** 2, 0, 1) ** 0.9
    lid = (np.abs(dy) < half) & (np.abs(dx) < 31)
    edge = lid == False
    edge = (np.abs(np.abs(dy) - half) < 0.9) & (np.abs(dx) < 31)
    f = np.where(lid, 0.12, 0)
    f = np.where(lid & (r < R), iris, f)
    f = np.where(lid & (r >= R - 1.2) & (r < R), 0.95, f)
    f = np.where(lid & (r < Rp), 0.0, f)
    f = np.where(edge, 0.9, f)
    acc |= (np.hypot(dx + 2, dy + 2) < 1.6)                        # glint
    # component slots either side, one swapped in (amber)
    for side, x0 in (("l", 2), ("r", CW - 8)):
        for row in (4, 13, 22):
            f[row:row + 6, x0:x0 + 6] = 0.18
            f[row, x0:x0 + 6] = f[row + 5, x0:x0 + 6] = 0.85
            f[row:row + 6, x0] = f[row:row + 6, x0 + 5] = 0.85
            ex = x0 + 6 if side == "l" else x0 - 1
            tx = 17 if side == "l" else CW - 18
            f[row + 3, min(ex, tx):max(ex, tx) + 1] = np.maximum(f[row + 3, min(ex, tx):max(ex, tx) + 1], 0.35)
    acc[14:18, CW - 7:CW - 3] = True
    return np.clip(f, 0, 1), acc

def art_xeno():
    f, acc = np.zeros((CH, CW)), np.zeros((CH, CW), bool)
    for i, (w, r) in enumerate(zip([84, 62, 40, 18], [1, 9, 17, 25])):
        x0 = (CW - w) // 2
        for y in range(r, r + 5):
            for x in range(x0, x0 + w):
                g = 1 - 0.5 * abs((x - CW / 2) / (w / 2))
                f[y, x] = np.clip((0.95 - 0.12 * i) * (0.55 + 0.45 * g), 0, 1)
        if i == 3:
            acc[r:r + 5, x0:x0 + w] = True
        else:
            for k in range(3):
                f[r + 5 + k, CW // 2 - (2 - k):CW // 2 + (2 - k) + 1] = 0.9
    return f, acc

def art_mem():
    f, acc = np.zeros((CH, CW)), np.zeros((CH, CW), bool)
    base, top = 29, 4
    rehearse = [(5, 9), (23, 16), (45, 28), (70, 60)]
    yc = np.full(CW, float(base))
    for x in range(CW):
        for k, (xk, tau) in enumerate(rehearse):
            nxt = rehearse[k + 1][0] if k + 1 < len(rehearse) else CW
            if xk <= x < nxt:
                yc[x] = base - (base - top) * math.exp(-(x - xk) / tau)
    for x in range(CW):
        y0 = int(round(yc[x]))
        y1 = int(round(yc[x - 1])) if x else y0
        for y in range(min(y0, y1), max(y0, y1) + 1):
            f[y, x] = 1
        for y in range(y0 + 1, base + 1):
            f[y, x] = 0.12 + 0.7 * math.exp(-(y - y0) / 5)
    for x in range(0, CW, 3):
        if f[20, x] < 0.35:
            f[20, x] = 0.35
    for xk, _ in rehearse:
        y = int(round(yc[xk]))
        for dx, dy in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
            acc[min(max(y + dy, 0), CH - 1), min(xk + dx, CW - 1)] = True
    return f, acc

def art_lgg():
    f, acc = np.zeros((CH, CW)), np.zeros((CH, CW), bool)
    PW = 40
    yy, xx = np.mgrid[0:CH, 0:PW]
    dx, dy = xx + 0.5 - PW / 2, yy + 0.5 - CH / 2
    e = (dx / 17) ** 2 + (dy / 14.5) ** 2
    brain, skull = e < 1, (e > 0.80) & (e < 1)
    tex = 0.40 + 0.16 * np.sin(dx * 0.95 + np.sin(dy * 0.55) * 2.2) * np.sin(dy * 0.85 + np.cos(dx * 0.4) * 1.5)
    vent = (((dx + 3) / 2.1) ** 2 + ((dy + 1) / 4.2) ** 2 < 1) | (((dx - 3) / 2.1) ** 2 + ((dy + 1) / 4.2) ** 2 < 1)
    th, rr = np.arctan2(dy + 4, dx - 6), np.hypot(dx - 6, dy + 4)
    rt = 4.6 * (1 + 0.25 * np.sin(3 * th + 0.6) + 0.12 * np.sin(5 * th))
    tumor = rr < rt
    halo = 0.30 * np.exp(-np.clip(rr - rt, 0, None) / 2.2) * brain
    mri = np.where(brain, tex, 0.0)
    mri = np.where(skull, 0.85, mri)
    mri = np.where(vent & brain & ~skull, 0.08, mri)
    mri = np.clip(mri + halo * ~skull, 0, 1)
    mri = np.where(tumor, 0.97, mri)
    right = np.where(skull, 0.35, np.where(brain, mri * 0.28, 0.0))
    f[:, 3:3 + PW], f[:, 47:47 + PW] = mri, right
    acc[:, 47:47 + PW] = tumor
    for k in range(3):                                   # > between the panels
        f[14 + k, 43 + k] = 1
        f[18 - k, 43 + k] = 1
    return np.clip(f, 0, 1), acc

def art_hing():
    rng = np.random.default_rng(5)
    f, acc = np.zeros((CH, CW)), np.zeros((CH, CW), bool)
    mid = CH / 2
    for x in range(2, CW - 2, 2):
        a = (0.30 + 0.70 * abs(math.sin(x * 0.19))) * (0.45 + 0.55 * abs(math.sin(x * 0.065 + 0.8))) * (0.8 + 0.2 * rng.random())
        half = max(1, int(round(a * 14)))
        for y in range(CH):
            dy = abs(y + 0.5 - mid)
            if dy < half:
                f[y, x] = 0.45 + 0.55 * (1 - dy / half)
    prev = None
    for x in range(CW):
        y = int(round(mid + 9 * math.sin(x * 0.21 + 0.5) * (0.4 + 0.6 * math.sin(x * 0.05 + 1) ** 2)))
        y = min(max(y, 0), CH - 1)
        for yy in range(min(y, prev if prev is not None else y), max(y, prev if prev is not None else y) + 1):
            acc[yy, x] = True
        prev = y
    return f, acc

def art_plasma():
    yy, xx = np.mgrid[0:CH, 0:CW]
    v = 0.5 + 0.5 * np.sin(xx * 0.11 + np.sin(yy * 0.23) * 2.0) * np.cos(yy * 0.19 + np.sin(xx * 0.07) * 2.5)
    v = np.clip(v * (0.35 + 0.65 * xx / CW), 0, 1)
    acc = np.zeros((CH, CW), bool)
    acc[12:15, 65:68] = True
    return v, acc

def art_more():
    f = np.zeros((CH, CW))
    for cx in (25, 45, 65):
        s, _, _, _ = sphere(CH, CW, cx, 16, 8.5, bands=False)
        f = np.maximum(f, s)
    return f, None

ARTS = dict(metis=art_metis, iris=art_iris, xeno=art_xeno, mem=art_mem, lgg=art_lgg,
            hing=art_hing, plasma=art_plasma, more=art_more)

def card(p):
    f, acc = ARTS[p["art"]]()
    W, H = 480, 290
    body = [cells(f, acc, 5, 15, 15),
            f'<path d="M15 187H465" stroke="{EDGE}" stroke-dasharray="2 4"/>',
            f'<text x="20" y="214" font-size="24" font-weight="700" fill="{K3}">{esc(p["name"])}</text>']
    for i, ln in enumerate(p["blurb"]):
        body.append(f'<text x="20" y="{239 + i * 18}" font-size="13" fill="{SOFT}">{esc(ln)}</text>')
    body.append(f'<text x="20" y="277" font-size="11" fill="{K2}">{esc(p["tags"])}</text>')
    save(f"card-{p['slug']}.svg",
         doc(W, H, p["name"], " ".join(p["blurb"]), "".join(body), frame=True))

# ------------------------------------------------------------------ hero
def hero():
    GW, GH = 200, 88
    yy, xx = np.mgrid[0:GH, 0:GW]
    big = 4
    img = Image.new("L", (GW * big, GH * big), 0)
    dr = ImageDraw.Draw(img)
    fnt = load_font(29 * big)
    dr.text((6 * big, 34 * big), "OM", font=fnt, fill=255, anchor="ls")
    dr.text((6 * big, 61 * big), "NAWALE", font=fnt, fill=255, anchor="ls")
    m = np.asarray(img.resize((GW, GH), Image.LANCZOS), dtype=float) / 255
    G = np.zeros((GH, GW))
    for base in (34, 61):
        top = base - 21
        t = np.clip((yy + 0.5 - top) / 21, 0, 1)
        G = np.where((yy >= top - 1) & (yy <= base + 1), 1.0 - 0.5 * t, G)
    T = m * G
    sh = np.zeros_like(m)
    sh[2:, 2:] = m[:-2, :-2] * 0.32
    F = np.maximum(T, np.where(T < 0.05, sh, 0))

    S, inside, dx, dy = sphere(GH, GW, 156, 44, 30)
    ca, sa = math.cos(-0.30), math.sin(-0.30)
    rx_, ry_ = dx * ca + dy * sa, -dx * sa + dy * ca
    e = (rx_ / 38) ** 2 + (ry_ / 9.5) ** 2
    ring = (e > 0.80) & (e < 1.0) & (~inside | (ry_ > 0))
    ringv = np.where(ry_ > 0, 0.80, 0.50) * np.where(e > 0.90, 1.0, 0.75)
    F = np.maximum(F, np.maximum(S, np.where(ring, ringv, 0)))
    acc = np.hypot(xx + 0.5 - 177, yy + 0.5 - 15) < 2.6                 # amber moon

    occ = F > 0.04
    occ2 = occ.copy()
    for s in (1, 2):
        occ2 |= np.roll(occ, s, 0) | np.roll(occ, -s, 0) | np.roll(occ, s, 1) | np.roll(occ, -s, 1)
    rng = random.Random(3)
    stars = []
    for _ in range(150):
        x, y = rng.randrange(GW), rng.randrange(0, 80)
        if occ2[y, x] or (y < 10 and x < 72) or (66 <= y < 80 and x < 100) or acc[y, x]:
            continue
        stars.append((x, y))
    for x, y in stars[8:]:
        F[y, x] = 0.95
    H_ = np.clip((yy - (81 + 1.6 * np.sin(xx * 0.07) + np.sin(xx * 0.19))) / 6, 0, 1) * 0.6
    F = np.maximum(F, np.where(yy >= 79, H_, 0))

    def pts(lst):
        return "".join(f"M{x} {y}h1v1h-1z" for x, y in lst)
    tw = (f'<g transform="scale(5)" shape-rendering="crispEdges" fill="{K3}">'
          f'<path class="tw1" d="{pts(stars[:4])}"/><path class="tw2" d="{pts(stars[4:8])}"/></g>')

    body = (cells(F, acc) + tw +
            f'<rect class="sc" width="1000" height="70" fill="url(#sg)"/>'
            f'<defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{K3}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{K3}" stop-opacity=".09"/>'
            f'<stop offset="1" stop-color="{K3}" stop-opacity="0"/></linearGradient></defs>'
            f'<text x="30" y="38" font-size="15" fill="{SOFT}">om@nagpur ~ % <tspan fill="{K3}">whoami</tspan>'
            f'<tspan fill="{AMBER}">&#9608;</tspan></text>'
            f'<rect class="cv" x="30" y="20" width="360" height="26" fill="{BG}"/>'
            f'<text x="30" y="342" font-size="21" font-weight="700" fill="{K3}">agentic ai engineer</text>'
            f'<text x="30" y="369" font-size="13" fill="{SOFT}">langgraph // hybrid rag // agent memory // evals</text>'
            f'<text x="30" y="392" font-size="12" fill="{K2}">iiit nagpur &#8217;27   /   ai intern @ isf   /   nagpur, india</text>')
    save("hero.svg", doc(1000, 440, "Om Nawale, agentic AI engineer",
                         "A dithered ringed planet beside the name Om Nawale, with a typed terminal prompt.",
                         body, frame=True))

# ------------------------------------------------------------------ stats + divider
def stats():
    GW, GH = 200, 30
    yy, xx = np.mgrid[0:GH, 0:GW]
    F = np.zeros((GH, GW))
    items = [("125", "offline eval tests", "8 hand-labeled ideas, Sage AI"),
             ("8", "stage LangGraph pipeline", "FastAPI + SSE streaming"),
             ("~1s", "repeat-run latency", "content-hashed cache"),
             ("1.00", "faithfulness on Metis", "4-question golden set")]
    body = []
    for i, (n, l1, l2) in enumerate(items):
        x0 = 4 + 50 * i
        for x in range(x0, x0 + 42):
            u = (x - x0) / 42
            F[24:27, x] = np.clip(1 - u * 0.85 + 0.1 * np.sin(x * 0.6), 0, 1)
        X = 20 + 250 * i
        body.append(f'<text x="{X}" y="62" font-size="48" font-weight="700" fill="{K3}">{n}</text>'
                    f'<text x="{X}" y="88" font-size="13" fill="{SOFT}">{esc(l1)}</text>'
                    f'<text x="{X}" y="106" font-size="12" fill="{K2}">{esc(l2)}</text>')
    save("stats.svg", doc(1000, 150, "Numbers from my work",
                          "125 offline eval tests, an 8-stage LangGraph pipeline, about 1 second cached repeat runs, 1.00 faithfulness on a 4-question Metis golden set.",
                          cells(F) + "".join(body)))

def divider():
    GW, GH = 200, 5
    yy, xx = np.mgrid[0:GH, 0:GW]
    c = 2 + 1.4 * np.sin(xx * 0.07)
    taper = np.clip(np.minimum(xx, GW - 1 - xx) / 40, 0, 1)
    F = np.exp(-((yy + 0.5 - c) ** 2) / 1.1) * (0.55 + 0.45 * np.sin(xx * 0.03 + 1)) * taper
    save("divider.svg", doc(1000, 25, "divider", "A dithered wave used as a section divider.", cells(F)))

if __name__ == "__main__":
    hero()
    stats()
    divider()
    for p in PROJECTS:
        card(p)
