import pygame
import math
import random

pygame.init()

# ===========================
# WINDOW & GLOBALS
# ===========================
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Weather Fusion Edu")
clock = pygame.time.Clock()

PANEL_HEIGHT = 70
GROUND_HEIGHT = 90

# Fonts
FONT_SMALL = pygame.font.SysFont(None, 22)
FONT_MED = pygame.font.SysFont(None, 26)

# Sun settings (DITURUNKAN AGAR TIDAK KETUTUP PANEL MISI)
SUN_X = WIDTH - 90
SUN_Y = 190      # lebih rendah dari panel misi
SUN_RADIUS = 35

# Tombol "back"
BACK_PLAY_RECT   = pygame.Rect(18, 16, 90, 36)  # back saat bermain (panel kiri)
FINISH_BACK_RECT = pygame.Rect(0, 0, 160, 45)   # back di layar selesai
FINISH_BACK_RECT.center = (WIDTH // 2, HEIGHT - 60)

# ===========================
# LOAD ASSETS
# ===========================
BG_MENU   = pygame.transform.scale(pygame.image.load("bg_menu.png").convert(),   (WIDTH, HEIGHT))
BG_RULES  = pygame.transform.scale(pygame.image.load("bg_rules.png").convert(),  (WIDTH, HEIGHT))
BG_PLAY   = pygame.transform.scale(pygame.image.load("bg_play.png").convert(),   (WIDTH, HEIGHT))
BG_FINISH = pygame.transform.scale(pygame.image.load("bg_finish.png").convert(), (WIDTH, HEIGHT))

BTN_MULAI_IMG = pygame.transform.scale(pygame.image.load("btn_mulai.png").convert_alpha(), (300, 120))
BTN_RULES_IMG = pygame.transform.scale(pygame.image.load("btn_rules.png").convert_alpha(), (300, 120))

btn_mulai_rect = BTN_MULAI_IMG.get_rect(center=(WIDTH // 2, HEIGHT // 2))
btn_rules_rect = BTN_RULES_IMG.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 80))

# ===========================
# MISI (10 LEVEL)
# ===========================
TYPE_LABEL = {
    "cloud": "Awan Putih",
    "cloudy": "Mendung",
    "rain": "Hujan",
    "storm": "Petir",
    "rainbow": "Pelangi",
}

MISSIONS = [
    {"title": "Misi 1",  "desc": "Buat 1 awan mendung.",                 "target": {"cloudy": 1}},
    {"title": "Misi 2",  "desc": "Buat 1 awan hujan.",                   "target": {"rain": 1}},
    {"title": "Misi 3",  "desc": "Buat 1 awan petir.",                   "target": {"storm": 1}},
    {"title": "Misi 4",  "desc": "Buat 1 pelangi.",                      "target": {"rainbow": 1}},
    {"title": "Misi 5",  "desc": "Buat 1 pelangi dan 1 petir.",          "target": {"rainbow": 1, "storm": 1}},
    {"title": "Misi 6",  "desc": "Buat 2 awan hujan.",                   "target": {"rain": 2}},
    {"title": "Misi 7",  "desc": "Buat 2 pelangi.",                      "target": {"rainbow": 2}},
    {"title": "Misi 8",  "desc": "Buat 2 petir.",                        "target": {"storm": 2}},
    {"title": "Misi 9",  "desc": "Buat 3 awan hujan.",                   "target": {"rain": 3}},
    {"title": "Misi 10", "desc": "Buat 3 pelangi.",                      "target": {"rainbow": 3}},
]

current_mission_index = 0
resume_mission_index = 0         # menyimpan misi terakhir saat kembali ke menu (di 1x run)
mission_cleared = False
mission_clear_timer = 0.0

# ===========================
# GAME STATES
# ===========================
STATE_MENU     = "menu"
STATE_RULES    = "rules"
STATE_PLAYING  = "playing"
STATE_FINISHED = "finished"
game_state = STATE_MENU

# ===========================
# BUTTON KECIL DI DALAM GAME (HANYA "Awan Putih")
# ===========================
class Button:
    def __init__(self, x, y, w, h, text, weather_type):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.weather_type = weather_type

    def draw_icon(self, surface):
        cx = self.rect.left + 22
        cy = self.rect.centery
        # ikon awan putih
        pygame.draw.circle(surface, (255, 255, 255), (cx - 6, cy), 7)
        pygame.draw.circle(surface, (255, 255, 255), (cx + 4, cy), 7)
        pygame.draw.circle(surface, (255, 255, 255), (cx - 1, cy - 6), 8)

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.rect.collidepoint(mouse_pos)

        base_top = (235, 235, 235)
        base_bot = (220, 220, 220)
        if is_hover:
            base_top = (245, 245, 245)
            base_bot = (230, 230, 230)

        shadow_rect = self.rect.copy()
        shadow_rect.move_ip(0, 3)
        pygame.draw.rect(surface, (200, 200, 200), shadow_rect, border_radius=10)
        pygame.draw.rect(surface, base_bot, self.rect, border_radius=10)
        inner = self.rect.inflate(-2, -2)
        pygame.draw.rect(surface, base_top, inner, border_radius=9)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1, border_radius=10)

        self.draw_icon(surface)

        txt_surf = FONT_SMALL.render(self.text, True, (0, 0, 0))
        surface.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))

    def is_clicked(self, mx, my):
        return self.rect.collidepoint(mx, my)

# ===========================
# SUN OBJECT (interactable, tidak pernah hilang)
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
# WEATHER OBJECT
# ===========================
class WeatherObject:
    def __init__(self, x, y, wtype):
        self.x = float(x)
        self.y = float(y)
        self.base_y = float(y)
        self.type = wtype        # "cloud", "cloudy", "rain", "storm", "rainbow"
        self.size = 60

        self.t = random.uniform(0, 10)
        self.vx = random.uniform(-15, 15) if wtype in ("cloud", "cloudy", "rain", "storm") else 0.0

        self.raindrops = []
        if wtype in ("rain", "storm"):
            self._init_raindrops()

        self.flash_timer = 0.0
        self.alpha = 0 if wtype == "rainbow" else 255

    def _init_raindrops(self):
        ground_y = HEIGHT - GROUND_HEIGHT
        for _ in range(30):
            rx = random.uniform(self.x - 25, self.x + 25)
            ry = random.uniform(self.y + 5, ground_y)
            speed = random.uniform(180, 260)
            self.raindrops.append([rx, ry, speed])

    def update(self, dt: float):
        self.t += dt
        bob = math.sin(self.t * 1.2) * 4
        self.y = self.base_y + bob

        self.x += self.vx * dt
        if self.x < -80:
            self.x = WIDTH + 80
        elif self.x > WIDTH + 80:
            self.x = -80

        if self.type in ("rain", "storm"):
            self._update_rain(dt)
        if self.type == "storm":
            self._update_lightning(dt)

        if self.type == "rainbow" and self.alpha < 255:
            self.alpha = min(255, self.alpha + dt * 255)

    def _update_rain(self, dt: float):
        ground_y = HEIGHT - GROUND_HEIGHT
        for drop in self.raindrops:
            drop[1] += drop[2] * dt
            if drop[1] > ground_y:
                drop[0] = random.uniform(self.x - 25, self.x + 25)
                drop[1] = random.uniform(self.y + 5, self.y + 25)
                drop[2] = random.uniform(180, 260)

    def _update_lightning(self, dt: float):
        self.flash_timer -= dt
        if self.flash_timer < 0 and random.random() < 0.02:
            self.flash_timer = random.uniform(0.08, 0.18)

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

    def draw_cloud(self, color):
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
        """
        Pelangi dibuat 'di tengah' relatif objek, tapi tidak boleh
        tertutup panel misi. Kita clamp posisi Y minimal.
        """
        colors = [
            (255, 0, 0), (255, 127, 0), (255, 255, 0),
            (0, 255, 0), (0, 0, 255), (75, 0, 130), (148, 0, 211),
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

        desired_top = int(self.y - surf_h / 2)
        MIN_RAINBOW_TOP = PANEL_HEIGHT + 80  # supaya tidak masuk area panel misi
        y_blit = max(desired_top, MIN_RAINBOW_TOP)

        screen.blit(rainbow_surf, (self.x - surf_w // 2, y_blit))

    def is_clicked(self, mx, my):
        """ <- PENTING: method ini HARUS ada di dalam class """
        r = self.size // 2
        return (mx - self.x) ** 2 + (my - self.y) ** 2 <= r * r

# ===========================
# FUSION RULES
# ===========================
fusion_rules = {
    ("cloud", "cloud"): "cloudy",
    ("cloudy", "cloudy"): "rain",
    ("rain", "rain"): "storm",
    ("rain", "sun"): "rainbow",
    ("cloud", "sun"): "rainbow",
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
# OBJECT & BUTTON SETUP
# ===========================
def reset_objects_for_new_mission():
    global objects, selected
    objects = [
        WeatherObject(WIDTH * 0.3, HEIGHT * 0.55, "cloud"),
        WeatherObject(WIDTH * 0.5, HEIGHT * 0.55, "cloud"),
    ]
    selected = None

reset_objects_for_new_mission()

# HANYA 1 TOMBOL: AWAN PUTIH
buttons = []
btn_w, btn_h = 160, 38
start_x = (WIDTH - btn_w) // 2
start_y = (PANEL_HEIGHT - btn_h) // 2
buttons.append(Button(start_x, start_y, btn_w, btn_h, "Awan Putih", "cloud"))

selected = None

# drag state
mouse_down_obj = None
dragging_obj = None
drag_offset_x = 0.0
drag_offset_y = 0.0
mouse_down_pos = (0, 0)
mouse_down_time = 0.0

time_s = 0.0
running = True

def count_types():
    counts = {}
    for obj in objects:
        counts[obj.type] = counts.get(obj.type, 0) + 1
    return counts

# ===========================
# MAIN LOOP
# ===========================
while running:
    dt_ms = clock.tick(60)
    dt = dt_ms / 1000.0
    time_s += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ===== MENU EVENTS =====
        if game_state == STATE_MENU:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                if btn_mulai_rect.collidepoint(mx, my):
                    # lanjut dari misi terakhir yang tersimpan dalam sesi run
                    current_mission_index = min(resume_mission_index, len(MISSIONS) - 1)
                    mission_cleared = False
                    reset_objects_for_new_mission()
                    game_state = STATE_PLAYING
                elif btn_rules_rect.collidepoint(mx, my):
                    game_state = STATE_RULES

        # ===== RULES EVENTS =====
        elif game_state == STATE_RULES:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                back_surf = FONT_MED.render("back", True, (0, 0, 0))
                back_rect = back_surf.get_rect(center=(WIDTH // 2, HEIGHT - 50))
                bg = back_rect.inflate(20, 10)
                if bg.collidepoint(mx, my):
                    game_state = STATE_MENU

        # ===== FINISHED EVENTS =====
        elif game_state == STATE_FINISHED:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                if FINISH_BACK_RECT.collidepoint(mx, my):
                    resume_mission_index = len(MISSIONS) - 1  # sudah mentok
                    game_state = STATE_MENU
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # ===== PLAYING EVENTS =====
        elif game_state == STATE_PLAYING:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()

                # tombol back di panel kiri
                if BACK_PLAY_RECT.collidepoint(mx, my):
                    resume_mission_index = current_mission_index
                    game_state = STATE_MENU
                    continue

                # tombol spawn: hanya awan putih
                button_clicked = False
                for btn in buttons:
                    if btn.is_clicked(mx, my):
                        min_y = PANEL_HEIGHT + 90
                        max_y = HEIGHT - GROUND_HEIGHT - 80
                        x = random.randint(80, WIDTH - 80)
                        y = random.randint(min_y, max_y)
                        objects.append(WeatherObject(x, y, btn.weather_type))
                        button_clicked = True
                        break

                if button_clicked:
                    mouse_down_obj = None
                    dragging_obj = None
                    continue

                # klik objek cuaca
                clicked_obj = None
                for obj in reversed(objects):
                    if obj.is_clicked(mx, my):  # aman karena semua entries WeatherObject
                        clicked_obj = obj
                        break

                if clicked_obj is None and sun_obj.is_clicked(mx, my):
                    clicked_obj = sun_obj

                mouse_down_obj = clicked_obj
                mouse_down_pos = (mx, my)
                mouse_down_time = time_s

                if isinstance(clicked_obj, WeatherObject):
                    dragging_obj = clicked_obj
                    drag_offset_x = dragging_obj.x - mx
                    drag_offset_y = dragging_obj.y - my
                else:
                    dragging_obj = None

            if event.type == pygame.MOUSEMOTION:
                if dragging_obj is not None and pygame.mouse.get_pressed()[0]:
                    mx, my = event.pos
                    dragging_obj.x = mx + drag_offset_x
                    dragging_obj.y = my + drag_offset_y
                    dragging_obj.base_y = dragging_obj.y

                    # batas drag
                    min_y = PANEL_HEIGHT + 50
                    max_y = HEIGHT - GROUND_HEIGHT - 40
                    min_x = 40
                    max_x = WIDTH - 40

                    dragging_obj.y = max(min_y, min(max_y, dragging_obj.y))
                    dragging_obj.base_y = dragging_obj.y
                    dragging_obj.x = max(min_x, min(max_x, dragging_obj.x))

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                if mouse_down_obj is not None:
                    dx = mx - mouse_down_pos[0]
                    dy = my - mouse_down_pos[1]
                    dist_sq = dx * dx + dy * dy
                    duration = time_s - mouse_down_time

                    # click (bukan drag)
                    if dist_sq < 25 and duration < 0.3:
                        clicked_obj = mouse_down_obj
                        if clicked_obj is not None:
                            if selected is None:
                                selected = clicked_obj
                            else:
                                if selected is clicked_obj:
                                    selected = None
                                else:
                                    # fusion
                                    result_type = fuse(selected, clicked_obj)
                                    if result_type:
                                        if isinstance(selected, WeatherObject):
                                            x1, y1 = selected.x, selected.y
                                        else:  # sun
                                            x1, y1 = sun_obj.x, sun_obj.y

                                        if isinstance(clicked_obj, WeatherObject):
                                            x2, y2 = clicked_obj.x, clicked_obj.y
                                        else:  # sun
                                            x2, y2 = sun_obj.x, sun_obj.y

                                        new_x = (x1 + x2) / 2
                                        new_y = (y1 + y2) / 2
                                        objects.append(WeatherObject(new_x, new_y, result_type))

                                        # hapus hanya jika WeatherObject (sun tidak dihapus)
                                        if isinstance(selected, WeatherObject) and selected in objects:
                                            objects.remove(selected)
                                        if isinstance(clicked_obj, WeatherObject) and clicked_obj in objects:
                                            objects.remove(clicked_obj)
                                    selected = None

                mouse_down_obj = None
                dragging_obj = None

    # ================== DRAW PER STATE ==================
    if game_state == STATE_MENU:
        screen.blit(BG_MENU, (0, 0))
        screen.blit(BTN_MULAI_IMG, btn_mulai_rect)
        screen.blit(BTN_RULES_IMG, btn_rules_rect)

    elif game_state == STATE_RULES:
        screen.blit(BG_RULES, (0, 0))
        # tombol text "back"
        back_surf = FONT_MED.render("back", True, (0, 0, 0))
        back_rect = back_surf.get_rect(center=(WIDTH // 2, HEIGHT - 50))
        bg = back_rect.inflate(20, 10)
        pygame.draw.rect(screen, (255, 230, 100), bg, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), bg, 2, border_radius=10)
        screen.blit(back_surf, back_rect)

    elif game_state == STATE_FINISHED:
        screen.blit(BG_FINISH, (0, 0))
        # tombol "back" (ke menu)
        pygame.draw.rect(screen, (255, 230, 100), FINISH_BACK_RECT, border_radius=10)
        pygame.draw.rect(screen, (0, 0, 0), FINISH_BACK_RECT, 2, border_radius=10)
        txt = FONT_MED.render("back", True, (0, 0, 0))
        screen.blit(txt, txt.get_rect(center=FINISH_BACK_RECT.center))

    elif game_state == STATE_PLAYING:
        # background utama
        screen.blit(BG_PLAY, (0, 0))

        # matahari + sinar (sudah diturunkan)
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

        # panel atas
        panel_surf = pygame.Surface((WIDTH, PANEL_HEIGHT), pygame.SRCALPHA)
        panel_surf.fill((245, 245, 245, 220))
        screen.blit(panel_surf, (0, 0))
        pygame.draw.line(screen, (200, 200, 200), (0, PANEL_HEIGHT), (WIDTH, PANEL_HEIGHT), 2)

        # tombol "back" (kiri)
        pygame.draw.rect(screen, (255, 230, 100), BACK_PLAY_RECT, border_radius=8)
        pygame.draw.rect(screen, (0, 0, 0), BACK_PLAY_RECT, 2, border_radius=8)
        back_surf = FONT_SMALL.render("back", True, (0, 0, 0))
        screen.blit(back_surf, back_surf.get_rect(center=BACK_PLAY_RECT.center))

        # tombol "Awan Putih" (tengah)
        for btn in buttons:
            btn.draw(screen)

        # update + draw objek
        for obj in objects:
            obj.update(dt)
            obj.draw()
            if obj is selected:
                pygame.draw.circle(screen, (255, 255, 0), (int(obj.x), int(obj.y)), obj.size // 2 + 10, 2)

        if selected is sun_obj:
            pygame.draw.circle(screen, (255, 255, 0), (int(sun_obj.x), int(sun_obj.y)), int(sun_obj.radius) + 10, 2)

        # progress misi
        counts = count_types()
        mission = MISSIONS[current_mission_index]
        target = mission["target"]

        if not mission_cleared:
            done = True
            for t, need in target.items():
                if counts.get(t, 0) < need:
                    done = False
                    break
            if done:
                mission_cleared = True
                mission_clear_timer = 2.0
        else:
            mission_clear_timer -= dt
            if mission_clear_timer <= 0:
                current_mission_index += 1
                if current_mission_index >= len(MISSIONS):
                    resume_mission_index = len(MISSIONS) - 1
                    game_state = STATE_FINISHED
                else:
                    resume_mission_index = current_mission_index
                    mission_cleared = False
                    reset_objects_for_new_mission()

        # mission panel
        mission_rect = pygame.Rect(20, PANEL_HEIGHT + 10, WIDTH - 40, 60)
        shadow = mission_rect.copy(); shadow.move_ip(0, 3)
        pygame.draw.rect(screen, (200, 200, 200), shadow, border_radius=12)
        pygame.draw.rect(screen, (255, 252, 240), mission_rect, border_radius=12)
        pygame.draw.rect(screen, (210, 200, 170), mission_rect, 1, border_radius=12)

        if mission_cleared:
            title = f"{mission['title']} Selesai!"
            desc  = "Bagus! Bersiap ke misi berikutnya..."
        else:
            title = f"{mission['title']} - {mission['desc']}"
            parts = []
            for t, need in target.items():
                label = TYPE_LABEL.get(t, t)
                have  = counts.get(t, 0)
                parts.append(f"{label}: {have}/{need}")
            desc = " | ".join(parts)

        title_surf = FONT_MED.render(title, True, (80, 60, 40))
        screen.blit(title_surf, title_surf.get_rect(midleft=(mission_rect.left + 14, mission_rect.top + 18)))

        desc_surf = FONT_SMALL.render(desc, True, (90, 80, 60))
        screen.blit(desc_surf, desc_surf.get_rect(midleft=(mission_rect.left + 14, mission_rect.bottom - 18)))

        # info kecil di bawah
        info_text = "Drag & drop awan, lalu klik 2 cuaca (termasuk matahari) untuk melakukan fusion."
        info_surf = FONT_SMALL.render(info_text, True, (245, 245, 245))
        info_bg = info_surf.get_rect(); info_bg.inflate_ip(20, 10); info_bg.midbottom = (WIDTH // 2, HEIGHT - 10)
        pygame.draw.rect(screen, (40, 40, 60), info_bg, border_radius=14)
        screen.blit(info_surf, info_surf.get_rect(center=info_bg.center))

    pygame.display.flip()

pygame.quit()
