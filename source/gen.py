#!/usr/bin/env python3
"""Pijar logo system generator.

Every SVG in the system is written by this one script from the same shape
functions, so the full-colour, reversed, single-colour and white variants
share one construction. No fonts, no linked files, no third-party artwork:
the wordmark letters are built from filled geometric primitives.
"""
import math
import re
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "svg"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- palette
C = {
    "ink": "#17123F",        # Night Ink: outline, wordmark, one-colour ink
    "body_top": "#4A38B0",   # Spirit Indigo (light)
    "body_bot": "#1E1660",   # Spirit Indigo (deep)
    "paw": "#6E5AE0",        # Paw Violet
    "rim": "#B3A3FF",        # Lilac Rim (outline on dark backgrounds)
    "tuft": "#7C66EE",       # Wisp Violet
    "ember": "#FF7A2F",      # Ember Orange
    "gold": "#FFC85A",       # Ember Gold
    "core": "#FFF3C4",       # Ember Core
    "moon": "#F6F3FF",       # Spirit White (eyes, type on dark)
    "night": "#0E0C2B",      # Night Sky (token / app icon background)
    "dusk": "#2A1F6E",       # Dusk (token icon rim)
}


def f(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------- mark shapes (512 x 512)
BODY = ("M256,98 C348,98 404,160 404,244 C404,294 400,326 390,350 "
        # tail: two tapering smoke strands that curl upward and trail off into the puffs
        "C410,354 432,338 446,294 "
        "C454,330 442,364 420,386 "
        "C450,370 466,326 466,260 "
        "C484,334 470,400 412,428 "
        # soft rounded base
        "C380,440 340,446 300,446 C240,446 182,432 152,408 "
        "C120,382 108,320 108,244 "
        "C108,160 164,98 256,98 Z")
TUFT_L = "M200,128 C178,110 168,90 178,72 C188,56 180,44 168,34 C204,34 224,58 216,80 C212,94 222,102 246,110 Z"
TUFT_R = "M312,128 C334,110 344,90 334,72 C324,56 332,44 344,34 C308,34 288,58 296,80 C300,94 290,102 266,110 Z"
PAW_L = ('<ellipse cx="220" cy="384" rx="27" ry="20" transform="rotate(-30 220 384)"/>', )
PAW_R = ('<ellipse cx="292" cy="384" rx="27" ry="20" transform="rotate(30 292 384)"/>', )
# smoke puffs trailing off the tail tip: uneven ovals that shrink and fade
PUFF_SHAPES = [(468, 238, 9.5, 6.5, -75, 0.85), (472, 215, 6.5, 5, -82, 0.6), (474, 198, 4, 3.2, -88, 0.35)]
PUFFS = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" transform="rotate({r} {x} {y})"/>' for x, y, a, b, r, o in PUFF_SHAPES)
PUFFS_FADE = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" transform="rotate({r} {x} {y})" fill-opacity="{o}"/>' for x, y, a, b, r, o in PUFF_SHAPES)
FLAME = "M256,306 C271,324 286,338 286,356 A30,30 0 0 1 226,356 C226,338 241,324 256,306 Z"
FLAME_CORE = "M256,334 C264,343 271,351 271,362 A15,15 0 0 1 241,362 C241,351 248,343 256,334 Z"
EYES = [(208, 238), (304, 238)]
EYE_RX, EYE_RY = 41, 47
PUP_RX, PUP_RY = 29, 34


def star(cx, cy, r):
    return (f"M{f(cx)},{f(cy-r)} Q{f(cx)},{f(cy)} {f(cx+r)},{f(cy)} "
            f"Q{f(cx)},{f(cy)} {f(cx)},{f(cy+r)} Q{f(cx)},{f(cy)} {f(cx-r)},{f(cy)} "
            f"Q{f(cx)},{f(cy)} {f(cx)},{f(cy-r)} Z")


SPARKS = [(426, 132, 24), (84, 176, 15), (66, 322, 11)]


def ellipse_path(cx, cy, rx, ry):
    return (f"M{f(cx-rx)},{f(cy)} A{f(rx)},{f(ry)} 0 1 0 {f(cx+rx)},{f(cy)} "
            f"A{f(rx)},{f(ry)} 0 1 0 {f(cx-rx)},{f(cy)} Z")


def pupil_path(cx, cy):
    """One-colour pupil: a solid ink pupil, smaller than the eye hole and set low (looking down at
    the ember), so a clear ring of eye white stays open around it even at 24 px. No catch-light hole:
    at small sizes a sub-pixel hole only greys the pupil."""
    return ellipse_path(cx + 3, cy + 12, 19, 24)


MOUTH = "M244,284 Q256,295 268,284"


def mark_full(dark_bg=False, ids=True):
    """Full-colour mark. dark_bg=True swaps only the silhouette outline to Lilac Rim."""
    outline = C["rim"] if dark_bg else C["ink"]
    p = "pj-" + ("rev-" if dark_bg else "fc-")
    s = []
    s.append(f'''<defs>
  <linearGradient id="{p}body" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{C['body_top']}"/><stop offset="1" stop-color="{C['body_bot']}"/>
  </linearGradient>
  <radialGradient id="{p}under" cx="256" cy="352" r="170" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{C['ember']}" stop-opacity="0.95"/>
    <stop offset="0.45" stop-color="{C['ember']}" stop-opacity="0.28"/>
    <stop offset="1" stop-color="{C['ember']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{p}pupil" cx="0.5" cy="1" r="0.75" fx="0.5" fy="0.95">
    <stop offset="0" stop-color="{C['ember']}"/>
    <stop offset="0.45" stop-color="#8C2F4E"/>
    <stop offset="1" stop-color="{C['ink']}"/>
  </radialGradient>
  <radialGradient id="{p}halo" cx="256" cy="352" r="78" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{C['gold']}" stop-opacity="0.95"/>
    <stop offset="1" stop-color="{C['gold']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="{p}flame" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{C['gold']}"/><stop offset="1" stop-color="{C['ember']}"/>
  </linearGradient>
  <linearGradient id="{p}tuft" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{C['rim']}"/><stop offset="1" stop-color="{C['tuft']}"/>
  </linearGradient>
  <clipPath id="{p}clip"><path d="{BODY}"/></clipPath>
</defs>''')
    # 1. one continuous outline around the whole silhouette (drawn first, fills cover the inside)
    s.append(f'<g id="outline" fill="{outline}" stroke="{outline}" stroke-width="{26 if dark_bg else 20}" stroke-linejoin="round">'
             f'<path d="{TUFT_L}"/><path d="{TUFT_R}"/><path d="{BODY}"/>{PAW_L[0]}{PAW_R[0]}</g>')
    # 2. fills
    s.append(f'<g id="wisps" fill="url(#{p}tuft)"><path d="{TUFT_L}"/><path d="{TUFT_R}"/></g>')
    s.append(f'<path id="body" d="{BODY}" fill="url(#{p}body)"/>')
    s.append(f'<g id="puffs" fill="{C["rim"] if dark_bg else C["tuft"]}">{PUFFS_FADE}</g>')
    s.append(f'<g id="glow" clip-path="url(#{p}clip)">'
             f'<rect x="60" y="150" width="400" height="320" fill="url(#{p}under)"/>'
             f'<path d="M150,150 C176,124 214,112 256,112" fill="none" stroke="{C["rim"]}" stroke-opacity="0.55" stroke-width="10" stroke-linecap="round"/></g>')
    # 3. face
    face = ['<g id="face">']
    for (cx, cy) in EYES:
        face.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{EYE_RX}" ry="{EYE_RY}" fill="{C["moon"]}"/>')
        face.append(f'<ellipse cx="{cx+2}" cy="{cy+7}" rx="{PUP_RX}" ry="{PUP_RY}" fill="url(#{p}pupil)"/>')
        face.append(f'<circle cx="{cx-8}" cy="{cy-6}" r="10" fill="#FFFFFF"/>')
        face.append(f'<circle cx="{cx+13}" cy="{cy+22}" r="5.5" fill="{C["gold"]}"/>')
    face.append(f'<ellipse cx="160" cy="290" rx="19" ry="11" fill="#FF96B4" fill-opacity="0.45"/>')
    face.append(f'<ellipse cx="352" cy="290" rx="19" ry="11" fill="#FF96B4" fill-opacity="0.45"/>')
    face.append(f'<path d="{MOUTH}" fill="none" stroke="{C["ink"]}" stroke-width="8" stroke-linecap="round"/>')
    face.append('</g>')
    s.extend(face)
    # 4. ember held in the paws
    s.append(f'<g id="ember-specks">'
             f'<circle cx="216" cy="318" r="4.5" fill="{C["gold"]}" fill-opacity="0.9"/>'
             f'<circle cx="298" cy="310" r="3.5" fill="{C["gold"]}" fill-opacity="0.75"/>'
             f'<circle cx="281" cy="296" r="2.5" fill="{C["core"]}" fill-opacity="0.8"/></g>')
    s.append(f'<g id="ember"><circle cx="256" cy="352" r="78" fill="url(#{p}halo)"/>'
             f'<path d="{FLAME}" fill="url(#{p}flame)"/><path d="{FLAME_CORE}" fill="{C["core"]}"/></g>')
    s.append(f'<g id="paws" fill="{C["paw"]}">{PAW_L[0]}{PAW_R[0]}</g>')
    # 5. sparkles
    s.append(f'<g id="sparkles"><path d="{star(*SPARKS[0])}" fill="{C["gold"]}"/>'
             f'<path d="{star(*SPARKS[1])}" fill="{C["rim"]}"/><path d="{star(*SPARKS[2])}" fill="{C["gold"]}"/></g>')
    return "\n".join(s)


def mark_mono(ink, ids=True, pfx="pj-mono"):
    """One-colour mark: same silhouette; eye whites, mouth and ember are cut out so the
    background shows through (true knock-outs); the paws stay solid, set off by a thin gap."""
    s = [f'''<defs><mask id="{pfx}-m" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">
  <g fill="#fff" stroke="#fff" stroke-width="20" stroke-linejoin="round"><path d="{TUFT_L}"/><path d="{TUFT_R}"/><path d="{BODY}"/>{PAW_L[0]}{PAW_R[0]}</g>
  <g fill="#fff">{PUFFS}</g>
  <path d="M150,150 C176,124 214,112 256,112" fill="none" stroke="#000" stroke-width="9" stroke-linecap="round"/>
  <g fill="#000">''' +
         "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{EYE_RX}" ry="{EYE_RY}"/>' for cx, cy in EYES) +
         f'''</g>
  <path d="{MOUTH}" fill="none" stroke="#000" stroke-width="8" stroke-linecap="round"/>
  <path d="{FLAME}" fill="#000"/>
  <g fill="#000"><circle cx="229" cy="318" r="5.5"/><circle cx="284" cy="310" r="4.5"/></g>
  <g fill="#fff" stroke="#000" stroke-width="7" paint-order="stroke">{PAW_L[0]}{PAW_R[0]}</g>
</mask></defs>''']
    s.append(f'<rect id="silhouette" x="0" y="0" width="512" height="512" fill="{ink}" mask="url(#{pfx}-m)"/>')
    s.append(f'<g id="pupils" fill="{ink}" fill-rule="evenodd">' +
             "".join(f'<path d="{pupil_path(cx, cy)}"/>' for cx, cy in EYES) + '</g>')
    s.append(f'<g id="sparkles" fill="{ink}">' + "".join(f'<path d="{star(*sp)}"/>' for sp in SPARKS) + '</g>')
    return "\n".join(s)


# ---------------------------------------------------------------- lettering (filled primitives, no font)
W = 30.0           # stroke weight of the letters
H = W / 2


def seg(x1, y1, x2, y2, h=H):
    """Filled capsule from (x1,y1) to (x2,y2) with round ends."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L * h, dx / L * h
    return (f"M{f(x1+nx)},{f(y1+ny)} L{f(x2+nx)},{f(y2+ny)} "
            f"A{f(h)},{f(h)} 0 0 0 {f(x2-nx)},{f(y2-ny)} L{f(x1-nx)},{f(y1-ny)} "
            f"A{f(h)},{f(h)} 0 0 0 {f(x1+nx)},{f(y1+ny)} Z")


def arc(cx, cy, r, a0, a1, h=H, caps=True):
    """Filled ring sector along a centre-line circle, angles in degrees (SVG: 90 = down)."""
    ro, ri = r + h, r - h
    a0r, a1r = math.radians(a0), math.radians(a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    p = lambda rr, a: (cx + rr * math.cos(a), cy + rr * math.sin(a))
    o0, o1, i1, i0 = p(ro, a0r), p(ro, a1r), p(ri, a1r), p(ri, a0r)
    d = (f"M{f(o0[0])},{f(o0[1])} A{f(ro)},{f(ro)} 0 {large} {sweep} {f(o1[0])},{f(o1[1])} "
         f"L{f(i1[0])},{f(i1[1])} A{f(ri)},{f(ri)} 0 {large} {1-sweep} {f(i0[0])},{f(i0[1])} Z")
    out = [d]
    if caps:
        for a in (a0r, a1r):
            c = p(r, a)
            out.append(ellipse_path(c[0], c[1], h, h))
    return out


def ring(cx, cy, r, h=H):
    """Filled ring (letter bowl with an open counter): outer circle one way, inner circle the other way,
    so the counter stays open under both the nonzero and the even-odd fill rule."""
    ro, ri = r + h, r - h
    outer = (f"M{f(cx-ro)},{f(cy)} A{f(ro)},{f(ro)} 0 1 0 {f(cx+ro)},{f(cy)} "
             f"A{f(ro)},{f(ro)} 0 1 0 {f(cx-ro)},{f(cy)} Z")
    inner = (f"M{f(cx-ri)},{f(cy)} A{f(ri)},{f(ri)} 0 1 1 {f(cx+ri)},{f(cy)} "
             f"A{f(ri)},{f(ri)} 0 1 1 {f(cx-ri)},{f(cy)} Z")
    return [outer + " " + inner]


def letter_P(x):
    # stem centre x+15, cap top 15, baseline 125; bowl 15..81
    sx = x + 15
    return [seg(sx, 15, sx, 125), seg(sx, 15, sx + 40, 15, H), seg(sx, 81, sx + 40, 81, H),
            *arc(sx + 40, 48, 33, -90, 90, caps=False)], 103


def wordmark():
    """'Pijar' in custom rounded letters. Returns (paths_ink, ember_paths, width).
    Coordinates: cap top y=0, baseline y=140, descender ~y=196."""
    ink, ember = [], []
    x = 0
    pp, w = letter_P(x); ink += pp; x += w + 22
    # i: stem + ember tittle
    sx = x + 15
    ink.append(seg(sx, 57, sx, 125))
    ember.append(f"M{f(sx)},{f(-4)} C{f(sx+9)},{f(7)} {f(sx+16)},{f(15)} {f(sx+16)},{f(25)} "
                 f"A16,16 0 0 1 {f(sx-16)},{f(25)} C{f(sx-16)},{f(15)} {f(sx-9)},{f(7)} {f(sx)},{f(-4)} Z")
    x += 30 + 22
    # j: stem + hook + round tittle
    sx = x + 15
    ink.append(seg(sx, 57, sx, 150))
    ink += arc(sx - 30, 150, 30, 0, 125)
    ink.append(ellipse_path(sx, 20, 16, 16))
    x += 30 + 22
    # a: single-storey
    cx = x + 50
    ink += ring(cx, 90, 35)
    ink.append(seg(cx + 35, 57, cx + 35, 125))
    x = cx + 35 + 15 + 22
    # r
    sx = x + 15
    ink.append(seg(sx, 57, sx, 125))
    ink += arc(sx + 38, 95, 38, 180, 268)
    x = sx + 38 + 15 + 2
    return ink, ember, x


def ticker():
    """'PJR' letters for the ticker pill, same construction, returns (paths, width)."""
    out = []
    pp, w = letter_P(0); out += pp
    x = w + 26
    # J: stem on the right, hook to the left
    jx = x + 62
    out.append(seg(jx, 15, jx, 92))
    out += arc(jx - 31, 92, 31, 0, 165)
    x = jx + 15 + 26
    pp, w = letter_P(x); out += pp
    out.append(seg(x + 15 + 34, 81, x + 15 + 76, 125))
    return out, x + 15 + 76 + 15


def group(paths, fill, extra=""):
    return f'<g fill="{fill}"{extra}>' + "".join(f'<path d="{d}"/>' for d in paths) + '</g>'


# ---------------------------------------------------------------- lockup layout
WM_INK, WM_EMBER, WM_W = wordmark()
TK, TK_W = ticker()
LK_H = 512
MARK_S = 1.0                 # mark drawn at 512
WM_S = 1.38                  # wordmark scale
WM_X, WM_Y = 548, 118        # wordmark origin (cap top)
TK_S = 0.5
PILL_PAD_X, PILL_H = 26, 140 * TK_S + 30
PILL_W = TK_W * TK_S + 2 * PILL_PAD_X
PILL_X, PILL_Y = WM_X + WM_W * WM_S - PILL_W, WM_Y + 140 * WM_S + 26
LK_W = int(round(WM_X + WM_W * WM_S + 36))


def lockup_body(variant):
    """variant: full | reversed | mono | white"""
    if variant in ("full", "reversed"):
        mark = mark_full(dark_bg=(variant == "reversed"))
        wm_fill = C["ink"] if variant == "full" else C["moon"]
        ember_fill = None
        pill_fill, tk_fill = C["gold"], C["ink"]
    else:
        ink = C["ink"] if variant == "mono" else "#FFFFFF"
        mark = mark_mono(ink, pfx="pj-" + variant)
        wm_fill = ember_fill = pill_fill = ink
        tk_fill = None
    s = [f'<g id="mark">{mark}</g>']
    s.append(f'<g id="wordmark" transform="translate({WM_X},{WM_Y}) scale({WM_S})">')
    s.append(group(WM_INK, wm_fill))
    if ember_fill is None:
        s.append(f'<defs><linearGradient id="pj-wm-ember-{variant}" x1="0" y1="0" x2="0" y2="1">'
                 f'<stop offset="0" stop-color="{C["gold"]}"/><stop offset="1" stop-color="{C["ember"]}"/></linearGradient></defs>')
        s.append(group(WM_EMBER, f"url(#pj-wm-ember-{variant})"))
    else:
        s.append(group(WM_EMBER, ember_fill))
    s.append('</g>')
    pw = TK_W * TK_S + 2 * PILL_PAD_X
    tx, ty = PILL_X + PILL_PAD_X, PILL_Y + (PILL_H - 140 * TK_S) / 2
    if tk_fill is not None:
        s.append(f'<g id="ticker"><rect x="{f(PILL_X)}" y="{f(PILL_Y)}" width="{f(pw)}" height="{f(PILL_H)}" rx="{f(PILL_H/2)}" fill="{pill_fill}"/>'
                 f'<g transform="translate({f(tx)},{f(ty)}) scale({TK_S})">{group(TK, tk_fill)}</g></g>')
    else:
        mid = f"pj-tk-{variant}"
        s.append(f'<defs><mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="{LK_W}" height="{LK_H}">'
                 f'<rect x="{f(PILL_X)}" y="{f(PILL_Y)}" width="{f(pw)}" height="{f(PILL_H)}" rx="{f(PILL_H/2)}" fill="#fff"/>'
                 f'<g transform="translate({f(tx)},{f(ty)}) scale({TK_S})">{group(TK, "#000")}</g></mask></defs>'
                 f'<rect id="ticker" x="0" y="0" width="{LK_W}" height="{LK_H}" fill="{pill_fill}" mask="url(#{mid})"/>')
    return "\n".join(s)


def svg(w, h, body, title):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<title>{title}</title>\n{body}\n</svg>\n')


VARIANTS = {
    "full-color": ("full", "full colour, for light backgrounds"),
    "reversed": ("reversed", "reversed full colour, for dark backgrounds"),
    "single-color": ("mono", "single colour Night Ink, for one-ink use on light backgrounds"),
    "single-color-white": ("white", "single colour white, one-ink reversed for dark backgrounds"),
}


def mark_for(v):
    if v == "full":
        return mark_full(False)
    if v == "reversed":
        return mark_full(True)
    return mark_mono(C["ink"] if v == "mono" else "#FFFFFF", pfx="pj-" + v)


for name, (v, desc) in VARIANTS.items():
    open(f"{OUT}/pijar-mark-{name}.svg", "w").write(svg(512, 512, mark_for(v), f"Pijar mark, {desc}"))
    open(f"{OUT}/pijar-lockup-{name}.svg", "w").write(svg(LK_W, LK_H, lockup_body(v), f"Pijar primary lockup, {desc}"))

# token / app icon application: mark on a Night Sky disc
tok = (f'<defs><radialGradient id="pj-sky" cx="256" cy="200" r="300" gradientUnits="userSpaceOnUse">'
       f'<stop offset="0" stop-color="{C["dusk"]}"/><stop offset="1" stop-color="{C["night"]}"/></radialGradient></defs>'
       f'<circle cx="256" cy="256" r="256" fill="url(#pj-sky)"/><circle cx="256" cy="256" r="249" fill="none" stroke="{C["rim"]}" stroke-width="14"/>'
       f'<g transform="translate(256,262) scale(0.86) translate(-256,-256)">{mark_full(True)}</g>')
open(f"{OUT}/pijar-token-icon.svg", "w").write(svg(512, 512, tok, "Pijar token and app icon (application of the reversed mark)"))

# 16 px small-size cut, drawn on the pixel grid
PIX = [
    "..L........L....",
    "..LL......LL....",
    "...LDDDDDDL.....",
    "..DBBBBBBBBD....",
    ".DBBBBBBBBBBD...",
    "DBBWWBBBBWWBBD..",
    "DBWQPWBBWQPWBD..",
    "DBWPPWBBWPPWBD..",
    "DBBWWBBBBWWBBD.L",
    "DBBBBBBBBBBBBD..",
    "DBBBBUOOUBBBBD.D",
    "DBBBUOGGOUBBBD.D",
    "DBBVVOGGOVVBBBD.",
    ".DBBVVOOVVBBDD..",
    "..DDBBBBBBDD....",
    "....DDDDDD......",
]
PC = {"D": C["ink"], "B": C["body_top"], "L": C["tuft"], "W": C["moon"], "P": C["ink"],
      "Q": C["gold"], "G": C["gold"], "O": C["ember"], "V": C["paw"], "U": "#8A4C9E"}


def pixel_svg(colmap, title):
    """One path per colour; each horizontal run of same-colour pixels is one rectangle
    sub-path, so there are no seams between pixels at any scale."""
    runs = {}
    for y, row in enumerate(PIX):
        assert len(row) == 16, (y, row)
        x = 0
        while x < 16:
            ch = row[x]
            n = 1
            while x + n < 16 and row[x + n] == ch:
                n += 1
            col = colmap.get(ch)
            if col:
                runs.setdefault(col, []).append(f"M{x},{y}h{n}v1h-{n}z")
            x += n
    paths = [f'<path fill="{col}" d="{"".join(d)}"/>' for col, d in runs.items()]
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
            f'width="16" height="16" shape-rendering="crispEdges">\n<title>{title}</title>\n' + "\n".join(paths) + "\n</svg>\n")


open(f"{OUT}/pijar-mark-16px-cut.svg", "w").write(pixel_svg(PC, "Pijar mark, 16 px small-size cut (pixel grid)"))
# one colour, same construction as the one-colour master: eye whites and the 2x2 flame core are cut out,
# pupils (with their ember-glint pixel Q), body, wisps and paws stay ink
mono_pc = {k: (C["ink"] if k in "DBLPQVUO" else None) for k in PC}

open(f"{OUT}/pijar-mark-16px-cut-single-color.svg", "w").write(pixel_svg(mono_pc, "Pijar mark, 16 px cut, single colour"))
print("ok", OUT, "wordmark width", round(WM_W), "ticker width", round(TK_W))
rev_pc = dict(PC); rev_pc["D"] = C["rim"]
open(f"{OUT}/pijar-mark-16px-cut-reversed.svg", "w").write(pixel_svg(rev_pc, "Pijar mark, 16 px cut, reversed for dark backgrounds"))
white_pc = {k: ("#FFFFFF" if v else None) for k, v in mono_pc.items()}
open(f"{OUT}/pijar-mark-16px-cut-single-color-white.svg", "w").write(pixel_svg(white_pc, "Pijar mark, 16 px cut, single colour white"))


# ---------------------------------------------------------------- editable master source
def scoped(body, uid):
    """Prefix every id and reference so many copies can live in one document."""
    return body.replace('id="', f'id="{uid}-').replace('url(#', f'url(#{uid}-')


def layer(label, body, transform=""):
    t = f' transform="{transform}"' if transform else ""
    lid = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    return (f'<g inkscape:groupmode="layer" inkscape:label="{label}" id="layer-{lid}"{t}>\n'
            f'{body}\n</g>')


SRC_W, SRC_H = 3000, 2600
rows = [("full-color", "full", "#FFFFFF"), ("single-color", "mono", "#FFFFFF"),
        ("reversed", "reversed", C["night"]), ("single-color-white", "white", C["night"])]
parts = [f'<rect id="board-light" x="0" y="0" width="{SRC_W}" height="1150" fill="#FFFFFF"/>',
         f'<rect id="board-dark" x="0" y="1150" width="{SRC_W}" height="{SRC_H-1150}" fill="{C["night"]}"/>']
src_layers = [layer("Artboard backgrounds (hide before export)", "\n".join(parts))]
for i, (name, v, bg) in enumerate(rows):
    y = 60 + i * 575
    src_layers.append(layer(f"Mark, {name}", scoped(mark_for(v), "m-" + name), f"translate(80,{y}) scale(0.9)"))
    src_layers.append(layer(f"Primary lockup, {name}", scoped(lockup_body(v), "l-" + name), f"translate(700,{y}) scale(0.9)"))
src_layers.append(layer("Application, token and app icon", scoped(tok, "tok"), f"translate({SRC_W-560},60) scale(0.9)"))
pix = open(f"{OUT}/pijar-mark-16px-cut.svg").read()
pix_body = pix[pix.index("<path"):pix.rindex("</svg>")]
pix_rev = open(f"{OUT}/pijar-mark-16px-cut-reversed.svg").read()
pix_rev_body = pix_rev[pix_rev.index("<path"):pix_rev.rindex("</svg>")]
src_layers.append(layer("Small-size cut 16 px, full colour", f'<g shape-rendering="crispEdges">{pix_body}</g>', f"translate({SRC_W-460},640) scale(12)"))
src_layers.append(layer("Small-size cut 16 px, reversed", f'<g shape-rendering="crispEdges">{pix_rev_body}</g>', f"translate({SRC_W-460},1250) scale(12)"))
pix_m = open(f"{OUT}/pijar-mark-16px-cut-single-color.svg").read()
src_layers.append(layer("Small-size cut 16 px, single colour", f'<g shape-rendering="crispEdges">{pix_m[pix_m.index("<path"):pix_m.rindex("</svg>")]}</g>', f"translate({SRC_W-240},640) scale(12)"))
pix_w = open(f"{OUT}/pijar-mark-16px-cut-single-color-white.svg").read()
src_layers.append(layer("Small-size cut 16 px, single colour white", f'<g shape-rendering="crispEdges">{pix_w[pix_w.index("<path"):pix_w.rindex("</svg>")]}</g>', f"translate({SRC_W-240},1250) scale(12)"))
source = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
          f'viewBox="0 0 {SRC_W} {SRC_H}" width="{SRC_W}" height="{SRC_H}">\n'
          f'<title>Pijar logo system, editable master (all variants as named layers; no fonts, no linked files)</title>\n'
          + "\n".join(src_layers) + "\n</svg>\n")
open(f"{OUT}/pijar-logo-source.svg", "w").write(source)
print("source ok")
