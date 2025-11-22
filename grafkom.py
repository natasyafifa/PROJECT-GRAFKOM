import cairo
import numpy as np

#buat surface PNG
width, height = 256, 256
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
ctx = cairo.Context(surface)

#gambar background putih
ctx.set_source_rgb(1, 1, 1)
ctx.paint()

ctx.set_source_rgb(0, 0, 0)
ctx.move_to(50, 50)
ctx.line_to(200, 200)
ctx.move_to(180, 150)
ctx.line_to(200, 50)
ctx.stroke()

#simpan ke file
surface.write_to_png("output2.png")