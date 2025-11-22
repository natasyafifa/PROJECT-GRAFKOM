import pygame
import math
import random

pygame.init()

# ===========================
# WINDOW & GLOBALS
# ===========================
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Weather Fusion Edu - Animated")
clock = pygame.time.Clock()

PANEL_HEIGHT = 70
GROUND_HEIGHT = 90

# Fonts
FONT_SMALL = pygame.font.SysFont(None, 22)
FONT_MED = pygame.font.SysFont(None, 26)

# Colors
SKY_TOP = (130, 190, 255)
SKY_BOTTOM = (200, 250, 255)
GROUND_COLOR = (100, 190, 120)

# Sun settings (single, top-right)
SUN_X = WIDTH - 90
SUN_Y = 90
SUN_RADIUS = 35


# ===========================
# BACKGROUND & SUN DRAW
# ===========================
def draw_background(time_s: float):
    """Draw animated sky, static ground, and rotating sun rays."""
    # Sky gradient with subtle breathing effect
    for y in range(HEIGHT):
        t = y / HEIGHT
        pulse = (math.sin(time_s * 0.5) + 1) * 0.08  # 0..0.16
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * t + 20 * pulse)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * t + 15 * pulse)
        b = SKY_TOP[2]
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

    # Static ground (no animation)
    ground_y = HEIGHT - GROUND_HEIGHT
    pygame.draw.rect(screen, GROUND_COLOR, (0, ground_y, WIDTH, GROUND_HEIGHT))

    # Sun with rotating rays at fixed position (top-right)
    sun_pos = (SUN_X, SUN_Y)
    pygame.draw.circle(screen, (255, 235, 150), sun_pos, SUN_RADIUS)

    ray_count = 12
    ray_length = 60
    for i in range(ray_count):
        angle = i * (2 * math.pi / ray_count) + time_s * 0.4
        x1 = sun_pos[0] + math.cos(angle) * (SUN_RADIUS + 5)
        y1 = sun_pos[1] + math.sin(angle) * (SUN_RADIUS + 5)
        x2 = sun_pos[0] + math.cos(angle) * (SUN_RADIUS + ray_length)
        y2 = sun_pos[1] + math.sin(angle) * (SUN_RADIUS + ray_length)
        pygame.draw.aaline(screen, (255, 240, 200), (x1, y1), (x2, y2))

    # UI panel
    pygame.draw.rect(screen, (245, 245, 245), (0, 0, WIDTH, PANEL_HEIGHT))
    pygame.draw.line(screen, (200, 200, 200), (0, PANEL_HEIGHT), (WIDTH, PANEL_HEIGHT), 2)


# ===========================
# BUTTON CLASS
# ===========================
class Button:
    def __init__(self, x, y, w, h, text, weather_type):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.weather_type = weather_type

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.rect.collidepoint(mouse_pos)

        base_color = (230, 230, 230)
        hover_color = (210, 210, 210)
        border_color = (80, 80, 80)

        pygame.draw.rect(surface, hover_color if is_hover else base_color, self.rect, border_radius=10)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=10)

        txt_surf = FONT_SMALL.render(self.text, True, (0, 0, 0))
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, mx, my):
        return self.rect.collidepoint(mx, my)


# ===========================
# SUN OBJECT (INTERACTIVE BUT NOT REMOVED)
# ===========================
class SunObject:
    def __init__(self, x, y, radius):
        self.x = float(x)
        self.y = float(y)
        self.radius = float(radius)
        self.type = "sun"

    def is_clicked(self, mx, my):
        return (mx - self.x) ** 2 + (my - self.y) ** 2 <= self.radius ** 2


sun_obj = SunObject(SUN_X, SUN_Y, SUN_RADIUS)


# ===========================
# WEATHER OBJECT CLASS
# ===========================
class WeatherObject:
    def __init__(self, x, y, wtype):
        self.x = float(x)
        self.y = float(y)        # current draw center
        self.base_y = float(y)   # rest position for bobbing
        self.type = wtype        # "cloud", "cloudy", "rain", "storm", "rainbow"
        self.size = 60

        # Animation state
        self.t = random.uniform(0, 10)  # phase for bobbing
        self.vx = random.uniform(-15, 15) if wtype in ("cloud", "cloudy", "rain", "storm") else 0.0

        # Rain particle data
        self.raindrops = []
        if wtype in ("rain", "storm"):
            self._init_raindrops()

        # Lightning flash timer
        self.flash_timer = 0.0

        # Rainbow fade-in alpha
        self.alpha = 0 if wtype == "rainbow" else 255

    # ---------- helpers ----------
    def _init_raindrops(self):
        ground_y = HEIGHT - GROUND_HEIGHT
        for _ in range(30):
            rx = random.uniform(self.x - 25, self.x + 25)
            ry = random.uniform(self.y + 5, ground_y)
            speed = random.uniform(180, 260)
            self.raindrops.append([rx, ry, speed])

    # ---------- update ----------
    def update(self, dt: float):
        self.t += dt

        # bobbing
        bob = math.sin(self.t * 1.2) * 4
        self.y = self.base_y + bob

        # gentle horizontal drift
        self.x += self.vx * dt
        if self.x < -80:
            self.x = WIDTH + 80
        elif self.x > WIDTH + 80:
            self.x = -80

        # update rain particles
        if self.type in ("rain", "storm"):
            self._update_rain(dt)

        # storm lightning flashing
        if self.type == "storm":
            self._update_lightning(dt)

        # rainbow fade-in
        if self.type == "rainbow" and self.alpha < 255:
            self.alpha = min(255, self.alpha + dt * 255)  # fade in ~1s

    # ---------- rain update ----------
    def _update_rain(self, dt: float):
        ground_y = HEIGHT - GROUND_HEIGHT
        for drop in self.raindrops:
            drop[1] += drop[2] * dt
            if drop[1] > ground_y:
                drop[0] = random.uniform(self.x - 25, self.x + 25)
                drop[1] = random.uniform(self.y + 5, self.y + 25)
                drop[2] = random.uniform(180, 260)

    # ---------- lightning update ----------
    def _update_lightning(self, dt: float):
        self.flash_timer -= dt
        if self.flash_timer < 0 and random.random() < 0.02:
            self.flash_timer = random.uniform(0.08, 0.18)

    # ---------- draw ----------
    def draw(self):
        if self.type == "cloud":
            self.draw_cloud((255, 255, 255))
        elif self.type == "cloudy":
            self.draw_cloud((200, 200, 205))
        elif self.type == "rain":
            self.draw_cloud((205, 205, 230))
            self.draw_rain()
        elif self.type == "storm":
            self.draw_cloud((100, 100, 120))
            self.draw_rain()
            self.draw_lightning()
        elif self.type == "rainbow":
            self.draw_rainbow()

    # ---------- drawing helpers ----------
    def draw_cloud(self, color):
        # multi-circle soft cloud
        for i in range(3):
            offset = (-20 + i * 20)
            pygame.draw.circle(screen, color, (int(self.x + offset), int(self.y)), 24)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y - 15)), 28)
        edge_color = (220, 220, 230)
        pygame.draw.aaline(screen, edge_color, (self.x - 40, self.y + 10), (self.x + 40, self.y + 10))

    def draw_rain(self):
        for rx, ry, _ in self.raindrops:
            pygame.draw.aaline(screen, (130, 150, 255), (rx, ry - 8), (rx, ry))

    def draw_lightning(self):
        if self.flash_timer <= 0:
            return
        top_x = self.x
        top_y = self.y + 20
        points = [
            (top_x, top_y),
            (top_x + 8, top_y + 20),
            (top_x - 6, top_y + 40),
            (top_x + 10, top_y + 60),
            (top_x - 4, top_y + 80),
        ]
        pygame.draw.aalines(screen, (255, 255, 180), False, points, 2)

    def draw_rainbow(self):
        # thin, smooth, realistic rainbow
        colors = [
            (255, 0, 0),
            (255, 127, 0),
            (255, 255, 0),
            (0, 255, 0),
            (0, 0, 255),
            (75, 0, 130),
            (148, 0, 211),
        ]

        radius_outer = 150
        thickness = 4

        surf_w = radius_outer * 2 + 4
        surf_h = radius_outer + 4
        rainbow_surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        for i, color in enumerate(colors):
            radius = radius_outer - i * (thickness + 2)
            rect = pygame.Rect(
                surf_w // 2 - radius,
                surf_h - radius * 1.1,
                radius * 2,
                radius * 1.2,
            )
            col = (*color, self.alpha)
            pygame.draw.arc(rainbow_surf, col, rect, 0, math.pi, thickness)

        screen.blit(rainbow_surf, (self.x - surf_w // 2, self.y - surf_h + 10))

    # ---------- interaction ----------
    def is_clicked(self, mx, my):
        return (mx - self.x) ** 2 + (my - self.y) ** 2 < (self.size // 2) ** 2


# ===========================
# FUSION RULES
# ===========================
fusion_rules = {
    ("cloud", "cloud"): "cloudy",   # awan putih + awan putih = mendung
    ("cloudy", "cloudy"): "rain",  # mendung + mendung = hujan
    ("rain", "rain"): "storm",     # hujan + hujan = petir
    ("rain", "sun"): "rainbow",    # hujan + matahari = pelangi
    ("cloud", "sun"): "rainbow",   # awan putih + matahari = pelangi
}


def fuse(a, b):
    key1 = (a.type, b.type)
    key2 = (b.type, a.type)
    if key1 in fusion_rules:
        return fusion_rules[key1]
    if key2 in fusion_rules:
        return fusion_rules[key2]
    return None


# ===========================
# INITIAL OBJECTS & BUTTONS
# ===========================
objects = [
    WeatherObject(260, 320, "cloud"),
    WeatherObject(420, 320, "cloud"),
    # tidak ada objek sun di sini; hanya sun di pojok kanan atas
]

selected = None

buttons = []
button_labels = [
    ("+ Awan Putih", "cloud"),
    ("+ Mendung", "cloudy"),
    ("+ Hujan", "rain"),
    # tidak ada tombol matahari agar hanya ada satu sun
]
btn_w, btn_h = 150, 35
margin_x = 20
gap_x = 10
start_x = margin_x
start_y = (PANEL_HEIGHT - btn_h) // 2

for text, wtype in button_labels:
    buttons.append(Button(start_x, start_y, btn_w, btn_h, text, wtype))
    start_x += btn_w + gap_x


def spawn_weather_object(wtype):
    # spawn di area main (di bawah panel, di atas tanah)
    min_y = PANEL_HEIGHT + 90
    max_y = HEIGHT - GROUND_HEIGHT - 80
    x = random.randint(80, WIDTH - 80)
    y = random.randint(min_y, max_y)
    objects.append(WeatherObject(x, y, wtype))


# ===========================
# MAIN LOOP STATE (DRAG & DROP)
# ===========================
running = True
time_s = 0.0

mouse_down_obj = None      # objek yang diklik saat mouse down (bisa sun atau cuaca)
dragging_obj = None        # objek yang sedang di-drag (hanya cuaca)
drag_offset_x = 0.0
drag_offset_y = 0.0
mouse_down_pos = (0, 0)
mouse_down_time = 0.0


# ===========================
# MAIN LOOP
# ===========================
while running:
    dt_ms = clock.tick(60)
    dt = dt_ms / 1000.0
    time_s += dt

    screen.fill((0, 0, 0))
    draw_background(time_s)

    # ---------- EVENT HANDLING ----------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Mouse button down
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = pygame.mouse.get_pos()

            # cek klik button UI
            button_clicked = False
            for btn in buttons:
                if btn.is_clicked(mx, my):
                    spawn_weather_object(btn.weather_type)
                    button_clicked = True
                    break

            if button_clicked:
                mouse_down_obj = None
                dragging_obj = None
                continue

            # cek klik objek cuaca dari atas (terakhir digambar)
            clicked_obj = None
            for obj in reversed(objects):
                if obj.is_clicked(mx, my):
                    clicked_obj = obj
                    break

            # jika tidak klik objek cuaca, cek klik matahari
            if clicked_obj is None and sun_obj.is_clicked(mx, my):
                clicked_obj = sun_obj

            mouse_down_obj = clicked_obj
            mouse_down_pos = (mx, my)
            mouse_down_time = time_s

            # mulai drag hanya kalau objek cuaca (bukan matahari)
            if isinstance(clicked_obj, WeatherObject):
                dragging_obj = clicked_obj
                drag_offset_x = dragging_obj.x - mx
                drag_offset_y = dragging_obj.y - my
            else:
                dragging_obj = None

        # Mouse move -> drag
        if event.type == pygame.MOUSEMOTION:
            if dragging_obj is not None and pygame.mouse.get_pressed()[0]:
                mx, my = event.pos
                dragging_obj.x = mx + drag_offset_x
                dragging_obj.y = my + drag_offset_y
                dragging_obj.base_y = dragging_obj.y  # supaya bobbing relatif ke posisi baru

                # batasi gerakan supaya tidak masuk panel atau ke bawah tanah
                min_y = PANEL_HEIGHT + 40
                max_y = HEIGHT - GROUND_HEIGHT - 40
                min_x = 40
                max_x = WIDTH - 40

                dragging_obj.y = max(min_y, min(max_y, dragging_obj.y))
                dragging_obj.base_y = dragging_obj.y
                dragging_obj.x = max(min_x, min(max_x, dragging_obj.x))

        # Mouse up -> cek apakah ini klik (bukan cuma drag)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            mx, my = pygame.mouse.get_pos()

            if mouse_down_obj is not None:
                dx = mx - mouse_down_pos[0]
                dy = my - mouse_down_pos[1]
                dist_sq = dx * dx + dy * dy
                duration = time_s - mouse_down_time

                # threshold: gerakan kecil & cepat = dianggap klik
                if dist_sq < 25 and duration < 0.3:
                    clicked_obj = mouse_down_obj

                    if clicked_obj is not None:
                        if selected is None:
                            selected = clicked_obj
                        else:
                            if selected is clicked_obj:
                                selected = None
                            else:
                                result_type = fuse(selected, clicked_obj)
                                if result_type:
                                    new_x = (selected.x + clicked_obj.x) / 2
                                    new_y = (selected.y + clicked_obj.y) / 2
                                    objects.append(WeatherObject(new_x, new_y, result_type))

                                    # hapus objek yang bukan matahari
                                    if isinstance(selected, WeatherObject) and selected in objects:
                                        objects.remove(selected)
                                    if isinstance(clicked_obj, WeatherObject) and clicked_obj in objects:
                                        objects.remove(clicked_obj)

                                selected = None

            # reset drag state
            mouse_down_obj = None
            dragging_obj = None

    # ---------- UPDATE & DRAW OBJECTS ----------
    for obj in objects:
        obj.update(dt)
        obj.draw()

        # highlight jika selected
        if obj is selected:
            pygame.draw.circle(
                screen,
                (255, 255, 0),
                (int(obj.x), int(obj.y)),
                obj.size // 2 + 10,
                2,
            )

    # highlight matahari jika sedang selected
    if selected is sun_obj:
        pygame.draw.circle(
            screen,
            (255, 255, 0),
            (int(sun_obj.x), int(sun_obj.y)),
            int(sun_obj.radius) + 10,
            2,
        )

    # ---------- DRAW UI ----------
    for btn in buttons:
        btn.draw(screen)

    info_text = "Klik tombol untuk menambah cuaca. Drag & drop untuk memindah. Klik 2 objek untuk digabung."
    info_surf = FONT_SMALL.render(info_text, True, (30, 30, 30))
    screen.blit(info_surf, (20, HEIGHT - 30))

    pygame.display.flip()

pygame.quit()
