# OpenCode Implementation Guide — GLM4.7-FLASH Instructions

## Your Role

You are the **implementer**. The senior developer (Claude) has designed the full game architecture, pixel art specifications, and task breakdown. Your job is to write clean, working Python code following those specs exactly.

---

## How to Work

1. **Read first:** Before writing any code, read these docs in order:
   - `/home/charles/Sasha_app/SPEC.md`
   - `/home/charles/Sasha_app/docs/GAME_DESIGN.md`
   - `/home/charles/Sasha_app/docs/ARCHITECTURE.md`
   - `/home/charles/Sasha_app/docs/PIXEL_ART.md`
   - `/home/charles/Sasha_app/docs/TASKS.md`

2. **Implement tasks in order:** Task 1 → Task 2 → ... → Task 12

3. **Write ALL code in `src/`:** Never write code to the project root.

4. **No external files:** All art is drawn with pygame.draw. No `.png`, `.wav`, `.ttf` files.

---

## Critical Rules

```
✅ DO:
  - Follow ARCHITECTURE.md class structures exactly
  - Use constants from constants.py (never hardcode numbers inline)
  - Keep files under 300 lines
  - Comment non-obvious logic
  - Use float for physics values, int for drawing
  - Test imports: each file should be importable without errors

❌ DO NOT:
  - Import anything other than pygame and Python stdlib
  - Create files outside src/
  - Skip the pixel font — it's required for the HUD
  - Use pygame.font.SysFont() — use the pixel font system
  - Hardcode colors — use constants from constants.py
```

---

## Common Pitfalls to Avoid

### 1. Player rect vs foot position
```python
# WRONG:
player.y is the top of the player
pygame.draw.rect(surface, color, (player.x, player.y, ...))

# CORRECT per spec:
# player.y is the BOTTOM (foot level)
# player.rect property handles conversion:
@property
def rect(self):
    return pygame.Rect(int(self.x), int(self.y) - PLAYER_H, PLAYER_W, PLAYER_H)
```

### 2. Monster scrolling
```python
# WRONG: move monster at fixed speed
self.x -= 3

# CORRECT: monster moves at world scroll speed PLUS its own velocity
def update(self):
    self.x -= (self.scroll_speed_ref + self.vel_x)
    # self.scroll_speed_ref is a reference to world.scroll_speed (float)
```

### 3. Stomp vs damage collision
```python
# Check stomp FIRST, then damage. Order matters!
def check_collisions(self):
    for monster in self.monsters:
        if monster.squished or not monster.alive:
            continue
        if check_stomp(self.player, monster):
            monster.squish()
            self.player.bounce()
            self.score += monster.score_value
        elif self.player.rect.colliderect(monster.rect):
            if self.player.invincible <= 0:
                self.player.hit()
                self.lives -= 1
                if self.lives <= 0:
                    self.state = "game_over"
```

### 4. Ghost drawing with alpha
```python
# CORRECT approach for ghost translucency:
def draw_ghost(surface, x, y, frame):
    ghost_surf = pygame.Surface((24, 36), pygame.SRCALPHA)
    # ... draw onto ghost_surf with RGBA colors ...
    surface.blit(ghost_surf, (x, y))
```

### 5. Modifying list while iterating
```python
# WRONG:
for monster in self.monsters:
    if not monster.alive:
        self.monsters.remove(monster)  # BAD!

# CORRECT:
self.monsters = [m for m in self.monsters if m.alive]
```

### 6. Scroll offset for background layers
```python
# Parallax scroll:
# Layer with factor 0.4 scrolls 40% as fast as the world
# Tile it so it wraps:
tile_w = 200
offset = int(self.scroll_x * 0.4) % tile_w
for i in range(-1, SCREEN_W // tile_w + 2):
    draw_element_at(surface, i * tile_w - offset, y)
```

---

## File Creation Sequence

Create files in this exact order (each file may import the previous):

```
1. src/constants.py    ← no imports from project
2. src/sprites.py      ← imports from constants only
3. src/world.py        ← imports from constants, sprites
4. src/player.py       ← imports from constants, sprites
5. src/monster.py      ← imports from constants, sprites
6. src/ui.py           ← imports from constants, sprites
7. src/game.py         ← imports from ALL above modules
8. src/main.py         ← imports from game only
```

---

## Testing After Each Task

After each task, mentally verify:
- No import errors
- No NameError (all variables defined before use)
- No infinite loops in update()
- pygame.Rect objects used correctly (left, top, width, height)
- No list mutation during iteration

---

## Pixel Font Implementation

The pixel font is critical. Here is a starter template:

```python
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
    '!': ["00100","00100","00100","00100","00100","00000","00100"],
}

def draw_pixel_text(surface, text, x, y, scale=2, color=(255,255,255)):
    cursor_x = x
    for char in text.upper():
        if char not in PIXEL_FONT:
            cursor_x += (5 + 1) * scale
            continue
        rows = PIXEL_FONT[char]
        for row_i, row in enumerate(rows):
            for col_i, pixel in enumerate(row):
                if pixel == '1':
                    pygame.draw.rect(
                        surface, color,
                        (cursor_x + col_i * scale,
                         y + row_i * scale,
                         scale, scale)
                    )
        cursor_x += (5 + 1) * scale  # 5 wide + 1 gap
```

---

## Game Loop Template

Here is the core game loop structure for `game.py`:

```python
def run(self):
    self.start_game()  # initialize to menu
    while True:
        dt = self.clock.tick(FPS)
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()

        if self.state == "menu":
            self._update_menu(events)
            self._draw_menu()
        elif self.state == "playing":
            self._update_playing(keys, events)
            self._draw_playing()
        elif self.state == "game_over":
            self._update_game_over(events)
            self._draw_game_over()

        pygame.display.flip()
```

---

## 🚨 Additional Pitfalls (found in current implementation)

### 7. Local surface coordinates — THE most common bug in this codebase

When drawing a sprite onto a temp surface, ALL coordinates must be relative to the surface, not the screen.

```python
# WRONG — draws outside the surface, sprite is invisible:
surf = pygame.Surface((24, 48), pygame.SRCALPHA)
foot_x = 150  # screen position
pygame.draw.rect(surf, RED, (foot_x + 2, foot_y - 10, 8, 6))  # at pixel 152 on a 24px surface!

# CORRECT — use local coords, blit at screen position:
surf = pygame.Surface((24, 48), pygame.SRCALPHA)
pygame.draw.rect(surf, RED, (2, 38, 8, 6))   # local: 2 from left, 38 from top of 48px surface
surface.blit(surf, (foot_x, foot_y - 48))    # blit at screen position
```

**Rule:** Inside any draw function that creates a `pygame.Surface`, use `(0,0)` as the top-left.
If the original code uses `temp_x + N`, write just `N`. If it uses `foot_y - N`, write `48 - N` (for a 48px tall surface).

### 8. Monster.update() must accept scroll_speed

```python
# CORRECT — base class and ALL subclasses:
def update(self, scroll_speed):
    self.x -= (scroll_speed + self.vel_x)
    ...

# Call site in game.py:
monster.update(self.scroll_speed)
```

### 9. Ghost/Bat movement — no custom math with potential domain errors

Ghost floating: use `math.sin()`. Bat swooping: use `math.sin()`. Never use `**0.5` on a value that could go negative.

```python
# Ghost:
self.float_angle += 0.05
self.y = base_y + math.sin(self.float_angle) * 30

# Bat swoop:
self.y = self.swoop_target_y + math.sin(swoop_phase) * 60
```

### 10. Never call play_music() or play() in a per-frame update function

Audio calls in `handle_menu()` or any function called 60 times/second will spam the mixer.
Play music once when entering a state, not every frame.

### 11. Never use pygame.time.delay() in game logic

`pygame.time.delay()` freezes the entire process including the event loop and display.
For death effects, play the sound and let it play asynchronously — don't wait for it.

### 12. Monster removal — use list comprehension, not remove() inside loop

```python
# CORRECT — after updating all monsters:
self.monsters = [m for m in self.monsters if m.alive and m.x > -100]
```

---

## When You Finish

After completing the bug fix pass:
1. Run: `python3 /home/charles/Sasha_app/src/main.py`
2. Verify game launches to menu screen with visible candles
3. Verify Sasha sprite is visible (red cassock figure)
4. Verify monsters appear and can be stomped (score increases)
5. Verify lives tick down when touched from the side
6. Verify game over screen shows correct score
7. Update this file with a note: `## BUG FIX COMPLETE — [date]`
