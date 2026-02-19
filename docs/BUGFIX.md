# Bug Fix Pass — Sasha: Cathedral Defender

**This document is the current priority task for OpenCode.**
All files in `src/` exist but contain bugs. **Do not rewrite from scratch.** Read each bug,
locate the exact file and line, and apply the described fix.

**Sections 1–5 are Phase 1 (crashes, sprites, gameplay basics).**
**Section 6 is Phase 2 (platform design and enemy reach) — fix this after Phase 1 is working.**

---

## SECTION 1 — CRASH BUGS (fix these first or the game will not run)

---

### BUG 1: `Monster.update()` called with argument it doesn't accept
**File:** `src/game.py`, line 114 and `src/monster.py`, line 24
**Symptom:** `TypeError: update() takes 1 positional argument but 2 were given` — immediate crash.

`game.py` calls:
```python
monster.update(self.scroll_speed)
```
But `Monster.update(self)` and all subclass `update()` methods take no arguments.

**Fix:** Change `Monster.update` and all four subclass `update` overrides to accept and use `scroll_speed`:
```python
# In Monster base class:
def update(self, scroll_speed):
    self.x -= (scroll_speed + self.vel_x)
    if self.squished:
        self.squish_timer -= 1
        if self.squish_timer <= 0:
            self.alive = False

# In Gargoyle.update:
def update(self, scroll_speed):
    super().update(scroll_speed)
    # ... rest of patrol logic ...

# Same pattern for Ghost, Bat, Imp
```
Remove `self.scroll_speed_ref` entirely — it's no longer needed. The speed is passed in each frame.

---

### BUG 2: `Ghost.update()` — square root of negative number
**File:** `src/monster.py`, Ghost.update(), line 129
**Symptom:** `ValueError: math domain error` — crashes whenever a Ghost is on screen.

The floating formula is mathematically broken and can produce a negative value under the exponent operator `**0.5`.

**Fix:** Replace the entire Ghost vertical movement with a clean sine wave:
```python
def update(self, scroll_speed):
    super().update(scroll_speed)
    self.float_angle += 0.05
    # Float cleanly above ground: base position + sine offset
    base_y = GROUND_Y - 80
    self.y = base_y + math.sin(self.float_angle) * 30
```
Add `import math` at the top of `monster.py`.

---

### BUG 3: `Audio` instantiated twice in `Game.__init__`
**File:** `src/game.py`, lines 22 and 28
**Symptom:** Sound generation runs twice — ~30 second startup on Jetson. May cause mixer state errors.

```python
self.audio = Audio()   # line 22
# ...
self.audio = Audio()   # line 28 — duplicate, wipes line 22
```

**Fix:** Delete the first `self.audio = Audio()` on line 22. Keep only the one on line 28 (after `self.ui = UI()`).

---

### BUG 4: `play_death()` blocks the main thread with `pygame.time.delay`
**File:** `src/audio.py`, lines 400–404
**Symptom:** Game freezes for 600ms on death — window becomes unresponsive, looks like a crash.

```python
def play_death(self):
    for _ in range(3):
        pygame.time.delay(200)   # 3 × 200ms = 600ms hard freeze
        self.sounds['death'].play()
```

**Fix:** Play once, no delay:
```python
def play_death(self):
    if self.enabled and 'death' in self.sounds:
        self.sounds['death'].play()
```

---

## SECTION 2 — GAMEPLAY BUGS (fix after crashes are resolved)

---

### BUG 5: Squished monsters never removed from list
**File:** `src/game.py`, lines 113–118
**Symptom:** Monsters accumulate on screen forever; memory grows without bound.

The removal condition is:
```python
if not monster.alive and not monster.squished:
```
But after squishing, `squished` stays `True` permanently. So `not monster.squished` is always `False` for squished monsters — they are never removed.

**Fix:** Replace the monster update loop entirely with this:
```python
# In update_playing():
for monster in self.monsters:
    monster.update(self.scroll_speed)

# Remove dead monsters and off-screen monsters
self.monsters = [m for m in self.monsters if m.alive and m.x > -100]
```
Score for stomps is already added in `check_collisions()` — do not add it again here.

---

### BUG 6: Player has no respawn — permanent invincibility after first death
**File:** `src/game.py`, `check_collisions()` line 124; `src/player.py`, `die()` line 41
**Symptom:** Losing a life with `lives > 1` makes the player permanently unkillable. `player.alive` is set to `False` and never reset, and `check_collisions` returns immediately when `not player.alive`.

**Fix:** Implement respawn. Change `player.die()` to keep `alive=True` but grant invincibility:
```python
# In Player:
def hit(self):
    """Take a hit — grant invincibility frames, do not kill."""
    if self.invincible <= 0:
        self.invincible = INVINCIBILITY_FRAMES
        return True   # hit landed
    return False
```
In `check_collisions()` in game.py, replace the damage branch:
```python
elif self.player.rect.colliderect(monster_rect):
    if self.player.invincible <= 0 and not monster.squished:
        self.player.hit()
        self.lives -= 1
        self.audio.play('monster_stomp')
        if self.lives <= 0:
            self.finish_game()
```
Remove the `if not self.player.alive: return` guard — the player is always "alive" now; invincibility handles protection.

Also remove `self.player.alive = False` from `die()` and the `alive` field entirely from Player, or keep it only to mark game over state.

---

### BUG 7: `handle_menu` plays music and sound every frame
**File:** `src/game.py`, `handle_menu()`, lines 61–62
**Symptom:** Music restarts 60 times per second; switch sound plays constantly.

```python
def handle_menu(self, events):
    self.audio.play_music('music_track_0')  # called every frame!
    self.audio.play('switch')               # called every frame!
```

**Fix:** Play music once on state entry. Add a flag:
```python
def start_menu(self):
    self.state = "menu"
    self.audio.play_music('music_track_0')

def handle_menu(self, events):
    for event in events:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.audio.play('switch')
                self.start_game()
            elif event.key == pygame.K_ESCAPE:
                return True
    self.frames = (self.frames + 1) % 60
```
Call `self.start_menu()` from `__init__` instead of setting `self.state = "menu"` directly.

---

### BUG 8: No KEYUP handler — player slides forever after key release
**File:** `src/game.py`, `handle_playing()`, lines 76–85
**Symptom:** Once left or right is pressed, player keeps moving after key is released.

The handler only listens for `KEYDOWN`. There is no `KEYUP` handler and no call to `pygame.key.get_pressed()`.

**Fix:** Replace event-based movement with held-key polling:
```python
def handle_playing(self, events):
    self.frames += 1

    for event in events:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_SPACE):
                self.player.jump()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        self.player.vel_x = -PLAYER_WALK_SPEED
        self.player.facing_right = False
    elif keys[pygame.K_RIGHT]:
        self.player.vel_x = PLAYER_WALK_SPEED
        self.player.facing_right = True
    else:
        self.player.vel_x = 0.0
```
Remove `handle_input` from `player.py` entirely — input is now handled in game.py.

---

### BUG 9: K_UP mapped to move left in `Player.handle_input`
**File:** `src/player.py`, `handle_input()`, line 24
**Symptom:** Pressing Up arrow makes Sasha walk left instead of jump.

```python
if keys[pygame.K_LEFT] or keys[pygame.K_UP]:  # K_UP should NOT be here
    self.vel_x = -PLAYER_WALK_SPEED
```

**Fix:** After applying BUG 8's fix, `handle_input` is no longer called. If it is kept for any reason, remove `pygame.K_UP` from the leftward movement condition.

---

### BUG 10: Monster progression system is broken — all 4 types always spawn together
**File:** `src/game.py`, `update_playing()` lines 107–108 and `spawn_monsters()` lines 158–165
**Symptom:** `scroll_progress` resets to 0 at 2000, but spawn thresholds are 3000–6000, so all conditions are always True. All 4 monster types spawn simultaneously every interval from the start.

`scroll_progress` is the wrong tool for progression gating. Use total score or elapsed frames instead.

**Fix:** Replace `spawn_monsters()` with score-gated spawning:
```python
def spawn_monsters(self):
    self.monster_spawn_timer += 1
    spawn_interval = max(60, 180 - min(100, self.score // 100))

    if self.monster_spawn_timer < spawn_interval:
        return
    self.monster_spawn_timer = 0

    import random
    # Unlock monster types gradually by score
    pool = [Gargoyle]
    if self.score >= 500:
        pool.append(Imp)
    if self.score >= 1000:
        pool.append(Ghost)
    if self.score >= 2000:
        pool.append(Bat)

    MonsterClass = random.choice(pool)
    spawn_y = GROUND_Y if MonsterClass in (Gargoyle, Imp) else GROUND_Y - 60
    self.monsters.append(MonsterClass(SCREEN_W + 50, spawn_y, self.scroll_speed))
```
Also remove the `if self.scroll_progress >= 2000: self.scroll_progress = 0` reset — let it accumulate or remove it entirely.

---

### BUG 11: Collision — player can phase through monsters while falling
**File:** `src/game.py`, `check_collisions()`, lines 136–145
**Symptom:** If the player is falling (`vel_y > 0`) but their bottom hasn't passed the monster's center yet, neither stomp nor damage occurs — player phases through.

```python
if self.player.vel_y > 0:
    if player_rect.bottom > monster.rect.centery:
        # stomp
    # else: nothing! player falls through alive monster
else:
    self.player.die()
```

**Fix:** Use a cleaner stomp detection (falling AND feet are above center at contact):
```python
def check_collisions(self):
    for monster in self.monsters:
        if monster.squished or not monster.alive:
            continue
        if not self.player.rect.colliderect(monster.rect):
            continue

        # Stomp: player moving downward and feet near top of monster
        if self.player.vel_y > 0 and self.player.rect.bottom <= monster.rect.centery + 10:
            monster.squish()
            self.player.vel_y = STOMP_BOUNCE
            self.score += monster.score_value
            self.audio.play('bounce')
        elif self.player.invincible <= 0:
            self.player.hit()
            self.lives -= 1
            self.audio.play('monster_stomp')
            if self.lives <= 0:
                self.finish_game()
```

---

### BUG 12: `finish_game` plays two music tracks if score > 1000 and > 3000
**File:** `src/game.py`, `finish_game()`, lines 54–58
**Symptom:** Both `music_track_1` then `music_track_2` start if score > 3000 (first condition is a subset of second).

**Fix:**
```python
def finish_game(self):
    self.state = "game_over"
    if self.score > self.high_score:
        self.high_score = self.score
    self.audio.stop_music()
    self.audio.play_death()
```
Remove the score-based music conditions — they don't make sense on the game over screen.

---

## SECTION 3 — RENDERING BUGS

---

### BUG 13 (CRITICAL): Player sprite invisible — absolute coords on local surface
**File:** `src/sprites.py`, `draw_sasha()`, lines 88–152
**Symptom:** Sasha is completely invisible. The temp_surf is 24×48 pixels but all draw calls use absolute screen coordinates (e.g. `temp_x = 150`), so everything is clipped outside the surface bounds.

**Fix:** All draw coordinates inside `draw_sasha` must be local (relative to the 24×48 surface).
The mapping rule: wherever code uses `temp_x + N`, replace with just `N`. Wherever code uses `foot_y - N`, replace with `48 - N` (since `foot_y` is the bottom of the 48px surface).

Full corrected version:
```python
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
```

---

### BUG 14 (CRITICAL): All monster sprites invisible — same absolute coord bug
**File:** `src/monster.py`, all four monster `draw()` methods
**Symptom:** Gargoyle, Ghost, Bat, and Imp all create local surfaces then draw at absolute screen coordinates — all clips to nothing.

**Fix:** Apply the same principle as BUG 13. In each monster's `draw()`:
- Replace `temp_x` with `0`
- Replace `temp_y` with `0`
- Blit the finished surface to `surface` at `(x, y)` (the absolute screen position)

**Gargoyle example:**
```python
def draw(self, surface):
    x = int(self.x)
    y = int(self.y) - self.height   # top of sprite in screen coords
    self.pattern_timer += 1

    s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

    if self.squished:
        pygame.draw.rect(s, STONE_MID, (4, 26, 24, 6))
        pygame.draw.rect(s, (204, 0, 0), (10, 24, 3, 3))
        pygame.draw.rect(s, (204, 0, 0), (19, 24, 3, 3))
    else:
        # Body
        pygame.draw.rect(s, STONE_MID, (6, 10, 20, 18))
        pygame.draw.rect(s, STONE_DARK, (6, 10, 3, 18))
        pygame.draw.rect(s, STONE_DARK, (23, 10, 3, 18))
        # Wings
        pygame.draw.polygon(s, STONE_DARK, [(0, 28), (6, 10), (6, 28)])
        pygame.draw.polygon(s, STONE_DARK, [(32, 28), (26, 10), (26, 28)])
        # Head
        pygame.draw.rect(s, STONE_MID, (9, 3, 14, 12))
        pygame.draw.rect(s, STONE_DARK, (9, 3, 2, 12))
        # Horns
        pygame.draw.polygon(s, STONE_DARK, [(9, 3), (7, -4), (12, 3)])
        pygame.draw.polygon(s, STONE_DARK, [(23, 3), (25, -4), (20, 3)])
        # Eyes
        pygame.draw.rect(s, (204, 0, 0), (11, 7, 3, 3))
        pygame.draw.rect(s, (204, 0, 0), (18, 7, 3, 3))
        # Feet
        pygame.draw.rect(s, STONE_DARK, (8, 28, 5, 4))
        pygame.draw.rect(s, STONE_DARK, (14, 28, 4, 4))
        pygame.draw.rect(s, STONE_DARK, (19, 28, 5, 4))

    surface.blit(s, (x, y))
```

Apply the same local-coordinate refactor to Ghost, Bat, and Imp draw methods.

**Ghost:**
```python
def draw(self, surface):
    x = int(self.x)
    y = int(self.y) - self.height
    h = 6 if self.squished else self.height
    s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
    if not self.squished:
        pygame.draw.ellipse(s, (200, 220, 255, 180), (2, 0, 20, 22))
        pygame.draw.rect(s, (200, 220, 255, 180), (2, 12, 20, 14))
        # Wispy bottom cutouts (transparent triangles)
        pygame.draw.polygon(s, (0, 0, 0, 0), [(2, 26), (6, 36), (10, 26)])
        pygame.draw.polygon(s, (0, 0, 0, 0), [(10, 26), (14, 36), (18, 26)])
        pygame.draw.polygon(s, (0, 0, 0, 0), [(18, 26), (22, 36), (24, 26)])
        # Eyes
        pygame.draw.ellipse(s, (32, 48, 160, 220), (6, 10, 5, 7))
        pygame.draw.ellipse(s, (32, 48, 160, 220), (13, 10, 5, 7))
    else:
        pygame.draw.ellipse(s, (200, 220, 255, 180), (2, 30, 20, 6))
    surface.blit(s, (x, y))
```

**Bat:**
```python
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
```

**Imp:**
```python
def draw(self, surface):
    x = int(self.x)
    y = int(self.y) - self.height
    s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
    if self.squished:
        pygame.draw.rect(s, CASSOCK_RED, (2, 20, 16, 4))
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
        # Hop frame
        if self.hop_frame == 1:
            pygame.draw.rect(s, CASSOCK_RED, (1, 5, 10, 10))
    surface.blit(s, (x, y))
```

---

### BUG 15: Ground scrolls off screen
**File:** `src/world.py`, `draw_ground()`, line 184
**Symptom:** Ground rectangle uses `scroll_x` as its left edge, drifting rightward until the ground disappears.

```python
ground_rect = pygame.Rect(int(scroll_x), ground_y, SCREEN_W, ground_height)  # WRONG
```

**Fix:** Ground always covers the full screen. Use x=0. For the stone texture lines, use modulo to tile:
```python
@staticmethod
def draw_ground(surface, scroll_x):
    # Solid ground slab
    pygame.draw.rect(surface, STONE_MID, (0, GROUND_Y, SCREEN_W, GROUND_HEIGHT))
    pygame.draw.rect(surface, STONE_DARK, (0, GROUND_Y, SCREEN_W, GROUND_HEIGHT), 3)

    # Tiling crack lines
    tile_w = 30
    offset = int(scroll_x) % tile_w
    for i in range(SCREEN_W // tile_w + 2):
        cx = i * tile_w - offset
        pygame.draw.line(surface, STONE_DARK, (cx, GROUND_Y + 5), (cx + 8, GROUND_Y + 20), 1)
```

---

### BUG 16: HUD always shows 3 hearts regardless of lives
**File:** `src/ui.py`, `draw_hud()`, line 24
**Symptom:** `for i in range(3)` — always 3 hearts even when the player has 1 or 2 lives.

**Fix:**
```python
def draw_hud(self, surface, score, lives):
    # Score label — top left
    draw_pixel_text(surface, f"SCORE {score:05d}", 10, 10, 2, WHITE)

    # Lives — top right, one heart per remaining life
    for i in range(lives):
        draw_heart(surface, SCREEN_W - 15 - i * 16, 10, 12)
```

---

### BUG 17: "CANDLE FLICKER" debug text shown on menu screen
**File:** `src/ui.py`, `draw_menu()`, lines 51–54
**Symptom:** The text "CANDLE FLICKER" appears on the menu — it's a developer placeholder.

**Fix:** Delete lines 51–54:
```python
# DELETE these lines:
if frame % 60 < 30:
    FRAME_Y = 260
    FRAME_SCALE = 1
    draw_pixel_text(surface, "CANDLE FLICKER", ...)
```

---

### BUG 18: Background does not clear between frames — world draws ON TOP of last frame
**File:** `src/world.py`, `draw()`, line 98 / `src/game.py`, `draw_playing()` / `draw_menu()`
**Symptom:** No `surface.fill()` before drawing. The background accumulates, causing visual smearing.

**Fix:** Add a background fill as the very first draw call in `World.draw()`:
```python
def draw(self, surface):
    surface.fill(DEEP_NIGHT)   # ← ADD THIS as first line
    # ... then draw bg_elements, ground, platforms ...
```

---

### BUG 19: Platform generation broken — `next_platform_x` logic inverted
**File:** `src/world.py`, `_init_platforms()` lines 27–33 and `update()` lines 69–75
**Symptom:** Platforms are generated from `pygame.time.get_ticks()` in `__init__` (always near 0, so all same size). New platforms stop generating because `next_platform_x` is never decremented.

**Fix:** Use `random` for platform dimensions, and track rightmost platform x properly:
```python
import random

def _init_platforms(self):
    x = SCREEN_W + 100
    for _ in range(6):
        width = random.randint(80, 160)
        y = random.randint(280, 360)
        self.platforms.append(Platform(x, y, width))
        x += width + random.randint(100, 200)
    self.next_platform_x = x

def update(self):
    self.scroll_speed = min(MAX_SCROLL_SPEED, self.scroll_speed + SCROLL_ACCEL)
    self.scroll_x += self.scroll_speed

    # Scroll all platforms
    for p in self.platforms:
        p.x -= self.scroll_speed
    self.next_platform_x -= self.scroll_speed

    # Remove off-screen platforms
    self.platforms = [p for p in self.platforms if p.x > -300]

    # Generate new platforms ahead
    while self.next_platform_x < SCREEN_W + 400:
        width = random.randint(80, 160)
        y = random.randint(280, 360)
        self.platforms.append(Platform(self.next_platform_x, y, width))
        self.next_platform_x += width + random.randint(100, 200)

    # Scroll background elements
    for bg in self.bg_elements:
        factor = 0.4 if bg['type'] == 'arch' else 0.6
        bg['x'] -= self.scroll_speed * factor
    self.bg_elements = [b for b in self.bg_elements if b['x'] > -200]

    # Generate new bg elements
    if not self.bg_elements or self.bg_elements[-1]['x'] < SCREEN_W + 100:
        bg_type = random.choice(['pillar', 'arch', 'candle'])
        y = 410 if bg_type == 'candle' else 80
        self.bg_elements.append({'type': bg_type, 'x': SCREEN_W + 50, 'y': y})
```
Add `import random` at the top of `world.py`.

---

### BUG 20: `draw_menu` in ui.py uses `world.World.draw_candle` — missing background
**File:** `src/ui.py`, `draw_menu()`
**Symptom:** Menu calls `world.World.draw_candle` but the menu surface is already filled with `DEEP_NIGHT`. The candle calls are fine. However the text positioning uses hand-calculated magic numbers that don't center correctly.

**Fix:** Replace the menu text positioning with centered layout:
```python
def draw_menu(self, surface, frame):
    self.frame_count += 1
    surface.fill(DEEP_NIGHT)

    # Title — centered
    title = "SASHA"
    title_w = len(title) * 6 * 5   # 5 chars × 6px × scale 5
    draw_pixel_text(surface, title, SCREEN_W // 2 - title_w // 2, 120, 5, (255, 200, 100))

    # Subtitle
    sub = "CATHEDRAL DEFENDER"
    sub_w = len(sub) * 6 * 2
    draw_pixel_text(surface, sub, SCREEN_W // 2 - sub_w // 2, 220, 2, STONE_LIGHT)

    # Flashing prompt (every 45 frames)
    if (self.frame_count // 45) % 2 == 0:
        prompt = "PRESS SPACE TO BEGIN"
        prompt_w = len(prompt) * 6 * 2
        draw_pixel_text(surface, prompt, SCREEN_W // 2 - prompt_w // 2, 290, 2, WHITE)

    # Candles
    import world as world_module
    candle_time = (self.frame_count // 15) % 2
    world_module.World.draw_candle(surface, 120, 410, candle_time)
    world_module.World.draw_candle(surface, SCREEN_W - 120, 410, 1 - candle_time)
```

---

### BUG 21: `draw_game_over` — "GAME" and "OVER" drawn as separate words on same Y coordinate
**File:** `src/ui.py`, `draw_game_over()`, lines 76–81
**Symptom:** "GAME" and "OVER" are meant to be side-by-side but the x offsets are wrong — they overlap or drift.

**Fix:**
```python
def draw_game_over(self, surface, score, high_score):
    self.flashing_timer += 1

    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 140))
    surface.blit(overlay, (0, 0))

    # "GAME OVER" centered, scale 4
    go_text = "GAME OVER"
    go_w = len(go_text) * 6 * 4
    draw_pixel_text(surface, go_text, SCREEN_W // 2 - go_w // 2, 150, 4, (255, 50, 50))

    # Score lines, scale 2
    score_text = f"SCORE  {score:05d}"
    hi_text = f"BEST   {high_score:05d}"
    line_w = len(score_text) * 6 * 2
    draw_pixel_text(surface, score_text, SCREEN_W // 2 - line_w // 2, 260, 2, WHITE)
    draw_pixel_text(surface, hi_text, SCREEN_W // 2 - line_w // 2, 290, 2, STONE_GOLD)

    draw_pixel_text(surface, "R  RESTART", SCREEN_W // 2 - 10 * 6, 350, 2, WHITE)
    draw_pixel_text(surface, "Q  QUIT", SCREEN_W // 2 - 7 * 6, 380, 2, WHITE)
```

---

## SECTION 4 — PIXEL FONT CORRECTION

### BUG 22: Several digit glyphs in PIXEL_FONT are malformed
**File:** `src/sprites.py`, `PIXEL_FONT` dict
**Symptom:** Numbers 1, 2, 3, 5, 6, 9 render incorrectly — broken segments.

**Fix:** Replace the entire `PIXEL_FONT` dict with the corrected version from `docs/OPENCODE_GUIDE.md` (the guide already has the correct glyphs). The guide's font is the authoritative source.

---

## SECTION 5 — MINOR FIXES

### BUG 23: Duplicate `play()` method in Audio
**File:** `src/audio.py`, lines 384–387 and 396–399
**Fix:** Delete the second `def play(self, sound_name)` definition (lines 396–399).

### BUG 24: `format_wave` channels parameter ignored
**File:** `src/audio.py`, lines 13–19
Both branches do the same thing. Not a crash but wasteful. Leave as-is (low priority).

### BUG 25: `Imp` ground-level is 24px too high
**File:** `src/monster.py`, `Imp.update()`, line 283
The ground check is `if self.y >= GROUND_Y - self.height` which places the imp 24px above the ground.

**Fix:**
```python
if self.y >= GROUND_Y:
    self.y = float(GROUND_Y)
    self.vel_y = 0.0
```
Also update `Imp.__init__` spawn y: use `GROUND_Y` not `GROUND_Y - 24`.

### BUG 26: `draw_platform` missing `@staticmethod` decorator
**File:** `src/world.py`, line 199
Not a crash when called as `World.draw_platform(...)` but should be marked correctly.
**Fix:** Add `@staticmethod` above `def draw_platform(surface, x, y, width):`.

### BUG 27: `Bat` swoop movement produces NaN/extreme values
**File:** `src/monster.py`, `Bat.update()`, lines 196–202
The y-movement formula `temp_y / (self.hang_time - 60)` can produce huge values.

**Fix:** Replace bat vertical movement with a clean sine swoop:
```python
def update(self, scroll_speed):
    super().update(scroll_speed)
    self.hang_time += 1
    self.wing_timer = (self.hang_time % 25) >= 12

    # Swoop: after 60 frames, dive then return
    if self.hang_time > 60:
        swoop_phase = (self.hang_time - 60) * 0.05
        self.y = self.swoop_target_y + math.sin(swoop_phase) * 60
```
Add `import math` at top of monster.py.

---

## Reading Order for This Fix Pass

1. Fix BUG 1 → BUG 4 (crashes — game won't run without these)
2. Fix BUG 13 → BUG 14 (sprites — game is visually broken without these)
3. Fix BUG 15 → BUG 18 (ground, HUD, background)
4. Fix BUG 5 → BUG 12 (gameplay logic)
5. Fix BUG 19 → BUG 21 (world generation, menus)
6. Fix BUG 22 → BUG 27 (polish)
7. Fix BUG 28 → BUG 31 (Section 6 — platform design and enemy reach)

After all fixes, run: `python3 /home/charles/Sasha_app/src/main.py`

Expected result: game launches to a dark cathedral menu, Sasha is visible, monsters spawn and can be stomped, lives tick down correctly, game over screen shows correct score.

---

## SECTION 6 — PLATFORM DESIGN AND ENEMY REACH (Phase 2)

These bugs cause the game to be unplayable even after the Phase 1 fixes: platforms form a solid wall across the middle of the screen, separating the player from enemies permanently.

---

### BUG 28: `World.update()` was not fixed — still generates a platform every single frame
**File:** `src/world.py`, `update()`, lines 70–76
**Symptom:** A solid wall of grey blocks fills the centre of the screen. Player gets trapped on them with no way down. Enemies are on the other side and cannot make contact.

**Root cause:** The `update()` method still contains the original broken generation code:
```python
if self.next_platform_x > SCREEN_W + 300:  # condition is ALWAYS True
    width = pygame.time.get_ticks() % 97 + 64
    y = pygame.time.get_ticks() % 81 + 280
    platform = Platform(SCREEN_W + 100, y, width)   # new platform spawned every frame!
    self.platforms.append(platform)
    last_width = self.platforms[-2].width            # unused variable
    self.next_platform_x += width + ...             # grows, never shrinks
```

`_init_platforms` (at the bottom of the file) was correctly fixed to use `random` and set `next_platform_x` to a large value (e.g. 2960). Since `next_platform_x = 2960 > SCREEN_W + 300 = 1100`, the condition is True on frame 1 and every frame after — because `next_platform_x` only grows. A platform spawns at `x = SCREEN_W + 100 = 900` sixty times per second.

**Fix:** Replace the entire `update()` method. The key insight is that `next_platform_x` must scroll left with the world, so it represents "how far ahead the next platform is in screen space":

```python
def update(self):
    import random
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
        y = _platform_y()                       # see BUG 29 for this function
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
```

---

### BUG 29: Platform heights put every platform in the mid-screen "wall zone"
**File:** `src/world.py`, `_init_platforms()` line 31 and `update()` generation
**Symptom:** All platforms spawn at y=280–360. At 800×480 with `GROUND_Y=420`, this is a dense band 60–140px above the floor — exactly the height where player and enemies both operate. Platforms at this height form an unbroken horizontal barrier.

**The correct design:** Platforms are *occasional* ledges — shortcuts the player can choose to use for a positional advantage. They should be sparse and occupy two distinct height tiers that feel intentional, not accidental.

**Fix:** Add a helper function and update both `_init_platforms` and `update()` to use it:

```python
import random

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
```

Also update `_init_platforms` to use this function and a minimum gap of 350px:

```python
def _init_platforms(self):
    x = SCREEN_W + 500    # start platforms well off-screen so game begins on open ground
    for _ in range(4):    # fewer initial platforms
        width = random.randint(80, 140)
        y = _platform_y()
        self.platforms.append(Platform(x, y, width))
        x += width + random.randint(350, 600)
    self.next_platform_x = x
```

**Design rule:** No more than 3 platforms should ever be visible on screen at once. The gap `random.randint(300, 600)` ensures large clear stretches. The player spends most of their time on the ground.

---

### BUG 30: Bat sprite draw still uses absolute screen coordinates on local surface
**File:** `src/monster.py`, `Bat.draw()`, lines 179–200
**Symptom:** The bat sprite is invisible. The wing and body draw calls use `x` and `y` (absolute screen positions, e.g. 500, 340) as offsets inside a 32×16 local surface — everything clips outside the surface bounds.

This is the same coordinate bug described in BUG 14 but it was not fixed for Bat in the previous pass.

**Fix:** Replace `Bat.draw()` with the local-coordinate version from Section 3 (BUG 14) of this document — it is reproduced there in full. The key rule: inside `draw()`, after computing `x = int(self.x)` and `y = int(self.y) - self.height`, create the surface and draw using coordinates `(0,0)` as the top-left of the sprite. Use literal small numbers (0–32 for width, 0–16 for height), then `surface.blit(s, (x, y))` at the end.

---

### BUG 31: Bat swoop target and depth do not reach the player on the ground
**File:** `src/game.py`, `spawn_monsters()`, line 164; `src/monster.py`, `Bat.__init__` and `Bat.update()`
**Symptom:** Bats oscillate between y≈300 and y≈420, but the bat's `rect` is `(self.y - height)` to `self.y`. With `height=16` and `self.y≈360` at rest, the bat rect sits at 344–360. The player rect sits at 372–420. They never collide at the bat's resting position, and the swoop amplitude of 60px barely grazes the player at maximum extension.

**Fix — spawn height:**
In `game.py` `spawn_monsters()`, change the bat spawn y to come from higher up:
```python
# For Bat: spawn high, swoop_target should be near ground level
if MonsterClass == Bat:
    spawn_y = GROUND_Y - 160    # bat starts high
else:
    spawn_y = GROUND_Y - 60     # Ghost, other flyers
```

**Fix — swoop target:**
In `Bat.__init__`, set `swoop_target_y` to ground level, not spawn y:
```python
self.swoop_target_y = float(GROUND_Y - 20)   # swoops all the way to near-ground
```

**Fix — swoop amplitude:**
In `Bat.update()`, increase amplitude so the bat arcs from high to low visibly:
```python
if self.hang_time > 60:
    swoop_phase = (self.hang_time - 60) * 0.04
    amplitude = self.swoop_target_y - (GROUND_Y - 160)   # full range from top to bottom
    self.y = self.swoop_target_y - amplitude * abs(math.cos(swoop_phase))
```
This makes the bat dive steeply from its spawn height to near-ground and back, creating a clear threat arc that the player can dodge or exploit by jumping into its path from above.

---

## Summary of All Sections

| Section | What it fixes |
|---------|--------------|
| 1 | Crash bugs — game won't run at all |
| 2 | Gameplay logic — lives, spawning, collision, input |
| 3 | Rendering — invisible sprites, ground drift, HUD |
| 4 | Pixel font digit glyphs |
| 5 | Minor bugs — ground level, missing decorators |
| 6 | Platform wall and enemy reach |
| 7 | **Stomp mechanic completely broken — fix this now** |

After completing all sections: `python3 /home/charles/Sasha_app/src/main.py`

---

## SECTION 7 — STOMP MECHANIC AND ENEMY SPAWNING (Phase 3)

**Current symptoms:** Jumping on an enemy always hurts the player instead of killing it. Enemies appear static. Only one enemy type visible.

These are three separate bugs, all in `src/game.py`. They are small targeted fixes.

---

### BUG 32 (CRITICAL): Stomp condition is logically inverted — `not monster.alive` should not be there
**File:** `src/game.py`, `check_collisions()`, line 135
**Symptom:** Every collision, including from above while falling, damages the player. Stomping never works.

Current code:
```python
if self.player.vel_y > 0 and self.player.rect.bottom <= monster.rect.centery + 10 and not monster.alive:
    monster.squish()
```

The condition `and not monster.alive` means the stomp only triggers on monsters that are **already dead**. This is the opposite of what is needed. A stomp must land on a **living, unsquished** monster.

**Fix:** Replace the entire `check_collisions` method:
```python
def check_collisions(self):
    player_rect = self.player.rect

    for monster in self.monsters:
        # Skip monsters that are already dying
        if monster.squished or not monster.alive:
            continue

        if not player_rect.colliderect(monster.rect):
            continue

        # Stomp: player falling downward, feet at or above monster's centre
        if self.player.vel_y > 0 and player_rect.bottom <= monster.rect.centery + 10:
            monster.squish()
            self.player.vel_y = STOMP_BOUNCE
            self.score += monster.score_value
            self.audio.play('bounce')

        # Side/front collision: only deal damage if player is not already protected
        elif self.player.invincible <= 0:
            self.player.hit()
            self.lives -= 1
            self.audio.play('monster_stomp')
            if self.lives <= 0:
                self.finish_game()
```

Key changes:
1. `not monster.alive` removed — stomp now works on **living** monsters
2. The two early-return guards (`if not self.player.alive` and `if self.player.invincible > 0`) are removed from the top of the function — they were blocking stomp checks entirely during the invincibility window (1.5 seconds after any hit)
3. Invincibility is checked only in the **damage branch**, so the player can still stomp while invincible

---

### BUG 33: Ground monsters (Gargoyle, Imp) spawn floating 60px above the floor
**File:** `src/game.py`, `spawn_monsters()`, lines 163–168
**Symptom:** Gargoyles and Imps appear to hover in mid-air because they are spawned at `GROUND_Y - 60` instead of `GROUND_Y`. Gargoyles stay floating permanently (no gravity). Imps fall to the ground but appear to drop from nowhere.

Current code:
```python
if MonsterClass == Bat:
    spawn_y = GROUND_Y - 160
else:
    spawn_y = GROUND_Y - 60    # catches Gargoyle and Imp — wrong
```

**Fix:** Give each monster type the correct spawn y:
```python
if MonsterClass == Bat:
    spawn_y = GROUND_Y - 160
elif MonsterClass == Ghost:
    spawn_y = GROUND_Y - 80    # Ghost overrides y each frame anyway, this is just initial
else:
    spawn_y = GROUND_Y         # Gargoyle, Imp — ground level
self.monsters.append(MonsterClass(SCREEN_W + 50, spawn_y, self.scroll_speed))
```

---

### BUG 34: Imp sprite still uses absolute screen coordinates on local surface — Imp is invisible
**File:** `src/monster.py`, `Imp.draw()`, lines 251–284
**Symptom:** The Imp cannot be seen. All draw calls inside `Imp.draw()` use `x` and `y` (screen coordinates, e.g. 600, 396) as offsets on a 20×24 local surface — everything clips outside.

Partially fixed in BUG 14 for Gargoyle/Ghost/Bat, but Imp was missed.

Current code (wrong):
```python
imp_surf = pygame.Surface((self.width, self.height ...), pygame.SRCALPHA)
BODY = pygame.Rect(x + 4, y + 8, 12, 14)   # x=600 on a 20px surface — out of bounds
imp_surf.fill(IMP_RED, BODY)
```

**Fix:** Replace `Imp.draw()` with local coordinates (all coords are relative to the 20×24 surface):
```python
def draw(self, surface):
    x = int(self.x)
    y = int(self.y) - self.height   # screen top-left of sprite
    s = pygame.Surface((self.width, self.height if not self.squished else 6), pygame.SRCALPHA)

    if self.squished:
        pygame.draw.rect(s, CASSOCK_RED, (2, 18, 16, 4))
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
```

---

### Why only one enemy type appears

Monster variety unlocks by score:
- Score 0–499: only Gargoyle
- Score 500–999: Gargoyle + Imp
- Score 1000–1999: Gargoyle + Imp + Ghost
- Score 2000+: all four types

Since stomping is broken (BUG 32), score never increases, so only Gargoyles ever spawn. Fix BUG 32 first and score will accumulate, unlocking the other types naturally.
