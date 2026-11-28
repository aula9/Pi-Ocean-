# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 20:08:35 2026

@author: Aula
"""

import pygame
import random
import math
import sys
pygame.init()
WIDTH, HEIGHT = 800, 600
# Set to True for fullscreen on the Raspberry Pi (needs pygame 2.x)
FULLSCREEN = False
flags = (pygame.FULLSCREEN | pygame.SCALED) if FULLSCREEN else 0
screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
pygame.display.set_caption("Pi-Ocean Aquarium")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24, bold=True)
big_font = pygame.font.SysFont("Arial", 64, bold=True)
WATER_COLOR = (10, 30, 80)
SAND_COLOR = (194, 178, 128)
BUBBLE_COLOR = (150, 220, 255)
WHITE = (255, 255, 255)
FOOD_COLOR = (139, 69, 19)
GOLD_COLOR = (255, 215, 0)
FISH_COLORS = [(255, 99, 71), (0, 191, 255), (255, 215, 0), (50, 205, 50), (255, 105, 180), (147, 112, 219)]
FISH_MAX_Y = HEIGHT - 80

# --- Game Variables ---
TARGET_STARS = 15
FOOD_PER_STAR = 5          # raise this (e.g. 10 or 15) for a longer game
food_eaten_count = 0
mermaid_stars = 1
game_state = "PLAYING"     # PLAYING or WIN
# --- Static Background (drawn once for speed) ---
bg_surface = pygame.Surface((WIDTH, HEIGHT))
bg_surface.fill(WATER_COLOR)
for yy in range(HEIGHT - 50):
    k = yy / (HEIGHT - 50)
    c = (int(20 - 10 * k), int(70 - 40 * k), int(130 - 50 * k))
    pygame.draw.line(bg_surface, c, (0, yy), (WIDTH, yy))
pygame.draw.rect(bg_surface, SAND_COLOR, (0, HEIGHT - 50, WIDTH, 50))
for _ in range(20):
    x = random.randint(20, WIDTH - 20)
    y = random.randint(HEIGHT - 45, HEIGHT - 10)
    pygame.draw.circle(bg_surface, (255, 255, 255), (x, y), 3)
    pygame.draw.circle(bg_surface, (200, 200, 200), (x - 1, y - 1), 1)

coral_colors = [(255, 69, 0), (255, 20, 147), (255, 140, 0), (218, 112, 214)]
for _ in range(10):
    cx = random.randint(50, WIDTH - 50)
    cy = HEIGHT - 50
    color = random.choice(coral_colors)
    for i in range(3):
        offset = i * 5
        pygame.draw.arc(bg_surface, color, (cx - 20 + offset, cy - 40 - offset, 40, 80), math.pi, 2 * math.pi, 4)


def star_points(cx, cy, r_out, r_in):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


class Fish:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = random.uniform(2.5, 4.5)
        self.color = random.choice(FISH_COLORS)
        self.angle = random.uniform(0, 2 * math.pi)
        self.target = None

    def update(self, food_list, celebrating=False):
        if celebrating:
            # Fast, excited swimming, always kept inside the tank
            self.angle += random.uniform(-0.2, 0.2)
            self.x += math.cos(self.angle) * self.speed * 2
            self.y += math.sin(self.angle) * self.speed * 2
            if self.x < 30 or self.x > WIDTH - 30:
                self.angle = math.pi - self.angle
            if self.y < 30 or self.y > FISH_MAX_Y:
                self.angle = -self.angle
            self.x = max(30, min(WIDTH - 30, self.x))
            self.y = max(30, min(FISH_MAX_Y, self.y))
            return False

        if food_list:
            if self.target not in food_list:
                self.target = min(food_list, key=lambda f: math.hypot(f.x - self.x, f.y - self.y))
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            if dist > 5:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
                self.angle = math.atan2(dy, dx)
            else:
                food_list.remove(self.target)
                self.target = None
                return True  # Ate food
        else:
            self.angle += random.uniform(-0.1, 0.1)
            self.x += math.cos(self.angle) * self.speed * 0.7
            self.y += math.sin(self.angle) * self.speed * 0.7

        if self.x < 30:
            self.x = 30
            self.angle = math.pi - self.angle
        elif self.x > WIDTH - 30:
            self.x = WIDTH - 30
            self.angle = math.pi - self.angle
        if self.y < 30:
            self.y = 30
            self.angle = -self.angle
        elif self.y > FISH_MAX_Y:
            self.y = FISH_MAX_Y
            self.angle = -self.angle
        return False

    def draw(self, surface, t):
        x, y = int(self.x), int(self.y)
        is_right = math.cos(self.angle) >= 0
        d = 1 if is_right else -1
        wag = math.sin(t * 12 + self.x * 0.05) * 4

        tail_pts = [(x - 15 * d, y), (x - 25 * d, y - 10 + wag), (x - 25 * d, y + 10 + wag)]
        pygame.draw.polygon(surface, self.color, tail_pts)
        pygame.draw.ellipse(surface, self.color, (x - 15, y - 10, 30, 20))
        eye_x = x + 8 * d
        pygame.draw.circle(surface, WHITE, (eye_x, y - 3), 3)
        pygame.draw.circle(surface, (0, 0, 0), (eye_x + d, y - 3), 1)


class Food:
    def __init__(self, x, y):
        self.x = max(30, min(WIDTH - 30, x + random.randint(-20, 20)))
        self.y = max(0, y + random.randint(-20, 20))
        self.speed = random.uniform(1.0, 2.5)

    def update(self):
        self.y += self.speed
        if self.y > FISH_MAX_Y:
            self.y = FISH_MAX_Y

    def draw(self, surface):
        pygame.draw.rect(surface, FOOD_COLOR, (int(self.x), int(self.y), 5, 5))


class Bubble:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(1.5, 4.0)
        self.radius = random.randint(3, 7)

    def update(self, celebrating=False):
        self.y -= self.speed * (2 if celebrating else 1)
        self.x += math.sin(self.y / 30) * 0.5
        if self.y < 0:
            self.y = HEIGHT
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        pygame.draw.circle(surface, BUBBLE_COLOR, (int(self.x), int(self.y)), self.radius, 1)


class Mermaid:
    SKIN = (255, 224, 189)
    HAIR = (230, 80, 60)
    HAIR_DARK = (190, 50, 45)

    def __init__(self):
        self.x = WIDTH - 150
        self.y = HEIGHT / 2
        self.speed_y = 1.0
        self.direction = 1
        self.stars = 1
        self.dancing = False
        self.base_y = self.y
        self.dance_amp = 0.0
        self.target_x = self.x
        self.target_y = self.y

    def start_dance(self):
        self.dancing = True
        self.base_y = self.y            # start from where she is: no sudden jump
        self.target_x = WIDTH / 2
        self.target_y = HEIGHT / 2 - 50

    def update(self, t):
        if self.dancing:
            self.x += (self.target_x - self.x) * 0.05
            self.base_y += (self.target_y - self.base_y) * 0.05
            self.dance_amp += (30 - self.dance_amp) * 0.05   # bounce grows smoothly
            self.y = self.base_y + math.sin(t * 8) * self.dance_amp
            self.stars = TARGET_STARS
        else:
            self.y += self.speed_y * self.direction
            if self.y < 100 or self.y > HEIGHT - 150:
                self.direction *= -1

    def draw(self, surface, wt):
        # wt = wave time (runs faster during the celebration, with no phase jump)
        x, y = int(self.x), int(self.y)
        w1 = math.sin(wt * 2) * 3
        w2 = math.sin(wt * 2 + 1) * 4
        w3 = math.sin(wt * 2 + 2) * 3

        # Long flowing hair (back)
        hair_pts = [
            (x - 12, y - 6), (x - 9, y - 15), (x, y - 18), (x + 9, y - 15), (x + 12, y - 6),
            (x + 15 + w1, y + 18), (x + 11 + w2, y + 36), (x + 4 + w3, y + 30),
            (x - 2 + w2, y + 42), (x - 8 + w1, y + 32), (x - 15 + w3, y + 20),
        ]
        pygame.draw.polygon(surface, self.HAIR_DARK, hair_pts)

        # Tail
        n = 12
        for i in range(n):
            sx = x + math.sin(wt * 3 + i * 0.5) * (i * 0.9)
            sy = y + 28 + i * 3.6
            r = 9 - i * 0.55
            col = (0, 185, 165) if i % 2 == 0 else (0, 150, 140)
            pygame.draw.circle(surface, col, (int(sx), int(sy)), max(2, int(r)))

        ex = x + math.sin(wt * 3 + n * 0.5) * (n * 0.9)
        ey = y + 28 + n * 3.6
        fin_sway = math.sin(wt * 3) * 5
        pygame.draw.polygon(surface, (0, 210, 190),
                            [(ex, ey - 2), (ex - 16 + fin_sway, ey + 14), (ex - 3, ey + 9), (ex, ey + 16),
                             (ex + 3, ey + 9), (ex + 16 + fin_sway, ey + 14)])

        # Torso and arms
        pygame.draw.ellipse(surface, self.SKIN, (x - 7, y + 8, 14, 24))
        arm_sway = math.sin(wt * 2.5) * 4
        pygame.draw.line(surface, self.SKIN, (x - 6, y + 13), (x - 14, y + 24 + arm_sway), 3)
        pygame.draw.line(surface, self.SKIN, (x + 6, y + 13), (x + 14, y + 24 - arm_sway), 3)

        # Shell top
        pygame.draw.circle(surface, (255, 150, 190), (x - 3, y + 16), 4)
        pygame.draw.circle(surface, (255, 150, 190), (x + 3, y + 16), 4)
        pygame.draw.circle(surface, (255, 200, 220), (x - 3, y + 15), 1)
        pygame.draw.circle(surface, (255, 200, 220), (x + 3, y + 15), 1)

        # Head, fringe, face
        pygame.draw.circle(surface, self.SKIN, (x, y), 9)
        pygame.draw.polygon(surface, self.HAIR,
                            [(x - 11, y - 1), (x - 10, y - 11), (x, y - 14), (x + 10, y - 11),
                             (x + 11, y - 1), (x + 5, y - 7), (x - 1, y - 5), (x - 6, y - 7)])
        for ex_ in (-4, 4):
            pygame.draw.circle(surface, WHITE, (x + ex_, y - 1), 2)
            pygame.draw.circle(surface, (0, 80, 120), (x + ex_, y - 1), 1)
            pygame.draw.circle(surface, (255, 175, 175), (int(x + ex_ * 1.6), y + 3), 2)
        pygame.draw.arc(surface, (180, 60, 60), (x - 3, y, 6, 5), math.pi * 1.1, math.pi * 1.9, 1)

        # Collected stars orbit evenly around her (all of them stay visible)
        if self.stars > 0:
            rx = 18 + self.stars * 2
            ry = rx * 0.5
            for i in range(self.stars):
                angle = i * 2 * math.pi / self.stars + wt * 1.5
                star_x = x + math.cos(angle) * rx
                star_y = (y - 15) + math.sin(angle) * ry
                pygame.draw.polygon(surface, GOLD_COLOR, star_points(star_x, star_y, 5, 2.5))


class Crab:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = HEIGHT - 30
        self.speed = 2.0
        self.direction = 1
        self.target_x = self.x

    def set_target(self, tx):
        self.target_x = max(50, min(WIDTH - 50, tx))

    def update(self, celebrating=False):
        if celebrating:
            self.x += math.sin(pygame.time.get_ticks() / 100) * 5   # wiggle dance
            self.x = max(50, min(WIDTH - 50, self.x))
            return

        if abs(self.x - self.target_x) > 5:
            self.direction = 1 if self.target_x > self.x else -1
            self.x += self.speed * self.direction
        else:
            self.x += self.speed * self.direction
            if self.x < 50 or self.x > WIDTH - 50:
                self.direction *= -1

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        crab_color = (220, 20, 60)
        pygame.draw.ellipse(surface, crab_color, (x - 20, y - 10, 40, 20))
        pygame.draw.line(surface, crab_color, (x - 15, y + 5), (x - 25, y + 15), 2)
        pygame.draw.line(surface, crab_color, (x, y + 10), (x, y + 20), 2)
        pygame.draw.line(surface, crab_color, (x + 15, y + 5), (x + 25, y + 15), 2)
        claw_x = x + 25 if self.direction > 0 else x - 25
        pygame.draw.line(surface, crab_color, (x + (15 if self.direction > 0 else -15), y - 5), (claw_x, y - 15), 2)
        pygame.draw.circle(surface, crab_color, (claw_x, y - 15), 5)
        pygame.draw.circle(surface, (0, 0, 0), (x - 5, y - 5), 2)
        pygame.draw.circle(surface, (0, 0, 0), (x + 5, y - 5), 2)


class Confetti:
    def __init__(self):
        self.reset()
        self.y = random.randint(-HEIGHT, 0)

    def reset(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-50, -10)
        self.speed = random.uniform(3, 7)
        self.color = random.choice(FISH_COLORS + [GOLD_COLOR, (255, 255, 255)])
        self.size = random.randint(4, 8)
        self.rot = random.uniform(0, 360)

    def update(self):
        self.y += self.speed
        self.rot += 5
        if self.y > HEIGHT:
            self.reset()

    def draw(self, surface):
        # Rotated square drawn as a polygon: no Surface allocation per frame (fast on a Pi)
        h = self.size / 2
        a = math.radians(self.rot)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(self.x + px * ca - py * sa, self.y + px * sa + py * ca)
               for px, py in ((-h, -h), (h, -h), (h, h), (-h, h))]
        pygame.draw.polygon(surface, self.color, pts)


class Clam:
    def __init__(self, x):
        self.x = x
        self.y = HEIGHT - 45
        self.open = 0.0
        self.t = 0.0

    def update(self, wt):
        self.t = wt
        self.open = max(0.0, math.sin(wt * 0.8))

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        lift = self.open * 20

        bottom = [(x - 24, y), (x - 16, y + 10), (x, y + 14), (x + 16, y + 10), (x + 26, y)]
        pygame.draw.polygon(surface, (235, 150, 175), bottom)
        pygame.draw.polygon(surface, (180, 90, 120), bottom, 2)

        if self.open > 0.3:
            # Pearl with a pulsing glow
            pulse = math.sin(self.t * 3) * 2
            pygame.draw.circle(surface, (110, 160, 210), (x + 1, y - 1), int(12 + pulse), 1)
            pygame.draw.circle(surface, (180, 220, 255), (x + 1, y - 1), int(9 + pulse), 1)
            pygame.draw.circle(surface, (245, 245, 250), (x + 1, y - 1), 6)
            pygame.draw.circle(surface, WHITE, (x - 1, y - 3), 2)

        top = [(x - 24, y), (x - 14, y - 12 - lift * 0.3), (x + 2, y - 16 - lift * 0.6),
               (x + 18, y - 10 - lift * 0.9), (x + 26, y - lift)]
        pygame.draw.polygon(surface, (250, 175, 195), top)
        pygame.draw.polygon(surface, (180, 90, 120), top, 2)
        for px, py in top[1:4]:
            pygame.draw.line(surface, (200, 110, 140), (x - 24, y), (px, py), 1)


class Starfish:
    def __init__(self, x):
        self.x = x
        self.y = HEIGHT - 22
        self.color = random.choice([(255, 140, 0), (255, 99, 71), (255, 182, 193)])

    def draw(self, surface):
        pygame.draw.polygon(surface, self.color, star_points(self.x, self.y, 11, 5))


class Jellyfish:
    def __init__(self):
        self.x = random.randint(60, WIDTH - 60)
        self.y = random.randint(100, HEIGHT - 150)
        self.phase = random.uniform(0, 6)
        self.color = random.choice([(255, 150, 220), (170, 150, 255), (150, 230, 255)])
        self.surf = pygame.Surface((90, 110), pygame.SRCALPHA)   # allocated once, reused

    def update(self, t, celebrating=False):
        pulse = max(0, math.sin(t * (8 if celebrating else 2) + self.phase))
        self.y -= 0.3 + pulse * (3 if celebrating else 0.9)
        self.x += math.sin(t * 0.7 + self.phase) * (2 if celebrating else 0.4)
        self.x = max(45, min(WIDTH - 45, self.x))
        if self.y < -60:
            self.y = HEIGHT - 100
            self.x = random.randint(60, WIDTH - 60)

    def draw(self, surface, t):
        pulse = math.sin(t * 2 + self.phase)
        w = 36 + pulse * 5
        h = 16 - pulse * 3
        s = self.surf
        s.fill((0, 0, 0, 0))
        cx, top = 45, 10
        dome = [(cx - w / 2, top + h)]
        for k in range(0, 13):
            ang = math.pi + k * math.pi / 12
            dome.append((cx + math.cos(ang) * w / 2, top + h + math.sin(ang) * h))
        dome.append((cx + w / 2, top + h))
        pygame.draw.polygon(s, self.color + (150,), dome)
        pygame.draw.polygon(s, self.color + (230,), dome, 2)

        for j in range(5):
            tx = cx - w / 2 + 4 + j * (w - 8) / 4
            pts = [(tx + math.sin(t * 3 + j + i * 0.6) * 3, top + h + i * 9) for i in range(8)]
            pygame.draw.lines(s, self.color + (200,), False, pts, 2)
        surface.blit(s, (int(self.x) - 45, int(self.y) - 10))


class Seahorse:
    def __init__(self, x):
        self.x = x
        self.base_y = random.randint(200, 400)
        self.phase = random.uniform(0, 6)

    def draw(self, surface, wt):
        x = self.x + math.sin(wt * 0.8 + self.phase) * 6
        y = self.base_y + math.sin(wt * 1.5 + self.phase) * 14
        col = (255, 190, 40)
        dark = (230, 140, 20)

        body = [(0, 0, 7), (-1, 10, 7), (-2, 19, 6), (-1, 27, 5), (2, 34, 4), (6, 38, 3), (9, 35, 3)]
        for dx, dy, r in body:
            pygame.draw.circle(surface, col, (int(x + dx), int(y + dy)), r)

        pygame.draw.line(surface, col, (x + 5, y - 1), (x + 15, y + 2), 4)

        fin = math.sin(wt * 12 + self.phase) * 2
        pygame.draw.polygon(surface, dark, [(x - 6, y + 8), (x - 14 + fin, y + 14), (x - 6, y + 20)])

        pygame.draw.polygon(surface, dark, [(x - 3, y - 6), (x - 1, y - 12), (x + 2, y - 6)])
        pygame.draw.circle(surface, WHITE, (int(x + 2), int(y - 2)), 2)
        pygame.draw.circle(surface, (0, 0, 0), (int(x + 3), int(y - 2)), 1)


class Seaweed:
    def __init__(self, x):
        self.x = x
        self.h = random.randint(60, 130)
        self.phase = random.uniform(0, 6)
        self.color = random.choice([(34, 139, 34), (46, 160, 80), (20, 110, 60)])

    def draw(self, surface, wt):
        base_y = HEIGHT - 48
        pts = []
        segs = 10
        for i in range(segs + 1):
            k = i / segs
            sway = math.sin(wt * 1.5 + self.phase + k * 3) * 12 * k
            pts.append((self.x + sway, base_y - k * self.h))
        pygame.draw.lines(surface, self.color, False, pts, 5)


def create_objects():
    f_list = [Fish(random.randint(50, WIDTH - 50), random.randint(50, HEIGHT - 100)) for _ in range(6)]
    b_list = [Bubble() for _ in range(25)]
    m = Mermaid()
    m.stars = mermaid_stars
    c_b = Crab()
    cl = [Clam(150), Clam(620)]
    sf = [Starfish(random.randint(40, WIDTH - 40)) for _ in range(4)]
    jf = [Jellyfish() for _ in range(3)]
    sh = [Seahorse(random.randint(100, WIDTH - 100)) for _ in range(2)]
    sw = [Seaweed(random.randint(20, WIDTH - 20)) for _ in range(14)]
    return f_list, b_list, m, c_b, cl, sf, jf, sh, sw


fish_list, bubble_list, my_mermaid, my_crab, clams, starfish_list, jellyfish_list, seahorses, seaweeds = create_objects()
food_list = []
confetti_list = [Confetti() for _ in range(80)]

wave_t = 0.0   # accumulated animation time; runs 4x faster during the celebration

running = True
while running:
    t = pygame.time.get_ticks() / 1000.0
    wave_t += (clock.get_time() / 1000.0) * (4 if game_state == "WIN" else 1)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r and game_state == "WIN":
                food_eaten_count = 0
                mermaid_stars = 1
                game_state = "PLAYING"
                fish_list, bubble_list, my_mermaid, my_crab, clams, starfish_list, jellyfish_list, seahorses, seaweeds = create_objects()
                food_list = []

        elif event.type == pygame.MOUSEBUTTONDOWN and game_state == "PLAYING":
            if event.button == 1:   # left click / tap = drop food
                mouse_x, mouse_y = pygame.mouse.get_pos()
                for _ in range(5):
                    food_list.append(Food(mouse_x, mouse_y))
                my_crab.set_target(mouse_x)

    # ---------------- Update ----------------
    if game_state == "PLAYING":
        for f in food_list:
            f.update()

        for fish in fish_list:
            ate_food = fish.update(food_list, False)
            if ate_food:
                food_eaten_count += 1
                if food_eaten_count >= FOOD_PER_STAR:
                    food_eaten_count = 0
                    mermaid_stars += 1
                    my_mermaid.stars = mermaid_stars

                    if mermaid_stars >= TARGET_STARS:
                        game_state = "WIN"
                        food_list.clear()          # no leftover food during the party
                        my_mermaid.start_dance()
                        break

        for b in bubble_list:
            b.update(False)
        for j in jellyfish_list:
            j.update(t, False)
        for c in clams:
            c.update(wave_t)
        my_mermaid.update(t)
        my_crab.update(False)

    elif game_state == "WIN":
        for fish in fish_list:
            fish.update([], True)
        for b in bubble_list:
            b.update(True)
        for j in jellyfish_list:
            j.update(t, True)
        for c in clams:
            c.update(wave_t)
        my_mermaid.update(t)
        my_crab.update(True)
        for conf in confetti_list:
            conf.update()

    # ---------------- Draw ----------------
    screen.blit(bg_surface, (0, 0))

    for s in seaweeds:
        s.draw(screen, wave_t)
    for c in clams:
        c.draw(screen)
    for st in starfish_list:
        st.draw(screen)
    my_crab.draw(screen)
    for sh in seahorses:
        sh.draw(screen, wave_t)
    for j in jellyfish_list:
        j.draw(screen, t)
    for f in food_list:
        f.draw(screen)
    for fish in fish_list:
        fish.draw(screen, t)
    my_mermaid.draw(screen, wave_t)
    for b in bubble_list:
        b.draw(screen)

    if game_state == "WIN":
        for conf in confetti_list:
            conf.draw(screen)
    if game_state == "PLAYING":
        score_text = font.render(f"Stars: {mermaid_stars}/{TARGET_STARS}", True, WHITE)
        screen.blit(score_text, (20, 20))
        food_text = font.render(f"Feed Fish for Next Star: {food_eaten_count}/{FOOD_PER_STAR}", True, (200, 200, 200))
        screen.blit(food_text, (20, 50))
        hint_text = font.render("Left Click: Drop Food", True, (200, 200, 200))
        screen.blit(hint_text, (20, HEIGHT - 30))
    elif game_state == "WIN":
        win_text = big_font.render("HAPPY ENDING!", True, GOLD_COLOR)
        screen.blit(win_text, win_text.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 100)))
        restart_text = font.render("Press 'R' to play again", True, WHITE)
        screen.blit(restart_text, restart_text.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 100)))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
