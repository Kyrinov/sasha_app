import pygame
from constants import *

PIXEL_FONT = {
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01111","10000","10000","10000","10000","10000","01111"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01111","10000","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["11111","00100","00100","00100","00100","00100","11111"],
    'J': ["11111","00010","00010","00010","00010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10001","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","01010","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00010","00100","01000","11111"],
    '3': ["11111","00001","00010","00110","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","10000","11110","00001","00001","11110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    ':': ["00000","00100","00000","00000","00100","00000","00000"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '!': ["00100","00100","00100","00100","00100","00000","00100"]
}

def draw_pixel_text(surface, text, x, y, scale=2, color=WHITE):
    font_dict = PIXEL_FONT
    chars = list(text)
    total_width = 0
    for char in chars:
        char_width = 6 * scale
        total_width += char_width + 4
    if chars[-1] == ' ':
        total_width -= 4

    current_x = x
    current_y = y

    for char in chars:
        if char == ' ':
            current_x += 5 * scale + 2
            continue
        if char not in font_dict:
            continue
        char_data = font_dict[char]
        for row in range(7):
            for col in range(5):
                if char_data[row][col] == '1':
                    rect = pygame.Rect(
                        current_x + col * scale,
                        current_y + row * scale,
                        scale,
                        scale
                    )
                    pygame.draw.rect(surface, color, rect)
        current_x += 6 * scale + 4

def draw_heart(surface, x, y, size=12):
    pygame.draw.circle(surface, (220, 30, 50), (x + size//4, y + size//4), size//4)
    pygame.draw.circle(surface, (220, 30, 50), (x + 3*size//4, y + size//4), size//4)
    pygame.draw.polygon(surface, (220, 30, 50), [
        (x, y + size//3),
        (x + size, y + size//3),
        (x + size//2, y + size)
    ])

def draw_sasha(surface, foot_x, foot_y, state, frame, facing_right):
    temp_surf = pygame.Surface((24, 48), pygame.SRCALPHA)

    # Shoes (at local y=42, height 6 → bottom of 48px surface)
    pygame.draw.rect(temp_surf, SHOE, pygame.Rect(1, 42, 9, 6))
    pygame.draw.rect(temp_surf, SHOE, pygame.Rect(14, 42, 9, 6))

    # Cassock body (local y=4, height 38)
    pygame.draw.rect(temp_surf, CASSOCK_RED, pygame.Rect(0, 4, 24, 38))
    pygame.draw.rect(temp_surf, CASSOCK_DARK, pygame.Rect(0, 4, 3, 38))
    pygame.draw.rect(temp_surf, CASSOCK_DARK, pygame.Rect(21, 4, 3, 38))

    # Hem triangles
    pygame.draw.polygon(temp_surf, CASSOCK_DARK, [(1, 42), (7, 35), (13, 42)])
    pygame.draw.polygon(temp_surf, CASSOCK_DARK, [(7, 42), (12, 35), (17, 42)])

    # Collar
    pygame.draw.rect(temp_surf, COLLAR, pygame.Rect(5, 3, 14, 4))

    # Head
    pygame.draw.rect(temp_surf, SKIN, pygame.Rect(6, 0, 12, 12))

    # Hair
    pygame.draw.rect(temp_surf, HAIR, pygame.Rect(6, 0, 12, 4))
    pygame.draw.rect(temp_surf, HAIR, pygame.Rect(6, 0, 2, 7))
    pygame.draw.rect(temp_surf, HAIR, pygame.Rect(16, 0, 2, 7))

    # Eyes
    pygame.draw.rect(temp_surf, BLACK, pygame.Rect(8, 8, 2, 2))
    pygame.draw.rect(temp_surf, BLACK, pygame.Rect(14, 8, 2, 2))

    # Jump arms
    if state == "jump":
        pygame.draw.line(temp_surf, CASSOCK_RED, (2, 18), (-3, 10), 3)
        pygame.draw.line(temp_surf, CASSOCK_RED, (22, 18), (27, 10), 3)

    # Walk animation — shift feet
    if frame == 1 and state == "walk":
        pygame.draw.rect(temp_surf, SHOE, pygame.Rect(0, 42, 9, 6))
        pygame.draw.rect(temp_surf, SHOE, pygame.Rect(15, 42, 9, 6))

    if facing_right:
        surface.blit(temp_surf, (foot_x, foot_y - 48))
    else:
        surface.blit(pygame.transform.flip(temp_surf, True, False), (foot_x, foot_y - 48))

def draw_rect_placeholder(surface, x, y, width, height, color, title=""):
    pygame.draw.rect(surface, color, (x, y, width, height))
    if title:
        font = pygame.font.Font(None, 24)
        text = font.render(title, True, WHITE)
        surface.blit(text, (x + 5, y + 5))

def draw_platform(surface, x, y, width):
    shadow = pygame.Surface((width, 12), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 50))
    surface.blit(shadow, (x, y))

def draw_ground(surface, scroll_x):
    shadow = pygame.Surface((800, 60), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 80))
    surface.blit(shadow, (0, GROUND_Y))

def draw_background(surface, scroll_x):
    shadow = pygame.Surface((800, 480), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 50))
    surface.blit(shadow, (0, 0))

def draw_candle(surface, x, y, frame):
    shadow = pygame.Surface((10, 30), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 50))
    surface.blit(shadow, (x, y))

def draw_pillar(surface, x, y):
    shadow = pygame.Surface((20, 200), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 50))
    surface.blit(shadow, (x, y))

def draw_arch(surface, x, y):
    shadow = pygame.Surface((120, 200), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 60))
    surface.blit(shadow, (x, y))

def draw_stained_glass_window(surface, x, y, color_set):
    shadow = pygame.Surface((60, 80), pygame.SRCALPHA)
    shadow.fill((0, 0, 0, 40))
    surface.blit(shadow, (x, y))