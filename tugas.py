import cairo
import math
import random

WIDTH, HEIGHT = 400, 300

surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
ctx = cairo.Context(surface)

# Langit
ctx.set_source_rgb(0.8, 0.9, 1.0)  # biru muda
ctx.paint()

# Tanah
brown_gradient = cairo.LinearGradient(0, 230, 0, HEIGHT)
brown_gradient.add_color_stop_rgb(0, 0.55, 0.35, 0.2)  
brown_gradient.add_color_stop_rgb(1, 0.75, 0.55, 0.35) 
ctx.rectangle(0, 230, WIDTH, HEIGHT - 230)
ctx.set_source(brown_gradient)
ctx.fill()

# Dinding
ctx.set_source_rgb(0.95, 0.85, 0.6)
ctx.rectangle(120, 130, 160, 120)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.set_line_width(2)
ctx.stroke()

# Atap
ctx.move_to(100, 130)
ctx.line_to(200, 70)
ctx.line_to(300, 130)
ctx.close_path()
ctx.set_source_rgb(0.6, 0.3, 0.1)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()

# Cerobong
ctx.rectangle(230, 80, 20, 40)
ctx.set_source_rgb(0.5, 0.2, 0.1)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()

# Pintu
ctx.rectangle(180, 190, 40, 60)
ctx.set_source_rgb(0.7, 0.4, 0.2)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()

# Gagang pintu
ctx.arc(215, 220, 3, 0, 2 * math.pi)
ctx.set_source_rgb(0, 0, 0)
ctx.fill()

# Jendela kiri
ctx.rectangle(130, 150, 40, 40)
ctx.set_source_rgb(0.7, 0.9, 1.0)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()
ctx.move_to(150, 150)
ctx.line_to(150, 190)
ctx.move_to(130, 170)
ctx.line_to(170, 170)
ctx.stroke()

# Jendela kanan
ctx.rectangle(230, 150, 40, 40)
ctx.set_source_rgb(0.7, 0.9, 1.0)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()
ctx.move_to(250, 150)
ctx.line_to(250, 190)
ctx.move_to(230, 170)
ctx.line_to(270, 170)
ctx.stroke()

# matahari
ctx.arc(320, 60, 20, 0, 2 * math.pi)
ctx.set_source_rgb(1, 0.9, 0.3)
ctx.fill_preserve()
ctx.set_source_rgb(0, 0, 0)
ctx.stroke()


# semak semak
def draw_realistic_bush(ctx, x, y, scale=1.0):
    # Daun tumpuk acak
    for i in range(40):
        dx = random.uniform(-25, 25) * scale
        dy = random.uniform(-10, 10) * scale
        radius = random.uniform(5, 10) * scale
        g = random.uniform(0.45, 0.7)
        ctx.set_source_rgb(0.1, g, 0.1)
        ctx.arc(x + dx, y + dy, radius, 0, 2 * math.pi)
        ctx.fill()
    # Highlight daun atas
    for i in range(15):
        dx = random.uniform(-20, 20) * scale
        dy = random.uniform(-8, 8) * scale
        radius = random.uniform(3, 6) * scale
        ctx.set_source_rgb(0.6, 0.9, 0.5)
        ctx.arc(x + dx, y + dy, radius, 0, 2 * math.pi)
        ctx.fill()

# Semak kiri dan kanan rumah
draw_realistic_bush(ctx, 85, 245, 1.1)
draw_realistic_bush(ctx, 315, 245, 1.1)

# Simpan hasil
surface.write_to_png("rumah_tanah_semak.png")
print("✅ Gambar rumah dengan tanah coklat dan semak realistis berhasil dibuat: rumah_tanah_semak.png")
