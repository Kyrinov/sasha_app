import pygame
from constants import *
from sprites import *
import world

class UI:
    def __init__(self):
        self.frame_count = 0
        self.flashing_timer = 0

    def draw_hud(self, surface, score, lives):
        self.frame_count += 1

        SCORE_TEXT_X = 10
        SCORE_TEXT_Y = 10
        SCORE_SCALE = 2

        pygame.draw.rect(surface, (30, 40, 60), (SCORE_TEXT_X, SCORE_TEXT_Y - 24, 4 * 2 * 7 + 4 * 2, 14 * 2))
        draw_pixel_text(surface, "SCORE", SCORE_TEXT_X, SCORE_TEXT_Y, SCORE_SCALE, WHITE)
        draw_pixel_text(surface, f"{score:05d}", SCORE_TEXT_X + 4 * 2 * 6 + 4 * 2 + 2, SCORE_TEXT_Y, SCORE_SCALE, WHITE)

        LIVES_X = SCREEN_W - 15
        LIVES_Y = 10
        for i in range(lives):
            HEART_SIZE = 12
            draw_heart(surface, LIVES_X - i * (HEART_SIZE + 4), LIVES_Y, HEART_SIZE)

    def draw_menu(self, surface, frame):
        self.frame_count += 1
        surface.fill(DEEP_NIGHT)

        TITLE_SCALE = 5
        TITLE = "SASHA"
        TITLE_W = len(TITLE) * 10 * TITLE_SCALE
        draw_pixel_text(surface, TITLE, SCREEN_W // 2 - TITLE_W // 2, 140, TITLE_SCALE, (255, 200, 100))

        SUBTITLE_SCALE = 2
        SUBTITLE = "CATHEDRAL DEFENDER"
        SUBTITLE_W = len(SUBTITLE) * 6 * SUBTITLE_SCALE
        draw_pixel_text(surface, SUBTITLE, SCREEN_W // 2 - SUBTITLE_W // 2, 190, SUBTITLE_SCALE, STONE_LIGHT)

        PROMPT_SCALE = 2
        FLASH_TEXT = (self.frame_count // 20) % 2 == 0
        if FLASH_TEXT:
            PROMPT = "PRESS SPACE TO BEGIN"
            PROMPT_W = len(PROMPT) * 4 * PROMPT_SCALE
            draw_pixel_text(surface, PROMPT, SCREEN_W // 2 - PROMPT_W // 2, 240, PROMPT_SCALE, WHITE)

        # Draw candles
        candle_time = int(self.frame_count % 40 / 15)
        world.World.draw_candle(surface, 150, 410, candle_time)
        world.World.draw_candle(surface, SCREEN_W - 120, 410, 1 - candle_time)

    def draw_game_over(self, surface, score, high_score):
        self.flashing_timer += 1

        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        # "GAME OVER" centered, scale 4
        go_text = "GAME OVER"
        go_w = len(go_text) * 6 * 4
        draw_pixel_text(surface, go_text, SCREEN_W // 2 - go_w // 2, 150, 4, (255, 50, 50))

        score_text = f"SCORE  {score:05d}"
        hi_text = f"BEST   {high_score:05d}"
        line_w = len(score_text) * 6 * 2
        draw_pixel_text(surface, score_text, SCREEN_W // 2 - line_w // 2, 260, 2, WHITE)
        draw_pixel_text(surface, hi_text, SCREEN_W // 2 - line_w // 2, 290, 2, STONE_GOLD)

        draw_pixel_text(surface, "R  RESTART", SCREEN_W // 2 - 10 * 6, 350, 2, WHITE)
        draw_pixel_text(surface, "Q  QUIT", SCREEN_W // 2 - 7 * 6, 380, 2, WHITE)