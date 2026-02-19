# Game Design Document — Sasha: Cathedral Defender

## Concept

An endless side-scrolling platformer set inside a gothic cathedral. Sasha, a holy warrior in a red cassock, runs endlessly to the right while monsters spawn from ahead. She defeats them by jumping on their heads. The world gets faster over time.

---

## Game States

| State | Description |
|-------|-------------|
| `"menu"` | Title screen. Press SPACE or ENTER to start |
| `"playing"` | Main gameplay loop |
| `"game_over"` | Death screen. Shows score. Press R to restart or Q to quit |

---

## Player: Sasha

### Visual Description
- Wears a **long red cassock** (ankle-length robe)
- Small head with dark hair
- White clerical collar
- Black shoes peeking under the hem
- Sprite size: **24 pixels wide × 48 pixels tall**

### Controls

| Key | Action |
|-----|--------|
| SPACE or UP arrow | Jump (only when on a surface) |
| LEFT arrow | Move left (limited, player cannot go off left edge) |
| RIGHT arrow | Move slightly right (camera drift compensation) |
| R (game over screen) | Restart |
| Q (game over screen) | Quit |

**Note:** The player is NOT the camera mover — the world scrolls automatically. Player movement keys adjust position within a small horizontal window (x: 80–300 pixels from left edge).

### Physics

| Parameter | Value |
|-----------|-------|
| Gravity | 0.7 pixels/frame² |
| Jump velocity (upward) | -15 pixels/frame |
| Walk speed (horizontal) | 3 pixels/frame |
| Max fall speed | 18 pixels/frame |
| Sprite width | 24 px |
| Sprite height | 48 px |

### Lives System
- Start with **3 lives**
- Lose a life when a monster touches Sasha (non-stomp contact)
- After losing a life: **90 frames of invincibility** (sprite flashes)
- At 0 lives: transition to `"game_over"` state

### Stomp Mechanic
- Sasha stomps a monster when:
  1. Sasha is **falling** (vel_y > 1)
  2. Sasha's **feet** (bottom of rect) hit the **top zone** of a monster rect (top 1/3)
- On stomp: monster is squished (plays squish animation for 20 frames, then removed)
- Sasha bounces upward on stomp: vel_y = -10

---

## Monsters

Four monster types. All scroll left at the world scroll speed plus their own speed modifier.

### Monster 1: Gargoyle
- **Description:** Stone gargoyle, crouched on the ground, walks slowly
- **Size:** 32 × 32 px
- **Color palette:** Stone grey (#787888), dark grey (#404048), red eyes (#CC0000)
- **Speed modifier:** -0.5 px/frame (slower than scroll)
- **Behavior:** Walks on the ground floor. Stops and turns if it reaches a platform edge, then walks back. Net movement is always leftward due to world scroll.
- **Spawn location:** Ground floor, x = 850
- **Spawn frequency:** Every 180–300 frames
- **Score value:** 100 points

### Monster 2: Ghost
- **Description:** Translucent floating spirit
- **Size:** 24 × 36 px
- **Color palette:** Light blue-white (#C8DCFF), dark oval eyes (#2030A0)
- **Speed modifier:** -1.0 px/frame
- **Behavior:** Floats up and down in a sine wave pattern (amplitude 40px, period 120 frames). Moves toward player's height gradually.
- **Spawn location:** Mid-air, y = 150–280, x = 850
- **Spawn frequency:** Every 200–350 frames
- **Score value:** 150 points

### Monster 3: Bat
- **Description:** Swooping bat that dives from high
- **Size:** 32 × 16 px
- **Color palette:** Dark purple (#281840), medium purple (#502878)
- **Speed modifier:** +1.0 px/frame (faster than scroll)
- **Behavior:** Appears high (y = 60–120), swoops diagonally down toward player position, then levels out and continues left
- **Spawn location:** Top area, x = 850
- **Spawn frequency:** Every 150–250 frames
- **Score value:** 200 points

### Monster 4: Imp
- **Description:** Small red devil, hops along the ground
- **Size:** 20 × 24 px
- **Color palette:** Orange-red (#C83810), dark red (#802000), yellow eyes (#FFD000)
- **Speed modifier:** +1.5 px/frame (fast)
- **Behavior:** Hops every 40 frames (hop vel_y = -10). Moves quickly left. Dangerous because of speed.
- **Spawn location:** Ground floor, x = 850
- **Spawn frequency:** Every 120–200 frames
- **Score value:** 250 points

---

## World Generation

### Ground and Platforms

The world has a **main ground floor** at y = 420 (bottom of screen is 480). This is always present.

**Floating platforms** are randomly generated:
- Width: 64–160 pixels
- Height: 12 pixels
- Y position: 280–360 pixels (above ground)
- Spawn: every 300–500 pixels of scroll
- Gap between platforms: 120–200 pixels
- Platforms scroll left at world speed

### Scroll Speed Progression

| Time (seconds) | Scroll Speed (px/frame) |
|----------------|------------------------|
| 0–30 | 3.0 |
| 30–60 | 3.5 |
| 60–90 | 4.0 |
| 90–120 | 4.5 |
| 120+ | 5.0 (cap) |

Speed increases linearly, not in steps.

---

## Scoring

| Event | Points |
|-------|--------|
| Stomp Gargoyle | 100 |
| Stomp Ghost | 150 |
| Stomp Bat | 200 |
| Stomp Imp | 250 |
| Survival bonus | 1 point/frame survived |

Score is displayed top-left. High score is tracked in the session (not persisted to disk).

---

## Cathedral Visual Theme

### Color Palette (8-bit restriction: use these colors only)

```python
# Background/Architecture
DEEP_NIGHT    = (15, 10, 30)     # Sky/ceiling void
STONE_DARK    = (55, 50, 65)     # Dark stone walls
STONE_MID     = (95, 88, 108)    # Mid stone
STONE_LIGHT   = (140, 132, 155)  # Highlight stone
MORTAR        = (40, 38, 48)     # Mortar lines between stones

# Accent Colors
STAINED_RED   = (180, 30, 30)    # Stained glass red
STAINED_BLUE  = (30, 60, 180)    # Stained glass blue
STAINED_GOLD  = (200, 160, 20)   # Stained glass gold
STAINED_GREEN = (30, 140, 60)    # Stained glass green
CANDLE_FLAME  = (255, 200, 50)   # Candle flame yellow
CANDLE_GLOW   = (180, 80, 20)    # Candle orange glow

# Sasha
CASSOCK_RED   = (190, 10, 10)    # Main cassock red
CASSOCK_DARK  = (120, 5, 5)      # Shadow side of cassock
CASSOCK_TRIM  = (210, 30, 30)    # Hem trim
SKIN          = (230, 185, 140)  # Sasha's skin
HAIR          = (50, 28, 8)      # Dark brown hair
COLLAR        = (235, 235, 235)  # White collar
SHOE          = (20, 15, 10)     # Black shoes
```

### Background Layers (parallax scroll — see PIXEL_ART.md for details)

| Layer | Scroll Factor | Elements |
|-------|--------------|----------|
| 0 — Void | 0.0 (static) | Deep night gradient at top |
| 1 — Far walls | 0.2 | Stone block texture, far stained glass |
| 2 — Arches | 0.4 | Gothic arches, pillars |
| 3 — Near details | 0.6 | Candles, torches, foreground pillars |
| 4 — Ground | 1.0 | Ground tiles (moves with world) |

---

## Audio (Optional / Stub)

If `pygame.mixer` is available, play placeholder tones:
- Jump: short 440Hz beep (50ms)
- Stomp: short 220Hz thud (80ms)
- Life lost: descending tone

If mixer is not available, skip silently (catch exception). Do not crash.

---

## Menu Screen

- Title: "SASHA" in large pixelated letters (drawn with pygame.draw rectangles — pixel font)
- Subtitle: "Cathedral Defender"
- "Press SPACE to Begin"
- Cathedral archway backdrop (simplified version of game background)
- Animated: candle flames flicker (alternate between 2 frames every 30 ticks)

## Game Over Screen

- "GAME OVER" text centered
- "Score: XXXXX"
- "High Score: XXXXX"
- "R - Restart   Q - Quit"
- Dim overlay (semi-transparent dark rect) over the gameplay
