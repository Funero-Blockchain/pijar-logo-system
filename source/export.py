#!/usr/bin/env python3
"""Export PNGs, favicon, comparison sheet and usage note from svg/ into out/.
Run after gen.py. Uses librsvg (render.py) and Pillow."""
import os
import re
import subprocess
from PIL import Image, ImageDraw, ImageFont

SVG, OUT = "svg", "out"
os.makedirs(f"{OUT}/png", exist_ok=True)
os.makedirs(f"{OUT}/sheets", exist_ok=True)
VARS = ["full-color", "reversed", "single-color", "single-color-white"]
NIGHT, INK, MOON = "#0E0C2B", "#17123F", "#F6F3FF"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def render(src, dst, width, bg=None):
    cmd = ["python3", "render.py", src, dst, str(width)] + ([bg] if bg else [])
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    return dst


def img(src, width):
    p = render(src, "/tmp/pj_tmp.png", width)
    return Image.open(p).convert("RGBA").copy()


def pix(src, size):
    """16 px cut rendered at 16 then scaled with nearest neighbour (crisp)."""
    base = img(src, 16)
    return base if size == 16 else base.resize((size, size), Image.NEAREST)


# ------------------------------------------------------------ PNG previews
for v in VARS:
    for kind in ("mark", "lockup"):
        for w in (512, 1024, 2048):
            render(f"{SVG}/pijar-{kind}-{v}.svg", f"{OUT}/png/pijar-{kind}-{v}-{w}.png", w)
for w in (512, 1024, 2048):
    render(f"{SVG}/pijar-token-icon.svg", f"{OUT}/png/pijar-token-icon-{w}.png", w)
for name in ("", "-reversed", "-single-color", "-single-color-white"):
    for s in (16, 32, 48):
        pix(f"{SVG}/pijar-mark-16px-cut{name}.svg", s).save(f"{OUT}/png/pijar-mark-16px-cut{name}-{s}.png")
# favicon: 16 px cut at 16, master mark at 32 and 48
ico48 = img(f"{SVG}/pijar-mark-full-color.svg", 48)
ico48.save(f"{OUT}/png/favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)],
           append_images=[pix(f"{SVG}/pijar-mark-16px-cut.svg", 16), img(f"{SVG}/pijar-mark-full-color.svg", 32)])


# ------------------------------------------------------------ comparison sheet (1:1 pixels)
def text(d, xy, s, sz=18, bold=False, fill=INK):
    d.text(xy, s, font=font(sz, bold), fill=fill)


def dashed(d, box, fill, dash=3):
    """Dashed 1 px rectangle drawn just outside box = (x1, y1, x2, y2), so it never touches the artwork."""
    x1, y1, x2, y2 = box
    for xx in range(x1, x2 + 1, dash * 2):
        d.line((xx, y1, min(xx + dash - 1, x2), y1), fill=fill)
        d.line((xx, y2, min(xx + dash - 1, x2), y2), fill=fill)
    for yy in range(y1, y2 + 1, dash * 2):
        d.line((x1, yy, x1, min(yy + dash - 1, y2)), fill=fill)
        d.line((x2, yy, x2, min(yy + dash - 1, y2)), fill=fill)


W, H = 1640, 1680
sheet = Image.new("RGBA", (W, H), "#ECEAF5")
d = ImageDraw.Draw(sheet)
text(d, (40, 30), "Pijar logo system: comparison sheet at the acceptance sizes", 30, True)
text(d, (40, 74), "Every small item below is placed at actual pixel size (no scaling). View this image at 100%. "
     "Zoom boxes repeat the same pixels (nearest neighbour): 8x at 16 px, 3x elsewhere.", 17, fill="#4A4470")
panels = [("LIGHT BACKGROUND  #FFFFFF", "#FFFFFF", INK, "full-color", "single-color", "", "-single-color"),
          ("DARK BACKGROUND  #0E0C2B", NIGHT, MOON, "reversed", "single-color-white", "-reversed", "-single-color-white")]
PW = 760
for i, (title, bg, fg, v_full, v_one, cut_full, cut_one) in enumerate(panels):
    x0, y0 = 40 + i * (PW + 40), 120
    d.rounded_rectangle((x0, y0, x0 + PW, y0 + 1520), 18, fill=bg, outline="#CFCBE3")
    text(d, (x0 + 30, y0 + 24), title, 19, True, fg)
    # lockups at 160 px wide
    text(d, (x0 + 30, y0 + 70), "Primary lockup at 160 px wide (actual size)", 18, True, fg)
    for j, v in enumerate((v_full, v_one)):
        lk = img(f"{SVG}/pijar-lockup-{v}.svg", 160)
        sheet.alpha_composite(lk, (x0 + 30 + j * 230, y0 + 110))
        dashed(d, (x0 + 29 + j * 230, y0 + 109, x0 + 30 + j * 230 + lk.width, y0 + 110 + lk.height), "#9C95C9")
        text(d, (x0 + 30 + j * 230, y0 + 110 + lk.height + 8), f"{v}, {lk.width} x {lk.height} px", 14, False, fg)
    lk160 = img(f"{SVG}/pijar-lockup-{v_full}.svg", 160)
    text(d, (x0 + 30, y0 + 210), "Dashed line = edge of the 160 x 70 px file (transparent margin included).", 13, False, "#8A84B5")
    text(d, (x0 + 30, y0 + 232), "The same 160 px lockup pixels, enlarged 3x (nearest neighbour)", 16, False, fg)
    z3 = lk160.resize((lk160.width * 3, lk160.height * 3), Image.NEAREST)
    sheet.alpha_composite(z3, (x0 + 30, y0 + 262))
    lk = img(f"{SVG}/pijar-lockup-{v_full}.svg", 320)
    text(d, (x0 + 30, y0 + 492), "Same lockup at 320 px wide (actual pixels)", 16, False, fg)
    sheet.alpha_composite(lk, (x0 + 30, y0 + 522))
    # mark at 16 px: the 16 px files first, the shrunk master last for comparison only
    yy = y0 + 680
    text(d, (x0 + 30, yy), "Standalone mark at 16 px (actual size) and 8x zoom of the same pixels", 18, True, fg)
    items = [("standalone mark, 16 px file", pix(f"{SVG}/pijar-mark-16px-cut{cut_full}.svg", 16)),
             ("16 px file, one colour", pix(f"{SVG}/pijar-mark-16px-cut{cut_one}.svg", 16)),
             ("reference: master art at 16 px\nblurs, so use the 16 px file", img(f"{SVG}/pijar-mark-{v_full}.svg", 16))]
    for j, (lab, im) in enumerate(items):
        cx = x0 + 30 + j * 240
        sheet.alpha_composite(im, (cx, yy + 44))
        text(d, (cx + 26, yy + 44), "16 px", 14, False, fg)
        z = im.resize((128, 128), Image.NEAREST)
        d.rectangle((cx - 1, yy + 75, cx + 129, yy + 205), outline="#9C95C9")
        sheet.alpha_composite(z, (cx, yy + 76))
        text(d, (cx, yy + 214), lab, 14, False, fg)
    # larger app sizes
    yy = y0 + 960
    text(d, (x0 + 30, yy), "Mark at 24, 32, 48, 64 and 128 px (actual size)", 18, True, fg)
    cx = x0 + 30
    for s in (24, 32, 48, 64, 128):
        m = img(f"{SVG}/pijar-mark-{v_full}.svg", s)
        sheet.alpha_composite(m, (cx, yy + 40 + (128 - s)))
        text(d, (cx, yy + 178), f"{s}", 14, False, fg)
        cx += s + 36
    # one-colour mark at small app sizes, plus a 3x zoom of the 32 px pixels
    yy = y0 + 1185
    text(d, (x0 + 30, yy), "One-colour mark at 24, 32, 48 and 64 px, and 32 px at 3x", 18, True, fg)
    cx = x0 + 30
    for s in (24, 32, 48, 64):
        m = img(f"{SVG}/pijar-mark-{v_one}.svg", s)
        sheet.alpha_composite(m, (cx, yy + 40 + (96 - s)))
        text(d, (cx, yy + 146), f"{s}", 14, False, fg)
        cx += s + 36
    m = img(f"{SVG}/pijar-mark-{v_one}.svg", 32)
    sheet.alpha_composite(m.resize((96, 96), Image.NEAREST), (cx + 10, yy + 40))
    d.rectangle((cx + 9, yy + 39, cx + 106, yy + 136), outline="#9C95C9")
    text(d, (cx + 10, yy + 146), "32 px, 3x", 14, False, fg)
    tok = img(f"{SVG}/pijar-token-icon.svg", 48)
    text(d, (x0 + 30, y0 + 1365), "Token / app icon disc at 48, 32 and 16 px", 18, True, fg)
    sheet.alpha_composite(tok, (x0 + 30, y0 + 1405))
    sheet.alpha_composite(img(f"{SVG}/pijar-token-icon.svg", 32), (x0 + 100, y0 + 1421))
    sheet.alpha_composite(img(f"{SVG}/pijar-token-icon.svg", 16), (x0 + 156, y0 + 1437))
    text(d, (x0 + 180, y0 + 1435), "16", 14, False, fg)
sheet.convert("RGB").save(f"{OUT}/sheets/pijar-comparison-sheet.png")

# ------------------------------------------------------------ usage note (one page)
W, H = 1600, 2540
u = Image.new("RGBA", (W, H), "#FFFFFF")
d = ImageDraw.Draw(u)
text(d, (60, 44), "Pijar logo system: usage note", 40, True)
text(d, (60, 100), "Primary lockup and standalone mark for Pijar (PJR). One construction in four colour variants.", 20, fill="#4A4470")

# 1. variants
y = 160
text(d, (60, y), "1  Variants", 26, True)
cells = [("Full colour: light backgrounds", "full-color", "#FFFFFF"), ("Reversed: dark backgrounds", "reversed", NIGHT),
         ("Single colour (Night Ink): one-ink print, light", "single-color", "#F1EFF8"), ("Single colour white: one-ink, dark or photo", "single-color-white", "#3A2F86")]
for k, (lab, v, bg) in enumerate(cells):
    cx, cy = 60 + (k % 2) * 750, y + 50 + (k // 2) * 250
    d.rounded_rectangle((cx, cy, cx + 720, cy + 200), 14, fill=bg, outline="#DDD9EE")
    lk = img(f"{SVG}/pijar-lockup-{v}.svg", 420)
    u.alpha_composite(lk, (cx + 24, cy + 18))
    mk = img(f"{SVG}/pijar-mark-{v}.svg", 150)
    u.alpha_composite(mk, (cx + 545, cy + 18))
    text(d, (cx, cy + 206), lab, 17)

# 2. colours
y = 720
text(d, (60, y), "2  Colour values", 26, True)
cols = [("Night Ink", "#17123F", "outline, wordmark, one-colour ink"), ("Spirit Indigo light", "#4A38B0", "body gradient top"),
        ("Spirit Indigo deep", "#1E1660", "body gradient bottom"), ("Wisp Violet", "#7C66EE", "wisps, small-cut accents"),
        ("Paw Violet", "#6E5AE0", "paws"), ("Lilac Rim", "#B3A3FF", "outline on dark, highlights"),
        ("Ember Orange", "#FF7A2F", "ember, glow, i-dot base"), ("Ember Gold", "#FFC85A", "ember top, ticker pill, sparkles"),
        ("Ember Core", "#FFF3C4", "flame core"), ("Spirit White", "#F6F3FF", "eyes, wordmark on dark"),
        ("Night Sky", "#0E0C2B", "dark backgrounds, token disc"), ("Cheek Blush", "#FF96B4", "cheeks, at 45% opacity"), ("Pupil Glow", "#8C2F4E", "middle of the ember-lit pupil gradient"),
        ("Ember Haze", "#8A4C9E", "glow pixels in the 16 px cut"), ("Dusk", "#2A1F6E", "token disc centre"),
        ("White", "#FFFFFF", "eye catch-lights, single colour white")]
for k, (n, hx, use) in enumerate(cols):
    cx, cy = 60 + (k % 2) * 750, y + 50 + (k // 2) * 62
    r, g, b = (int(hx[i:i + 2], 16) for i in (1, 3, 5))
    d.rounded_rectangle((cx, cy, cx + 52, cy + 48), 8, fill=hx, outline="#CFCBE3")
    text(d, (cx + 68, cy + 2), f"{n}   {hx}   RGB {r} {g} {b}", 18, True)
    text(d, (cx + 68, cy + 26), use, 15, fill="#4A4470")

# 3. clear space
y = 1274
text(d, (60, y), "3  Clear space", 26, True)
text(d, (60, y + 40), "x = one quarter of the height of the mark's square artwork box (512-unit box: x = 128 units).", 17, fill="#4A4470")
text(d, (60, y + 64), "The lockup has the same height, so its x is the same. Keep x clear on every side (sparkles sit inside the box).",
     17, fill="#4A4470")
lk = img(f"{SVG}/pijar-lockup-full-color.svg", 640)
mh = lk.height
x_unit = mh // 4
bx, by = 60 + x_unit, y + 100 + x_unit
d.rectangle((bx - x_unit, by - x_unit, bx + lk.width + x_unit, by + mh + x_unit), fill="#F4F1FF")
d.rectangle((bx, by, bx + lk.width, by + mh), fill="#FFFFFF")
u.alpha_composite(lk, (bx, by))
for (x1, y1, x2, y2) in ((bx - x_unit, by - x_unit, bx + lk.width + x_unit, by + mh + x_unit), (bx, by, bx + lk.width, by + mh)):
    for xx in range(x1, x2, 12):
        d.line((xx, y1, min(xx + 6, x2), y1), fill="#7C66EE", width=2)
        d.line((xx, y2, min(xx + 6, x2), y2), fill="#7C66EE", width=2)
    for yy in range(y1, y2, 12):
        d.line((x1, yy, x1, min(yy + 6, y2)), fill="#7C66EE", width=2)
        d.line((x2, yy, x2, min(yy + 6, y2)), fill="#7C66EE", width=2)
text(d, (bx - x_unit + 6, by - x_unit + 4), "x", 18, True, "#7C66EE")
text(d, (bx + 6, by + mh + 6), "x", 18, True, "#7C66EE")
mk = img(f"{SVG}/pijar-mark-full-color.svg", 220)
mx, my = 60 + lk.width + 2 * x_unit + 120, by
xm = 55
d.rectangle((mx - xm, my - xm, mx + 220 + xm, my + 220 + xm), fill="#F4F1FF")
d.rectangle((mx, my, mx + 220, my + 220), fill="#FFFFFF")
u.alpha_composite(mk, (mx, my))
text(d, (mx - xm, my + 220 + xm + 8), "mark box 220 px: x = 220 / 4 = 55 px", 15, fill="#4A4470")

# 4. minimum size
y = 1854
text(d, (60, y), "4  Minimum practical size", 26, True)
rows = [("Primary lockup, screen", "160 px wide (tested, see comparison sheet); below that use the mark"),
        ("PJR ticker pill", "letters about 10 px tall when the lockup is 160 px wide"),
        ("Primary lockup, print", "30 mm wide"),
        ("Mark, master artwork", "24 px and up (app icon, avatar, token list)"),
        ("Mark, 16 to 23 px", "use the 16 px cut (pixel grid) files: favicon, tab, tiny token rows"),
        ("Mark, one colour", "24 px and up, like the master; below 24 px use the one-colour 16 px cut"),
        ("Mark, print", "8 mm high; one colour below 12 mm")]
for k, (a, b) in enumerate(rows):
    text(d, (60, y + 48 + k * 36), a, 18, True)
    text(d, (420, y + 48 + k * 36), b, 18)

# 5. do / don't
y = 2160
text(d, (60, y), "5  Backgrounds and misuse", 26, True)
notes = ["Light or white backgrounds: full colour or single colour. Dark backgrounds: reversed or single colour white.",
         "Busy photos or mid-tones: use the token / app icon disc, or single colour white on a dark overlay.",
         "Do not stretch, rotate, re-letter, recolour outside this palette, add drop shadows, or move the ember out of the paws.",
         "The mark is complete when static; motion is optional and never needed to read it.",
         "Files: SVG for all digital use; transparent PNG at 512, 1024 and 2048 px; favicon.ico (16 px cut at 16 px, master mark at 32 and 48 px)."]
for k, n in enumerate(notes):
    text(d, (60, y + 48 + k * 34), "-  " + n, 18)
text(d, (60, H - 50), "Logo artwork and lettering: original, drawn in code for this brief; no fonts or stock elements. "
     "Captions on this page: DejaVu Sans (free licence).", 15, fill="#77729A")
u.convert("RGB").save(f"{OUT}/sheets/pijar-usage-note.png")
# one-page PDF, A4 width, the page image embedded losslessly (cairo, Flate) rather than as JPEG
import cairo
pw = 595.28
pdf = cairo.PDFSurface(f"{OUT}/sheets/pijar-usage-note.pdf", pw, pw * H / W)
ctx = cairo.Context(pdf)
ctx.scale(pw / W, pw / W)
ctx.set_source_surface(cairo.ImageSurface.create_from_png(f"{OUT}/sheets/pijar-usage-note.png"), 0, 0)
ctx.paint()
pdf.finish()
print("export ok")
