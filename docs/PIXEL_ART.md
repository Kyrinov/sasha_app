# Pixel Art Specifications — Sasha: Cathedral Defender

All graphics are drawn programmatically using `pygame.draw`. No image files.
Coordinates below are **relative to sprite origin** (top-left of bounding box) unless stated otherwise.

The `draw_*` functions in `sprites.py` receive `(surface, x, y, ...)` where `x, y` is the **top-left** of the sprite's bounding box — **except** `draw_sasha` which receives the **bottom-left** foot position for easier ground alignment.

---

## Color Reference

```python
from constants import *

# For convenient local use in sprites.py:
R = pygame.Rect  # shorthand
```

---

## 1. Sasha Sprite (24 × 48 px)

`draw_sasha(surface, foot_x, foot_y, state, frame, facing_right)`

Where `foot_x, foot_y` is the bottom-left of the sprite.
Top-left = `(foot_x, foot_y - 48)`

```
Draw order (back to front):

SHOES (always drawn first — bottom layer):
  Left shoe:   rect at (foot_x + 1,  foot_y - 6,  w=9,  h=6),  color=SHOE
  Right shoe:  rect at (foot_x + 14, foot_y - 6,  w=9,  h=6),  color=SHOE

CASSOCK BODY:
  Main body:   rect at (foot_x + 0,  foot_y - 44, w=24, h=38),  color=CASSOCK_RED
  Left shadow: rect at (foot_x + 0,  foot_y - 44, w=3,  h=38),  color=CASSOCK_DARK
  Right shadow:rect at (foot_x + 21, foot_y - 44, w=3,  h=38),  color=CASSOCK_DARK

CASSOCK HEM (decorative scalloped bottom edge):
  Draw 3 triangles using pygame.draw.polygon:
    Triangle 1: [(foot_x+1, foot_y-6), (foot_x+7,  foot_y-13), (foot_x+13, foot_y-6)]  color=CASSOCK_DARK
    Triangle 2: [(foot_x+7, foot_y-6), (foot_x+12, foot_y-13), (foot_x+17, foot_y-6)]  color=CASSOCK_DARK
    NOTE: triangles add decorative shadow to the hem only

COLLAR:
  rect at (foot_x + 5, foot_y - 45, w=14, h=4),  color=COLLAR

HEAD:
  rect at (foot_x + 6, foot_y - 48, w=12, h=12), color=SKIN

HAIR:
  rect at (foot_x + 6, foot_y - 48, w=12, h=4),  color=HAIR
  rect at (foot_x + 6, foot_y - 48, w=2,  h=7),  color=HAIR  (left sideburn)
  rect at (foot_x + 16,foot_y - 48, w=2,  h=7),  color=HAIR  (right sideburn)

EYES:
  Left eye:  rect at (foot_x + 8,  foot_y - 40, w=2, h=2), color=BLACK
  Right eye: rect at (foot_x + 14, foot_y - 40, w=2, h=2), color=BLACK

WALK ANIMATION (frame 1 only — slight leg shift):
  Draw small foot shift: move left shoe 1px left, right shoe 1px right

JUMP STATE:
  Raise arms: draw two arm lines
    Left arm:  line from (foot_x+2, foot_y-30) to (foot_x-3, foot_y-38), width=3, color=CASSOCK_RED
    Right arm: line from (foot_x+22,foot_y-30) to (foot_x+27,foot_y-38), width=3, color=CASSOCK_RED

FACING LEFT (flip_x):
  Mirror all x coordinates: new_x = (foot_x + PLAYER_W) - (orig_x - foot_x) - element_width
  Simplest approach: draw to a temp surface, then blit with flip=True
```

**Squish not applicable to player.**

---

## 2. Gargoyle Sprite (32 × 32 px)

`draw_gargoyle(surface, x, y, squished)`

`x, y` = top-left of bounding box.

```
NORMAL STATE:

BODY (crouched stone form):
  Main body:      rect at (x+6,  y+10, w=20, h=18), color=STONE_MID   (#787888)
  Body shadow L:  rect at (x+6,  y+10, w=3,  h=18), color=STONE_DARK  (#404048)
  Body shadow R:  rect at (x+23, y+10, w=3,  h=18), color=STONE_DARK

WINGS (flanking body):
  Left wing top:  polygon [(x+0,y+28),(x+6,y+10),(x+6,y+28)], color=STONE_DARK
  Right wing top: polygon [(x+32,y+28),(x+26,y+10),(x+26,y+28)], color=STONE_DARK

HEAD:
  Head block:     rect at (x+9,  y+3,  w=14, h=12), color=STONE_MID
  Head shadow:    rect at (x+9,  y+3,  w=2,  h=12), color=STONE_DARK

HORNS:
  Left horn:  polygon [(x+9,y+3),(x+7,y-4),(x+12,y+3)],  color=STONE_DARK
  Right horn: polygon [(x+23,y+3),(x+25,y-4),(x+20,y+3)], color=STONE_DARK

EYES (glowing red):
  Left eye:   rect at (x+11, y+7, w=3, h=3), color=(204,0,0)
  Right eye:  rect at (x+18, y+7, w=3, h=3), color=(204,0,0)

FEET (clawed):
  Left foot:  rect at (x+8,  y+28, w=5, h=4), color=STONE_DARK
  Middle:     rect at (x+14, y+28, w=4, h=4), color=STONE_DARK
  Right foot: rect at (x+19, y+28, w=5, h=4), color=STONE_DARK

SQUISHED STATE (squished=True):
  Flatten the sprite: scale all y-components toward the bottom
  Body:      rect at (x+4, y+26, w=24, h=6),  color=STONE_MID
  Eyes:      rect at (x+10,y+24, w=3,  h=3),  color=(204,0,0)
  Right eye: rect at (x+19,y+24, w=3,  h=3),  color=(204,0,0)
  Stars (optional): 4 small white rects spiraling out from center
```

---

## 3. Ghost Sprite (24 × 36 px)

`draw_ghost(surface, x, y, frame)`

```
Use a dedicated Surface with per-pixel alpha for translucency:
  ghost_surf = pygame.Surface((24, 36), pygame.SRCALPHA)
  Draw onto ghost_surf, then blit to main surface.

BODY (teardrop shape):
  Top oval:   ellipse at ghost_surf rect (2, 0, 20, 22), color=(200,220,255,180)  # RGBA
  Lower body: rect at (2, 12, 20, 14), color=(200,220,255,180)

WISPY BOTTOM (jagged):
  3 upward triangles cut from the bottom:
  polygon [(2,26),(6,36),(10,26)],  color=(0,0,0,0)  — transparent cutouts
  polygon [(10,26),(14,36),(18,26)], color=(0,0,0,0)
  polygon [(18,26),(22,36),(24,26)], color=(0,0,0,0)
  Alternative: just draw 3 downward white triangles:
  polygon [(2,26),(6,32),(10,26)],  color=(200,220,255,160)
  polygon [(10,26),(14,32),(18,26)], color=(200,220,255,160)
  polygon [(18,26),(22,32),(24,26)], color=(200,220,255,160)

EYES:
  Left eye:  ellipse at (6, 10, 5, 7),  color=(32,48,160,220)
  Right eye: ellipse at (13, 10, 5, 7), color=(32,48,160,220)

FRAME ANIMATION (frame 0 vs frame 1):
  frame 0: no change
  frame 1: shift wispy bottom up by 2px (ghost "breathing" effect)

Blit ghost_surf to main surface at (x, y).
```

---

## 4. Bat Sprite (32 × 16 px)

`draw_bat(surface, x, y, frame)`

```
BODY (central):
  body: rect at (x+12, y+4, w=8, h=10), color=(40,20,64)   # BAT_DARK

LEFT WING:
  frame 0 (wings spread):
    polygon [(x+0,y+14),(x+12,y+4),(x+12,y+10)], color=(80,40,120)
  frame 1 (wings slightly folded):
    polygon [(x+4,y+12),(x+12,y+4),(x+12,y+10)], color=(80,40,120)

RIGHT WING (mirror of left):
  frame 0: polygon [(x+32,y+14),(x+20,y+4),(x+20,y+10)], color=(80,40,120)
  frame 1: polygon [(x+28,y+12),(x+20,y+4),(x+20,y+10)], color=(80,40,120)

EARS:
  Left ear:  polygon [(x+13,y+4),(x+11,y+0),(x+15,y+4)], color=(40,20,64)
  Right ear: polygon [(x+19,y+4),(x+21,y+0),(x+17,y+4)], color=(40,20,64)

EYES:
  Left eye:  rect at (x+13, y+6, w=2, h=2), color=(255,50,50)
  Right eye: rect at (x+17, y+6, w=2, h=2), color=(255,50,50)
```

---

## 5. Imp Sprite (20 × 24 px)

`draw_imp(surface, x, y, frame, squished)`

```
NORMAL STATE:

BODY:
  Main body: rect at (x+4, y+8,  w=12, h=14), color=(200,56,16)  # IMP_RED
  Shadow L:  rect at (x+4, y+8,  w=2,  h=14), color=(128,32,0)   # dark red

TAIL:
  polygon [(x+4,y+18),(x+0,y+22),(x+2,y+14)], color=(200,56,16)
  Tail tip:  rect at (x+0, y+22, w=3, h=3),   color=(255,100,30)

HEAD:
  rect at (x+5, y+1, w=10, h=10), color=(200,56,16)

HORNS:
  Left horn:  polygon [(x+5,y+1),(x+3,y-4),(x+8,y+1)],  color=(255,160,40)
  Right horn: polygon [(x+15,y+1),(x+17,y-4),(x+12,y+1)], color=(255,160,40)

EYES:
  Left eye:  rect at (x+7, y+4, w=2, h=3), color=(255,208,0)  # yellow
  Right eye: rect at (x+11,y+4, w=2, h=3), color=(255,208,0)

FEET:
  Left:  rect at (x+5,  y+22, w=4, h=3), color=(128,32,0)
  Right: rect at (x+11, y+22, w=4, h=3), color=(128,32,0)

HOP ANIMATION (frame 1 = mid-hop):
  frame 1: shift body/head 3px up (simulate hop peak)

SQUISHED STATE:
  rect at (x+2, y+18, w=16, h=6), color=(200,56,16)
  Eyes become Xs: 4 tiny dark rects
```

---

## 6. Background — Cathedral Interior

`draw_background(surface, scroll_x)`

### Layer 0: Void Ceiling
```
Full screen rect: (0, 0, 800, 480), color=DEEP_NIGHT
Gradient suggestion: draw 8 horizontal bands from (15,10,30) to (30,20,55)
  for i in range(8):
    band_y = i * 60
    shade = (15 + i*2, 10 + i*1, 30 + i*3)
    pygame.draw.rect(surface, shade, (0, band_y, 800, 60))
```

### Layer 1: Far Stone Walls (parallax 0.2)
```
Stone block grid — tile pattern:
  tile_w = 48, tile_h = 32
  offset_x = int(scroll_x * 0.2) % tile_w
  Draw rows from y=60 to y=400:
    for col in range(-1, 18):
      for row in range(0, 11):
        bx = col * tile_w - offset_x
        by = row * tile_h + 60
        pygame.draw.rect(surface, STONE_MID, (bx, by, tile_w-1, tile_h-1))
        pygame.draw.rect(surface, STONE_DARK, (bx, by, tile_w-1, 2))  # top shadow
        pygame.draw.rect(surface, STONE_DARK, (bx, by, 2, tile_h-1))  # left shadow
```

### Layer 2: Gothic Arches (parallax 0.4, drawn over stone)
```
Arches are tall, spaced every 200px (parallax-scrolled).
offset_x = int(scroll_x * 0.4) % 200

For each arch position (x = -200 to 1000, step 200):
  arch_x = x - offset_x
  arch_y = 80
  arch_w = 120
  arch_h = 200

  # Two vertical pillars
  pygame.draw.rect(surface, STONE_LIGHT, (arch_x,    arch_y, 18, arch_h))  # left pillar
  pygame.draw.rect(surface, STONE_LIGHT, (arch_x+102, arch_y, 18, arch_h)) # right pillar

  # Pointed arch (approximate with rectangles + circle top):
  # Arch span between pillars
  inner_x = arch_x + 18
  inner_w = 84
  # Rectangular lower section:
  pygame.draw.rect(surface, DEEP_NIGHT, (inner_x, arch_y + 60, inner_w, arch_h - 60))
  # Rounded/pointed top (use a series of rects to fake a pointed arch):
  # Draw stacked rects narrowing to a point
  for step in range(12):
    rw = inner_w - step * 6
    rx = inner_x + step * 3
    pygame.draw.rect(surface, DEEP_NIGHT, (rx, arch_y + 8 + step * 4, rw, 4))
```

### Layer 3: Stained Glass Windows (parallax 0.5)
```
Windows appear inside some arches. Draw colorful grid pattern.
window_w = 60, window_h = 80, placed centered in arch opening.

Draw a 3×4 grid of colored panes:
  colors = [STAINED_RED, STAINED_BLUE, STAINED_GOLD, STAINED_GREEN, STAINED_BLUE, STAINED_RED,
            STAINED_GOLD, STAINED_RED, STAINED_BLUE, STAINED_GREEN, STAINED_RED, STAINED_GOLD]
  pane_w = window_w // 3
  pane_h = window_h // 4
  for row in range(4):
    for col in range(3):
      px = window_x + col * pane_w
      py = window_y + row * pane_h
      pygame.draw.rect(surface, colors[row*3+col], (px+1, py+1, pane_w-2, pane_h-2))
      pygame.draw.rect(surface, STONE_DARK, (px, py, pane_w, 2))   # lead lines H
      pygame.draw.rect(surface, STONE_DARK, (px, py, 2, pane_h))   # lead lines V
```

### Layer 4: Candles (parallax 0.6)
```
draw_candle(surface, x, y, frame):
  # Candle body
  pygame.draw.rect(surface, (220,215,200), (x+2, y, w=8, h=20))        # white wax
  pygame.draw.rect(surface, (180,175,160), (x+2, y, w=2, h=20))        # left shadow

  # Flame (frame 0 vs 1 for flicker):
  if frame == 0:
    pygame.draw.rect(surface, CANDLE_GLOW,  (x+3, y-10, w=6, h=10))   # orange base
    pygame.draw.rect(surface, CANDLE_FLAME, (x+4, y-14, w=4, h=6))    # yellow tip
  else:
    pygame.draw.rect(surface, CANDLE_GLOW,  (x+4, y-9,  w=5, h=9))    # flickered
    pygame.draw.rect(surface, CANDLE_FLAME, (x+5, y-13, w=3, h=5))    # tip

  # Glow (soft — draw a larger semi-transparent circle if using alpha surface):
  # Simple: draw 3 concentric rects with decreasing orange alpha
  # Or skip glow for simplicity.
```

---

## 7. Ground Floor

`draw_ground(surface, scroll_x)`

```
Ground block: full width, from y=GROUND_Y to y=480
Main fill:    rect (0, GROUND_Y, 800, 480-GROUND_Y), color=STONE_DARK

Stone tile pattern (scrolling):
  tile_w = 40
  offset_x = int(scroll_x) % tile_w
  for col in range(-1, 22):
    tx = col * tile_w - offset_x
    # Tile top edge highlight
    pygame.draw.rect(surface, STONE_LIGHT, (tx, GROUND_Y, tile_w-2, 3))
    # Tile top face
    pygame.draw.rect(surface, STONE_MID,   (tx, GROUND_Y+3, tile_w-2, 10))
    # Vertical mortar line
    pygame.draw.rect(surface, MORTAR, (tx + tile_w - 2, GROUND_Y, 2, 480 - GROUND_Y))
```

---

## 8. Platforms

`draw_platform(surface, x, y, width)`

```
# Stone ledge
pygame.draw.rect(surface, STONE_LIGHT, (x, y,   width, 3))   # top highlight
pygame.draw.rect(surface, STONE_MID,   (x, y+3, width, 6))   # face
pygame.draw.rect(surface, STONE_DARK,  (x, y+9, width, 3))   # underside shadow
# Crack detail
pygame.draw.rect(surface, MORTAR, (x + width//3, y+3, 2, 4))
```

---

## 9. Pixel Font (draw_pixel_text)

Use a minimal inline pixel font. Each character is 5×7 pixels.

```python
def draw_pixel_text(surface, text, x, y, scale=2, color=WHITE):
    """
    Draw text using the PIXEL_FONT dict.
    Each character is a list of strings, '1' = filled pixel, '0' = empty.
    scale: pixel size multiplier (2 = each pixel is a 2×2 block)
    """
```

Define `PIXEL_FONT` dict in `sprites.py` with characters: A-Z, 0-9, colon, hyphen, space.
Each character: list of 7 strings, each 5 chars wide.

Example:
```python
PIXEL_FONT = {
    'A': ["01110",
          "10001",
          "10001",
          "11111",
          "10001",
          "10001",
          "10001"],
    '0': ["01110",
          "10011",
          "10101",
          "11001",
          "10001",
          "10001",
          "01110"],
    # ... all needed chars
    ' ': ["00000"] * 7,
    ':': ["00000",
          "00100",
          "00000",
          "00000",
          "00100",
          "00000",
          "00000"],
}
```

Implement full A–Z uppercase and 0–9. Needed characters: A B C D E F G H I J K L M N O P Q R S T U V W X Y Z 0 1 2 3 4 5 6 7 8 9 SPACE : - !

---

## 10. Heart Icon (lives display)

```python
def draw_heart(surface, x, y, size=12):
    """Draw a pixel heart icon at (x, y)."""
    # Two circles for top bumps
    pygame.draw.circle(surface, (220, 30, 50), (x + size//4, y + size//4), size//4)
    pygame.draw.circle(surface, (220, 30, 50), (x + 3*size//4, y + size//4), size//4)
    # Triangle for bottom point
    pygame.draw.polygon(surface, (220, 30, 50), [
        (x, y + size//3),
        (x + size, y + size//3),
        (x + size//2, y + size)
    ])
```

---

## Drawing Priority Summary

```
Layer z-order (lowest = drawn first = behind):
  z=0  Background gradient (sky/ceiling)
  z=1  Far stone walls (parallax 0.2)
  z=2  Gothic arches (parallax 0.4)
  z=3  Stained glass windows (parallax 0.5)
  z=4  Background candles (parallax 0.6)
  z=5  Ground floor
  z=6  Platforms
  z=7  Monsters (back to front)
  z=8  Player (Sasha)
  z=9  UI/HUD (always on top)
```
