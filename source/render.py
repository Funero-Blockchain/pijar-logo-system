#!/usr/bin/env python3
"""render.py in.svg out.png width [bg]  -- librsvg + cairo, transparent unless bg given"""
import sys, gi
gi.require_version("Rsvg", "2.0")
from gi.repository import Rsvg
import cairo
src, dst, width = sys.argv[1], sys.argv[2], int(sys.argv[3])
bg = sys.argv[4] if len(sys.argv) > 4 else None
h = Rsvg.Handle.new_from_file(src)
dim = h.get_dimensions()
scale = width / dim.width
height = round(dim.height * scale)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
ctx = cairo.Context(surf)
if bg:
    r, g, b = (int(bg[i:i+2], 16) / 255 for i in (1, 3, 5))
    ctx.set_source_rgb(r, g, b); ctx.paint()
ctx.scale(scale, scale)
h.render_cairo(ctx)
surf.write_to_png(dst)
