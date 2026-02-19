import pygame
import math
from constants import *

class Monster:
    def __init__(self, x, y, scroll_speed_ref):
        self.x = float(x)
        self.y = float(y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.alive = True
        self.squished = False
        self.squish_timer = 0
        self.score_value = 0
        self.scroll_speed_ref = scroll_speed_ref

    @property
    def rect(self):
        raise NotImplementedError

    def squish(self):
        self.squished = True
        self.squish_timer = 20

    def update(self, scroll_speed):
        self.x -= (scroll_speed + self.vel_x)
        if self.squished:
            self.squish_timer -= 1
            if self.squish_timer <= 0:
                self.alive = False

    def draw(self, surface):
        raise NotImplementedError

class Gargoyle(Monster):
    def __init__(self, x, y, scroll_speed_ref):
        super().__init__(x, y, scroll_speed_ref)
        self.width = 32
        self.height = 32
        self.vel_x = 0.0
        self.score_value = 100
        self.patrol_offset = 0.0
        self.patrol_dir = 1
        self.pattern_timer = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y) - self.height, self.width, self.height)

    def update(self, scroll_speed):
        super().update(scroll_speed)
        self.patrol_offset += 0.5 * self.patrol_dir
        if abs(self.patrol_offset) > 100:
            self.patrol_dir *= -1
        self.x += self.patrol_offset * 0.01

    def draw(self, surface):
        x = int(self.x)
        y = int(self.y) - self.height
        self.pattern_timer += 1

        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        if self.squished:
            pygame.draw.rect(s, STONE_MID, (4, 26, 24, 6))
            pygame.draw.rect(s, (204, 0, 0), (10, 24, 3, 3))
            pygame.draw.rect(s, (204, 0, 0), (19, 24, 3, 3))
        else:
            pygame.draw.rect(s, STONE_MID, (6, 10, 20, 18))
            pygame.draw.rect(s, STONE_DARK, (6, 10, 3, 18))
            pygame.draw.rect(s, STONE_DARK, (23, 10, 3, 18))
            pygame.draw.polygon(s, STONE_DARK, [(0, 28), (6, 10), (6, 28)])
            pygame.draw.polygon(s, STONE_DARK, [(32, 28), (26, 10), (26, 28)])
            pygame.draw.rect(s, STONE_MID, (9, 3, 14, 12))
            pygame.draw.rect(s, STONE_DARK, (9, 3, 2, 12))
            pygame.draw.polygon(s, STONE_DARK, [(9, 3), (7, -4), (12, 3)])
            pygame.draw.polygon(s, STONE_DARK, [(23, 3), (25, -4), (20, 3)])
            pygame.draw.rect(s, (204, 0, 0), (11, 7, 3, 3))
            pygame.draw.rect(s, (204, 0, 0), (18, 7, 3, 3))
            pygame.draw.rect(s, STONE_DARK, (8, 28, 5, 4))
            pygame.draw.rect(s, STONE_DARK, (14, 28, 4, 4))
            pygame.draw.rect(s, STONE_DARK, (19, 28, 5, 4))

        surface.blit(s, (x, y))

class Ghost(Monster):
    def __init__(self, x, y, scroll_speed_ref):
        super().__init__(x, y, scroll_speed_ref)
        self.width = 24
        self.height = 36
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.score_value = 150
        self.float_angle = 0.0
        self.sine_timer = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y) - self.height, self.width, self.height)

    def update(self, scroll_speed):
        super().update(scroll_speed)
        self.float_angle += 0.05
        # Float cleanly above ground: base position + sine offset
        base_y = GROUND_Y - 80
        self.y = base_y + math.sin(self.float_angle) * 30

    def draw(self, surface):
        x = int(self.x)
        y = int(self.y) - self.height
        self.sine_timer += 1

        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        if self.squished:
            pygame.draw.ellipse(s, (200, 220, 255, 180), (2, 30, 20, 6))
        else:
            pygame.draw.ellipse(s, (200, 220, 255, 180), (2, 0, 20, 22))
            pygame.draw.rect(s, (200, 220, 255, 180), (2, 12, 20, 14))
            # Wispy bottom cutouts (transparent)
            pygame.draw.polygon(s, (0, 0, 0, 0), [(2, 26), (6, 36), (10, 26)])
            pygame.draw.polygon(s, (0, 0, 0, 0), [(10, 26), (14, 36), (18, 26)])
            pygame.draw.polygon(s, (0, 0, 0, 0), [(18, 26), (22, 36), (24, 26)])
            # Eyes
            pygame.draw.ellipse(s, (32, 48, 160, 220), (6, 10, 5, 7))
            pygame.draw.ellipse(s, (32, 48, 160, 220), (13, 10, 5, 7))

        surface.blit(s, (x, y))

class Bat(Monster):
    def __init__(self, x, y, scroll_speed_ref):
        super().__init__(x, y, scroll_speed_ref)
        self.width = 32
        self.height = 16
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.score_value = 200
        self.wing_timer = 0
        self.swipe_timer = 0
        self.swoop_target_y = float(GROUND_Y - 20)   # swoops all the way to near-ground
        self.hang_time = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y) - self.height, self.width, self.height)

    def update(self, scroll_speed):
        super().update(scroll_speed)
        self.hang_time += 1
        self.wing_timer = self.hang_time % 25 >= 12
        self.swipe_timer = self.hang_time % 2 >= 1

        if self.hang_time > 60:
            swoop_phase = (self.hang_time - 60) * 0.04
            amplitude = self.swoop_target_y - (GROUND_Y - 160)   # full range from top to bottom
            self.y = self.swoop_target_y - amplitude * abs(math.cos(swoop_phase))

            if abs(self.y - self.swoop_target_y) < 40:
                self.y = self.swoop_target_y

    def draw(self, surface):
        x = int(self.x)
        y = int(self.y) - self.height
        s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        if self.squished:
            pygame.draw.rect(s, (40, 20, 64), (0, 10, 32, 6))
        else:
            # Wings
            if self.wing_timer:
                pygame.draw.polygon(s, (80, 40, 120), [(4, 12), (12, 4), (12, 10)])
                pygame.draw.polygon(s, (80, 40, 120), [(28, 12), (20, 4), (20, 10)])
            else:
                pygame.draw.polygon(s, (80, 40, 120), [(0, 14), (12, 4), (12, 10)])
                pygame.draw.polygon(s, (80, 40, 120), [(32, 14), (20, 4), (20, 10)])
            # Body
            pygame.draw.rect(s, (40, 20, 64), (12, 4, 8, 10))
            # Ears
            pygame.draw.polygon(s, (40, 20, 64), [(13, 4), (11, 0), (15, 4)])
            pygame.draw.polygon(s, (40, 20, 64), [(19, 4), (21, 0), (17, 4)])
            # Eyes
            pygame.draw.rect(s, (255, 50, 50), (13, 6, 2, 2))
            pygame.draw.rect(s, (255, 50, 50), (17, 6, 2, 2))

        surface.blit(s, (x, y))

class Imp(Monster):
    def __init__(self, x, y, scroll_speed_ref):
        super().__init__(x, y, scroll_speed_ref)
        self.width = 20
        self.height = 24
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.score_value = 250
        self.hop_timer = 40
        self.hop_frame = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y) - self.height, self.width, self.height)

    def update(self, scroll_speed):
        super().update(scroll_speed)
        self.hop_timer -= 1
        if self.hop_timer <= 0:
            self.vel_y = -10
            self.hop_timer = 40
            self.hop_frame = 1
        else:
            self.hop_frame = 0

        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        self.y += self.vel_y
        self.x += self.vel_x

        if self.y >= GROUND_Y:
            self.y = float(GROUND_Y)
            self.vel_y = 0.0
        else:
            self.y = min(SCREEN_H, self.y)

    def draw(self, surface):
        x = int(self.x)
        y = int(self.y) - self.height   # screen top-left of sprite
        s = pygame.Surface((self.width, self.height if not self.squished else 6), pygame.SRCALPHA)

        if self.squished:
            pygame.draw.rect(s, CASSOCK_RED, (2, 0, 16, 4))
        else:
            # Body
            pygame.draw.rect(s, CASSOCK_RED, (4, 8, 12, 14))
            pygame.draw.rect(s, CASSOCK_DARK, (4, 8, 2, 14))
            # Tail
            pygame.draw.polygon(s, CASSOCK_RED, [(4, 18), (0, 22), (2, 14)])
            pygame.draw.rect(s, (255, 100, 30), (0, 22, 3, 3))
            # Head
            pygame.draw.rect(s, CASSOCK_RED, (5, 0, 10, 10))
            # Horns
            pygame.draw.polygon(s, (255, 160, 40), [(5, 0), (3, -4), (8, 0)])
            pygame.draw.polygon(s, (255, 160, 40), [(15, 0), (17, -4), (12, 0)])
            # Eyes
            pygame.draw.rect(s, (255, 208, 0), (7, 4, 2, 3))
            pygame.draw.rect(s, (255, 208, 0), (11, 4, 2, 3))
            # Feet
            pygame.draw.rect(s, (128, 32, 0), (5, 22, 4, 3))
            pygame.draw.rect(s, (128, 32, 0), (11, 22, 4, 3))
            # Hop frame shift
            if self.hop_frame == 1:
                pygame.draw.rect(s, CASSOCK_RED, (1, 5, 10, 10))

        surface.blit(s, (x, y))