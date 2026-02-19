# Technical Architecture — Sasha: Cathedral Defender

## Module Overview

```
main.py
  └── game.py (Game)
        ├── player.py (Player)
        ├── monster.py (Gargoyle, Ghost, Bat, Imp)
        ├── world.py (World)
        ├── ui.py (UI)
        └── sprites.py (all draw_* functions)

constants.py  ← imported by ALL modules
```

---

## constants.py

All global constants. Every other file imports from here.

```python
import pygame

# Display
SCREEN_W = 800
SCREEN_H = 480
FPS = 60
TITLE = "Sasha: Cathedral Defender"

# Physics
GRAVITY = 0.7
JUMP_VEL = -15
PLAYER_WALK_SPEED = 3
MAX_FALL_SPEED = 18
STOMP_BOUNCE = -10

# World
GROUND_Y = 420         # y-coordinate of top of ground floor
GROUND_HEIGHT = 60     # height of ground block to bottom of screen
INITIAL_SCROLL_SPEED = 3.0
MAX_SCROLL_SPEED = 5.0
SCROLL_ACCEL = 0.0003  # added per frame

# Player limits
PLAYER_MIN_X = 80
PLAYER_MAX_X = 300

# Player dimensions
PLAYER_W = 24
PLAYER_H = 48

# Invincibility after hit
INVINCIBILITY_FRAMES = 90

# Lives
STARTING_LIVES = 3

# Colors — cathedral palette
DEEP_NIGHT    = (15, 10, 30)
STONE_DARK    = (55, 50, 65)
STONE_MID     = (95, 88, 108)
STONE_LIGHT   = (140, 132, 155)
MORTAR        = (40, 38, 48)
STAINED_RED   = (180, 30, 30)
STAINED_BLUE  = (30, 60, 180)
STAINED_GOLD  = (200, 160, 20)
STAINED_GREEN = (30, 140, 60)
CANDLE_FLAME  = (255, 200, 50)
CANDLE_GLOW   = (180, 80, 20)
CASSOCK_RED   = (190, 10, 10)
CASSOCK_DARK  = (120, 5, 5)
CASSOCK_TRIM  = (210, 30, 30)
SKIN          = (230, 185, 140)
HAIR          = (50, 28, 8)
COLLAR        = (235, 235, 235)
SHOE          = (20, 15, 10)
WHITE         = (255, 255, 255)
BLACK         = (0, 0, 0)
```

---

## main.py

Simple entry point. No game logic here.

```python
import pygame
import sys
from game import Game
from constants import SCREEN_W, SCREEN_H, FPS, TITLE

def main():
    pygame.init()
    pygame.mixer.init()   # optional audio — catch failures
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    game = Game(screen, clock)
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
```

---

## game.py — Game Class

### Responsibilities
- Owns the state machine: `menu` → `playing` → `game_over` → `playing`
- Creates and holds Player, World, monster list
- Calls update and draw each frame
- Handles monster spawning timers
- Handles collision detection between player and monsters
- Tracks score and high score

### Class Structure

```python
class Game:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.state = "menu"
        self.score = 0
        self.high_score = 0
        self.lives = STARTING_LIVES
        self.player = None
        self.world = None
        self.monsters = []
        self.ui = UI()
        # Spawn timers
        self.spawn_timers = {
            "gargoyle": 0,
            "ghost": 0,
            "bat": 0,
            "imp": 0,
        }

    def start_game(self):
        """Reset and begin a new game."""

    def run(self):
        """Main game loop — dispatches to handle_menu / handle_playing / handle_game_over."""

    def handle_menu(self, events):
        """Process events on menu screen. SPACE/ENTER → start_game()."""

    def handle_playing(self, events):
        """Process events during play. ESC → game_over."""

    def handle_game_over(self, events):
        """R → start_game(), Q → quit."""

    def update_playing(self):
        """One frame of gameplay logic."""
        # 1. Update world (scroll, platform movement)
        # 2. Update player (physics, input)
        # 3. Update monsters (movement, animation)
        # 4. Spawn new monsters
        # 5. Check collisions
        # 6. Remove dead/off-screen monsters
        # 7. Update score

    def check_collisions(self):
        """
        For each monster in self.monsters:
          - Get player rect and monster rect
          - If rects overlap:
            - If player is falling AND player bottom is above monster's midpoint → STOMP
              → monster.squish(), player.bounce()
            - Else if player not invincible → player.hit(), self.lives -= 1
        """

    def spawn_monsters(self):
        """
        Check each spawn timer. Decrement each frame.
        When a timer hits 0, spawn that monster type at x=860 and reset timer
        to random value within that monster's spawn range.
        """

    def draw_playing(self):
        """Draw world, player, monsters, UI (in that order)."""

    def draw_menu(self):
        """Draw title screen."""

    def draw_game_over(self):
        """Draw dim overlay + game over text over the frozen game state."""
```

---

## player.py — Player Class

### Responsibilities
- Physics (gravity, jumping, horizontal movement)
- Collision with platforms from world
- Hit/invincibility state
- Animation frame tracking
- Drawing delegates to `sprites.draw_sasha()`

### Class Structure

```python
class Player:
    def __init__(self):
        self.x = 150.0          # float for smooth movement
        self.y = float(GROUND_Y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = True
        self.invincible = 0     # countdown frames
        self.facing_right = True
        self.anim_frame = 0     # 0 or 1, alternates every 8 frames
        self.anim_timer = 0
        self.alive = True
        self.state = "idle"     # "idle", "walk", "jump", "fall"

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y) - PLAYER_H, PLAYER_W, PLAYER_H)

    def handle_input(self, keys):
        """Read arrow keys / SPACE. Set vel_x. Call jump()."""

    def jump(self):
        """If on_ground: set vel_y = JUMP_VEL, on_ground = False."""

    def bounce(self):
        """Called after stomping a monster: vel_y = STOMP_BOUNCE."""

    def hit(self):
        """Called when damaged: set invincible = INVINCIBILITY_FRAMES."""

    def update(self, platforms):
        """
        1. Apply gravity to vel_y (cap at MAX_FALL_SPEED)
        2. Move: x += vel_x, y += vel_y
        3. Clamp x to [PLAYER_MIN_X, PLAYER_MAX_X]
        4. Check ground collision (y >= GROUND_Y → land)
        5. Check platform collisions
        6. Update state, anim_timer, anim_frame
        7. Decrement invincible counter
        """

    def draw(self, surface):
        """
        If invincible and (invincible // 5) % 2 == 0: skip drawing (flash effect)
        Else: call sprites.draw_sasha(surface, int(self.x), int(self.y), self.state, self.anim_frame, self.facing_right)
        """
```

---

## world.py — World Class

### Responsibilities
- Tracks total scroll distance
- Manages scroll speed (progressive increase)
- Generates and scrolls platforms
- Generates and scrolls background elements (candles, pillars, windows)
- Draws ground floor
- Provides platform list to Player for collision

### Class Structure

```python
class World:
    def __init__(self):
        self.scroll_x = 0.0        # total pixels scrolled
        self.scroll_speed = INITIAL_SCROLL_SPEED
        self.platforms = []        # list of Platform objects
        self.bg_elements = []      # list of BackgroundElement objects
        self.next_platform_x = 800 # x position to spawn next platform
        self.next_bg_x = 400       # x position to spawn next bg element
        self._init_platforms()
        self._init_bg_elements()

    def update(self):
        """
        1. Increase scroll_speed (up to MAX_SCROLL_SPEED)
        2. Move all platforms left by scroll_speed
        3. Move all bg_elements left by (scroll_speed * their parallax factor)
        4. Remove platforms/bg_elements with x < -200
        5. Generate new platforms if next_platform_x < SCREEN_W + 200
        6. Generate new bg_elements if needed
        """

    def generate_platform(self):
        """
        Random width 64–160, random y 280–360.
        Place at x = SCREEN_W + 50.
        Gap from last platform: 120–200 px.
        """

    def generate_bg_element(self):
        """
        Randomly pick: candle, pillar, arch, stained_glass_window.
        Place at x = SCREEN_W + 20 with appropriate y.
        """

    def draw(self, surface):
        """
        1. Draw background (void, far walls) — static or slow parallax
        2. Draw bg_elements in parallax order
        3. Draw ground floor tiles
        4. Draw platforms
        """
```

### Platform class (simple)

```python
class Platform:
    def __init__(self, x, y, width):
        self.x = x
        self.y = y
        self.width = width
        self.height = 12

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def draw(self, surface):
        # Draw as stone ledge — see PIXEL_ART.md
```

---

## monster.py — Monster Classes

### Base Class

```python
class Monster:
    def __init__(self, x, y, scroll_speed_ref):
        self.x = float(x)
        self.y = float(y)
        self.vel_x = 0.0       # own velocity (relative to world)
        self.vel_y = 0.0
        self.alive = True
        self.squished = False
        self.squish_timer = 0  # frames remaining in squish anim
        self.score_value = 0
        self.scroll_speed_ref = scroll_speed_ref  # reference to world.scroll_speed

    @property
    def rect(self):
        raise NotImplementedError

    def squish(self):
        """Mark as squished. Set squish_timer = 20."""

    def update(self):
        """
        Move left: self.x -= (self.scroll_speed_ref + self.vel_x)
        Subclass adds own movement logic.
        If squished: decrement squish_timer. When 0, self.alive = False.
        """

    def draw(self, surface):
        raise NotImplementedError
```

### Subclasses: Gargoyle, Ghost, Bat, Imp

Each subclass:
1. Sets `self.width`, `self.height`, `self.vel_x`, `self.score_value`
2. Overrides `update()` with type-specific movement
3. Overrides `draw()` by calling the appropriate `sprites.draw_*()` function

**Gargoyle:**
- Patrol: tracks a `patrol_dir` (+1/-1) and `patrol_offset`. Reverses when offset > patrol range.
- Stays on ground: y = GROUND_Y - self.height

**Ghost:**
- `self.float_angle = 0.0`
- Each frame: `float_angle += 0.04`, `y = base_y + sin(float_angle) * 40`

**Bat:**
- Starts high (y = 80–130)
- `swoop_target_y` = player y (captured at spawn)
- Swoops down over 60 frames, then levels out

**Imp:**
- `hop_timer` decrements each frame
- When hop_timer == 0: `vel_y = -10`, reset timer to 40
- Apply gravity to vel_y, clamp at GROUND_Y

---

## sprites.py — Drawing Functions

All visual drawing lives here. See `docs/PIXEL_ART.md` for exact specifications.

Functions to implement:
- `draw_sasha(surface, x, y, state, frame, facing_right)`
- `draw_gargoyle(surface, x, y, squished)`
- `draw_ghost(surface, x, y, alpha)` — use Surface with alpha for translucency
- `draw_bat(surface, x, y, frame)`
- `draw_imp(surface, x, y, frame, squished)`
- `draw_platform(surface, x, y, width)`
- `draw_ground(surface, scroll_x)`
- `draw_background(surface, scroll_x)`
- `draw_candle(surface, x, y, frame)` — flickering flame
- `draw_pillar(surface, x, y)`
- `draw_arch(surface, x, y)`
- `draw_stained_glass_window(surface, x, y, color_set)`
- `draw_pixel_text(surface, text, x, y, scale, color)` — pixel font using rects

---

## ui.py — UI Class

```python
class UI:
    def draw_hud(self, surface, score, lives):
        """Top bar: score left, lives (heart icons) right."""

    def draw_menu(self, surface, frame):
        """Title screen with animated candles."""

    def draw_game_over(self, surface, score, high_score):
        """Game over overlay."""
```

---

## Collision Detection — Detailed Logic

### Stomp Detection (in game.py)

```python
def check_stomp(player, monster):
    pr = player.rect
    mr = monster.rect
    if not pr.colliderect(mr):
        return False
    # Player must be falling
    if player.vel_y <= 1:
        return False
    # Player's feet must be in the top third of the monster
    stomp_zone_bottom = mr.top + mr.height // 3
    if pr.bottom <= stomp_zone_bottom and pr.bottom >= mr.top - 4:
        return True
    return False
```

### Platform Landing (in player.py)

```python
def check_platform_collision(self, platform):
    pr = self.rect
    plat = platform.rect
    if (pr.colliderect(plat) and
        self.vel_y > 0 and
        pr.bottom - self.vel_y <= plat.top + 8):
        self.y = float(plat.top)
        self.vel_y = 0
        self.on_ground = True
```

---

## Draw Order (each frame)

1. `world.draw(surface)` — background layers, ground, platforms
2. `monster.draw(surface)` for each monster (back to front)
3. `player.draw(surface)`
4. `ui.draw_hud(surface, score, lives)`

---

## Animation System

- All animations use a simple **2-frame system** (frame 0 and frame 1)
- Frame changes every 8 game ticks (tracked per entity)
- Sasha idle: frame 0 only (static)
- Sasha walk: alternates frame 0/1 (feet shifting)
- Sasha jump: frame 0 always (arms slightly raised)
- Monsters: their own frame counters, same 2-frame approach
- Candle flame: frame 0/1 alternates every 15 ticks

---

## Error Handling

- Wrap `pygame.mixer.init()` in try/except — audio is optional
- Never crash on missing resources (there are none, but guard anyway)
- If a monster list mutation causes error, use `[m for m in monsters if m.alive]` pattern
