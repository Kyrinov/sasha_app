import pygame
from constants import *
from sprites import draw_sasha

class Player:
    def __init__(self):
        self.x = 150.0
        self.y = float(GROUND_Y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = True
        self.invincible = 0
        self.facing_right = True
        self.anim_frame = 0
        self.anim_timer = 0
        self.alive = True
        self.state = "idle"

    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_VEL
            self.on_ground = False

    def bounce(self):
        self.vel_y = STOMP_BOUNCE

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y - PLAYER_H), PLAYER_W, PLAYER_H)

    def die(self):
        self.invincible = INVINCIBILITY_FRAMES

    def hit(self):
        """Take a hit — grant invincibility frames, do not kill."""
        if self.invincible <= 0:
            self.invincible = INVINCIBILITY_FRAMES
            return True   # hit landed
        return False

    def update(self, platforms):
        self.on_ground = False  # reset each frame; collision detection sets it True
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        self.x += self.vel_x
        self.y += self.vel_y

        self.x = max(PLAYER_MIN_X, min(PLAYER_MAX_X, self.x))

        if self.y >= GROUND_Y:
            self.y = float(GROUND_Y)
            self.vel_y = 0.0
            self.on_ground = True

        for platform in platforms:
            pr = self.rect
            plat = platform.rect
            if (pr.colliderect(plat) and
                self.vel_y > 0 and
                pr.bottom - self.vel_y <= plat.top + 8):
                self.y = float(plat.top)
                self.vel_y = 0.0
                self.on_ground = True

        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = 1 - self.anim_frame

        if self.invincible > 0:
            self.invincible -= 1

        self.state = "idle"
        if self.vel_x != 0:
            self.state = "walk"
        if not self.on_ground and self.vel_y > 0:
            self.state = "fall"
        elif not self.on_ground and self.vel_y < 0:
            self.state = "jump"

    def draw(self, surface):
        if self.invincible > 0 and (self.invincible // 5) % 2 == 0:
            return
        draw_sasha(surface, int(self.x), int(self.y), self.state, self.anim_frame, self.facing_right)