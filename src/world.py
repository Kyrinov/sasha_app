import pygame
import random
from constants import *

class Platform:
    def __init__(self, x, y, width):
        self.x = x
        self.y = y
        self.width = width
        self.height = 12

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

def _platform_y():
    """Return a platform y coordinate in one of two distinct height tiers.
    HIGH tier (y=200-240): requires a full jump, rewards positioning.
    LOW tier  (y=350-375): a single hop, easy to get on and off.
    Middle band (y=241-349) is intentionally avoided — it creates barriers.
    """
    if random.random() < 0.5:
        return random.randint(200, 240)   # HIGH
    else:
        return random.randint(350, 375)   # LOW

class World:
    def __init__(self):
        self.scroll_x = 0.0
        self.scroll_speed = INITIAL_SCROLL_SPEED
        self.platforms = []
        self.bg_elements = []
        self.next_platform_x = 800
        self.next_bg_x = 400
        self._init_platforms()
        self._init_bg_elements()

    def _init_platforms(self):
        x = SCREEN_W + 500    # start platforms well off-screen so game begins on open ground
        for _ in range(4):    # fewer initial platforms
            width = random.randint(80, 140)
            y = _platform_y()
            self.platforms.append(Platform(x, y, width))
            x += width + random.randint(350, 600)
        self.next_platform_x = x

    def _init_bg_elements(self):
        initial_x = 400
        while initial_x < SCREEN_W + 1000:
            bg_type = random.choice(['pillar', 'arch', 'candle'])
            y = 410 if bg_type == 'candle' else 80
            self.bg_elements.append({'type': bg_type, 'x': initial_x, 'y': y})
            initial_x += random.randint(160, 280)

    def update(self):
        self.scroll_speed = min(MAX_SCROLL_SPEED, self.scroll_speed + SCROLL_ACCEL)
        self.scroll_x += self.scroll_speed

        # Scroll platforms and track the spawn cursor
        for p in self.platforms:
            p.x -= self.scroll_speed
        self.next_platform_x -= self.scroll_speed   # ← CRITICAL: cursor moves left too

        # Remove platforms that have scrolled off screen
        self.platforms = [p for p in self.platforms if p.x > -200]

        # Spawn the next platform when the cursor enters the right buffer zone
        while self.next_platform_x < SCREEN_W + 300:
            width = random.randint(80, 140)
            y = _platform_y()
            self.platforms.append(Platform(self.next_platform_x, y, width))
            self.next_platform_x += width + random.randint(300, 600)  # large gap

        # Scroll and replenish background elements
        for bg in self.bg_elements:
            factor = 0.4 if bg['type'] == 'arch' else 0.6
            bg['x'] -= self.scroll_speed * factor
        self.bg_elements = [b for b in self.bg_elements if b['x'] > -200]

        if not self.bg_elements or self.bg_elements[-1]['x'] < SCREEN_W:
            bg_type = random.choice(['pillar', 'arch', 'candle'])
            y = 410 if bg_type == 'candle' else 80
            self.bg_elements.append({'type': bg_type, 'x': SCREEN_W + 50, 'y': y})

    def generate_platform(self):
        width = random.randint(80, 140)
        y = _platform_y()
        platform = Platform(SCREEN_W + 100, y, width)
        self.platforms.append(platform)
        self.next_platform_x = SCREEN_W + 100 + width + 150

    def generate_bg_element(self):
        bg_type = random.choice(['pillar', 'arch', 'candle'])
        element = {'type': bg_type, 'x': SCREEN_W + 50, 'y': 80}
        if bg_type == 'candle':
            element['y'] = 410
        self.bg_elements.append(element)

    def draw(self, surface):
        surface.fill(DEEP_NIGHT)
        for bg_element in self.bg_elements:
            if bg_element['type'] == 'pillar':
                World.draw_pillar(surface, int(bg_element['x']), int(bg_element['y']))
            elif bg_element['type'] == 'arch':
                World.draw_arch(surface, int(bg_element['x']), int(bg_element['y']))
            elif bg_element['type'] == 'candle':
                World.draw_candle(surface, int(bg_element['x']), int(bg_element['y']), pygame.time.get_ticks() % 30 // 15)

        World.draw_ground(surface, self.scroll_x)

        for platform in self.platforms:
            World.draw_platform(surface, int(platform.x), int(platform.y), platform.width)

    @staticmethod
    def draw_pillar(surface, x, y):
        base_y = GROUND_Y - GROUND_HEIGHT
        pillar_height = base_y - y

        for h in range(4):
            y_pixel = y + h * 30
            stone_color = STONE_LIGHT if h in [0, 3] else STONE_MID
            width_ceil = 30 - h * 4
            if width_ceil < 0:
                width_ceil = 0

            pygame.draw.rect(surface, stone_color, (x - 15 + h * 2, y_pixel, width_ceil, 24))

        pillar_top = (x - 19, y, 29, 20)
        pygame.draw.rect(surface, STONE_DARK, pillar_top)

    @staticmethod
    def draw_arch(surface, x, y):
        base_y = GROUND_Y - GROUND_HEIGHT
        pillar_height = base_y - y

        World.draw_pillar(surface, x - 60, y)
        World.draw_pillar(surface, x + 60, y)

        arch_top = (x - 50, y + 10, 120, 60)
        pygame.draw.rect(surface, STONE_DARK, arch_top)

        arch_inner = (x - 40, y + 20, 80, 40)
        pygame.draw.rect(surface, STONE_MID, arch_inner)

        arch_border = (x - 60, y + 10, 120, 60)
        pygame.draw.rect(surface, STONE_DARK, arch_border, 2)

    @staticmethod
    def draw_candle(surface, x, y, flicker):
        candle_rect = pygame.Rect(x - 8, y - 35, 16, 35)
        pygame.draw.rect(surface, (100, 80, 60), candle_rect)
        pygame.draw.rect(surface, (80, 60, 40), candle_rect, 2)

        flame_base = y - 30
        if flicker:
            flame_height = 20 + (x % 10)
        else:
            flame_height = 15

        flame_width = 12

        flame_points = [
            (x, flame_base),
            (x - flame_width // 2, flame_base - flame_height - 4),
            (x + flame_width // 2, flame_base - flame_height - 4)
        ]

        flame_color = CANDLE_FLAME if (pygame.time.get_ticks() % 30) < flicker * 15 else (255, 180, 40)

        pygame.draw.polygon(surface, flame_color, flame_points)

        for i in range(3):
            glow_color = (
                min(255, CANDLE_GLOW[0] + i * 40),
                CANDLE_GLOW[1],
                CANDLE_GLOW[2]
            )
            glow_rect = pygame.Rect(x - 10 + i * 5, y - 10, 4, 4)
            pygame.draw.rect(surface, glow_color, glow_rect)

    @staticmethod
    def draw_ground(surface, scroll_x):
        # Solid ground slab - always covers full screen at x=0
        pygame.draw.rect(surface, STONE_MID, (0, GROUND_Y, SCREEN_W, GROUND_HEIGHT))
        pygame.draw.rect(surface, STONE_DARK, (0, GROUND_Y, SCREEN_W, GROUND_HEIGHT), 3)

        # Tiling crack lines - use modulo to tile
        tile_w = 30
        offset = int(scroll_x) % tile_w
        for i in range(SCREEN_W // tile_w + 2):
            cx = i * tile_w - offset
            pygame.draw.line(surface, STONE_DARK, (cx, GROUND_Y + 5), (cx + 8, GROUND_Y + 20), 1)

        # Border - always at edge
        pygame.draw.rect(surface, STONE_DARK, (0, GROUND_Y, SCREEN_W, GROUND_HEIGHT), 3)

    @staticmethod
    def draw_platform(surface, x, y, width):
        platform_rect = pygame.Rect(int(x), y, width, 12)
        pygame.draw.rect(surface, STONE_MID, platform_rect)

        edge_color = STONE_DARK
        pygame.draw.rect(surface, edge_color, platform_rect, 2)

        border_rect = pygame.Rect(int(x), y, width, 12)
        pygame.draw.rect(surface, edge_color, border_rect, 3)

        if width > 100:
            center_rect = pygame.Rect(int(x) + 5, y + 2, width - 10, 8)
            pygame.draw.rect(surface, STONE_LIGHT, center_rect, 1)