# Implementation Task List — Sasha: Cathedral Defender

Tasks are ordered. Complete them in sequence. Each task has acceptance criteria.
OpenCode should implement one task at a time, test mentally, then proceed.

---

## Task 1: Project Bootstrap

**Files to create:** `src/constants.py`, `src/main.py`

**Steps:**
1. Create `src/constants.py` with ALL values from `docs/ARCHITECTURE.md` → constants.py section
2. Create `src/main.py` with the entry point from `docs/ARCHITECTURE.md` → main.py section
3. `main.py` should import `Game` from `game.py` (file does not exist yet — that's OK, stub it)

**Acceptance:**
- `python3 src/main.py` raises ImportError for `game` (expected at this stage)
- No syntax errors in constants.py or main.py

---

## Task 2: Pixel Font & Basic Drawing

**Files to create:** `src/sprites.py`

**Steps:**
1. Create `src/sprites.py`
2. Implement `PIXEL_FONT` dict with ALL uppercase A–Z, 0–9, space, colon, hyphen, exclamation
3. Implement `draw_pixel_text(surface, text, x, y, scale=2, color=WHITE)`
4. Implement `draw_heart(surface, x, y, size=12)`
5. Implement a stub `draw_sasha(surface, foot_x, foot_y, state, frame, facing_right)` — draw a simple red rect placeholder
6. Implement stub functions for all other draw_* (just colored rects for now)

**Acceptance:**
- `sprites.py` imports without error
- `draw_pixel_text` can render "SASHA" as pixel blocks

---

## Task 3: World & Background

**Files to create:** `src/world.py`

**Steps:**
1. Create `src/world.py` with `World` class and `Platform` class
2. Implement `World.__init__` — set up scroll state, empty lists
3. Implement `World.draw(surface)` — all background layers (see PIXEL_ART.md)
   - Layer 0: gradient void
   - Layer 1: scrolling stone wall tiles
   - Layer 2: Gothic arches (parallax 0.4)
   - Layer 3: Stained glass (inside some arches, every other one)
   - Layer 4: Ground floor tiles
4. Implement `World.update()` — advance scroll_x, increase speed
5. Implement `World.generate_platform()` and `World._init_platforms()`
6. Implement `Platform.draw(surface)`

**Acceptance:**
- World draws a visible cathedral interior
- Stone tiles scroll correctly with scroll_x
- Platforms appear as stone ledges

---

## Task 4: Player

**Files to create:** `src/player.py`

**Steps:**
1. Create `src/player.py` with `Player` class
2. Implement all properties from ARCHITECTURE.md
3. Implement `handle_input(keys)` — read UP/SPACE for jump, LEFT/RIGHT for horizontal
4. Implement `jump()` and `bounce()`
5. Implement `update(platforms)` — gravity, movement, ground clamp, platform collision
6. Implement `draw(surface)` — delegates to `sprites.draw_sasha()`
7. Implement `hit()` — invincibility

**Acceptance:**
- Player falls due to gravity
- Player jumps and lands on ground (y=GROUND_Y)
- Player cannot move below ground
- Player clamps to [PLAYER_MIN_X, PLAYER_MAX_X]
- Player flashes when invincible

---

## Task 5: Full Sasha Sprite

**Files to modify:** `src/sprites.py`

**Steps:**
1. Replace the stub `draw_sasha` with the full implementation from PIXEL_ART.md
2. Draw shoes, cassock, hem triangles, collar, head, hair, eyes
3. Implement facing_right mirroring (blit to temp surface, flip horizontally)
4. Add walk animation (frame 0/1 foot shift)
5. Add jump state (arm lines raised)

**Acceptance:**
- Sasha appears as a detailed red-cassocked figure
- Walk animation is visible when moving
- Sprite flips correctly when moving left

---

## Task 6: Monsters

**Files to create:** `src/monster.py`

**Steps:**
1. Create `src/monster.py` with `Monster` base class
2. Implement `Gargoyle(Monster)` with patrol behavior
3. Implement `Ghost(Monster)` with sine-wave floating
4. Implement `Bat(Monster)` with swoop behavior
5. Implement `Imp(Monster)` with hop behavior
6. Each monster's `draw()` calls the corresponding sprite function
7. Implement `squish()` and squish animation (flatten sprite for 20 frames, then alive=False)

**Acceptance:**
- Each monster type moves correctly
- Gargoyle stays on ground
- Ghost floats up and down
- Bat swoops downward then levels
- Imp hops regularly
- Squished monsters flatten then disappear

---

## Task 7: Full Monster Sprites

**Files to modify:** `src/sprites.py`

**Steps:**
1. Replace monster stubs with full implementations from PIXEL_ART.md
2. `draw_gargoyle` — stone form with wings, horns, red eyes, clawed feet + squished variant
3. `draw_ghost` — alpha surface, teardrop shape, wispy bottom, blue eyes
4. `draw_bat` — wings (2 frames), body, ears, red eyes
5. `draw_imp` — body, tail, horns, yellow eyes, hop animation + squished variant

**Acceptance:**
- All monsters are visually distinct and recognizable
- Ghost has visible translucency
- Squished states are clearly flattened

---

## Task 8: UI

**Files to create:** `src/ui.py`

**Steps:**
1. Create `src/ui.py` with `UI` class
2. Implement `draw_hud(surface, score, lives)`:
   - Score: "SCORE: XXXXXX" top-left at (10, 10), scale=2
   - Lives: row of heart icons top-right
3. Implement `draw_menu(surface, frame)`:
   - Dark cathedral background (reuse world drawing or simplified version)
   - "SASHA" title in large pixel text (scale=5), centered
   - "CATHEDRAL DEFENDER" subtitle (scale=2)
   - "PRESS SPACE TO BEGIN" flashing text (visible every other 45 frames)
   - 3 candle animations at bottom
4. Implement `draw_game_over(surface, score, high_score)`:
   - Semi-transparent dark overlay: Surface with alpha, SRCALPHA, 60% opacity black
   - "GAME OVER" centered (scale=4)
   - "SCORE: XXXXX" (scale=2)
   - "HIGH SCORE: XXXXX" (scale=2)
   - "R - RESTART   Q - QUIT" (scale=2)

**Acceptance:**
- HUD visible during play
- Menu and game-over screens render without errors
- Flashing "PRESS SPACE" text works correctly

---

## Task 9: Game Manager + Collision

**Files to create:** `src/game.py`

**Steps:**
1. Create `src/game.py` with `Game` class
2. Implement `__init__`, `start_game()`, `run()`
3. Implement the state machine: `handle_menu`, `handle_playing`, `handle_game_over`
4. Implement `update_playing()`:
   - Update world
   - Handle player input and update
   - Update all monsters
   - Spawn monsters via `spawn_monsters()`
   - Check collisions via `check_collisions()`
   - Prune dead/offscreen monsters
   - Increment survival score
5. Implement `check_collisions()` — stomp vs damage logic (see ARCHITECTURE.md)
6. Implement `spawn_monsters()` — timer-based spawning for all 4 types
7. Implement all draw methods

**Acceptance:**
- Game runs without crashing
- Stomping a monster removes it and bounces player
- Touching a monster (non-stomp) reduces lives
- At 0 lives → game over screen
- R on game over → new game starts

---

## Task 10: Background Candles & Pillars

**Files to modify:** `src/sprites.py`, `src/world.py`

**Steps:**
1. Implement `draw_candle(surface, x, y, frame)` fully (see PIXEL_ART.md)
2. Implement `draw_pillar(surface, x, y)` — tall stone column
3. Implement `draw_arch(surface, x, y)` — gothic pointed arch
4. Integrate candle elements into `World.bg_elements` list with parallax factor 0.6
5. Candles spawn every 150–250 px of scroll, at y positions near ground and on platforms

**Acceptance:**
- Candles appear along the cathedral walls
- Candle flames flicker (alternate every 15 frames)
- Candles scroll at parallax 0.6 factor

---

## Task 11: Audio (Optional)

**Files to modify:** `src/main.py`, `src/game.py`

**Steps:**
1. In `main.py`, wrap `pygame.mixer.init()` in try/except
2. In `game.py`, add `play_sound(sound_name)` method
3. Generate sounds programmatically using `pygame.sndarray` or just use `pygame.mixer.Sound` with numpy buffer if available
4. If numpy not available, skip audio silently

Alternative simple approach: use pygame's built-in beeper
```python
import pygame
# In game.py:
def _make_beep(freq, duration_ms, volume=0.3):
    try:
        sample_rate = 44100
        import array, math
        n_samples = int(sample_rate * duration_ms / 1000)
        buf = array.array('h', [
            int(32767 * volume * math.sin(2 * math.pi * freq * i / sample_rate))
            for i in range(n_samples)
        ])
        sound = pygame.sndarray.make_sound(buf)  # may not work on all systems
        return sound
    except Exception:
        return None
```

**Acceptance:**
- Game does not crash if audio unavailable
- If audio works: jump sound, stomp sound, hit sound are audible

---

## Task 12: Polish & Testing

**Files to modify:** Any

**Steps:**
1. Run the game: `python3 src/main.py`
2. Check for any Python errors or visual glitches
3. Verify scroll speed increases over ~2 minutes of play
4. Verify all 4 monster types spawn and behave correctly
5. Verify stomp mechanic works reliably
6. Verify lives system: 3 lives → game over
7. Verify high score persists within a session
8. Fix any bugs found

**Polish improvements (if time allows):**
- Add a brief camera shake effect when player loses a life
- Add particle effect on stomp (small colored rects exploding outward)
- Ensure no performance issues (should maintain 60 FPS easily at this scale)

**Acceptance:**
- Game is fully playable start to finish
- No crashes during normal gameplay
- Score and lives track correctly
- Visual style is clearly "8-bit cathedral"

---

## Implementation Order Summary

```
Task 1  → constants.py, main.py stub
Task 2  → sprites.py (font + stubs)
Task 3  → world.py (scrolling background)
Task 4  → player.py (physics + controls)
Task 5  → sprites.py (full Sasha art)
Task 6  → monster.py (all 4 types)
Task 7  → sprites.py (full monster art)
Task 8  → ui.py (HUD + screens)
Task 9  → game.py (game loop + collisions) ← INTEGRATES EVERYTHING
Task 10 → sprites.py + world.py (candles + polish)
Task 11 → audio (optional)
Task 12 → testing + bug fixes
```

**Total estimated source files:** 7 Python files in `src/`
**Total estimated lines of code:** ~1000–1400 lines
