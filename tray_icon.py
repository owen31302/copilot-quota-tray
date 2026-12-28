"""Render the branded status icon shared by the quota tray layouts."""
import math
from pathlib import Path

import cairo

BRAND = cairo.ImageSurface.create_from_png(str(Path(__file__).with_name("brand.png")))


def draw_quota_icon(path, percent, label):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 64, 64)
    context = cairo.Context(surface)
    center = 35
    radius = 25
    context.set_line_width(6)
    context.set_line_cap(cairo.LINE_CAP_ROUND)
    context.set_source_rgba(0.57, 0.64, 0.69, 0.67)
    context.arc(center, center, radius, 0, math.tau)
    context.stroke()

    if percent is not None and percent > 0:
        if percent <= 15:
            color = (1, 0.30, 0.31)
        elif percent <= 35:
            color = (0.98, 0.75, 0.14)
        else:
            color = (0.29, 0.87, 0.50)
        context.set_source_rgb(*color)
        start = -math.pi / 2
        context.arc(center, center, radius, start, start + math.tau * min(percent, 100) / 100)
        context.stroke()

    context.select_font_face("sans-serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    context.set_font_size(34 if len(label) <= 2 else 23)
    bounds = context.text_extents(label)
    context.save()
    context.translate(center, center + 2)
    context.scale(min(1.0, 35 / bounds.width), 1)
    context.move_to(-bounds.x_bearing - bounds.width / 2,
                    -bounds.y_bearing - bounds.height / 2)
    context.set_source_rgb(1, 1, 1)
    context.show_text(label)
    context.restore()

    context.arc(12, 12, 12, 0, math.tau)
    context.set_source_rgb(0.10, 0.14, 0.19)
    context.fill()
    context.scale(24 / BRAND.get_width(), 24 / BRAND.get_height())
    context.set_source_surface(BRAND)
    context.paint()
    surface.write_to_png(str(path))
