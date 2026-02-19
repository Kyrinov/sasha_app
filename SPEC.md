# Sasha: Cathedral Defender — Master Specification

## Project Overview

A side-scrolling endless 8-bit action game. The player controls **Sasha**, a character in a red cassock, running through an infinite cathedral. Monsters appear from the right. Sasha defeats them by **jumping and landing on top of them** (stomp mechanic, Mario-style). The game gets progressively faster.

This spec file is the **entry point** for OpenCode. Read this first, then read all files in `docs/` before writing any code.

---

## Tech Stack

| Item | Value |
|------|-------|
| Language | Python 3.10+ |
| Library | Pygame 2.x |
| Resolution | 800 × 480 pixels |
| Frame Rate | 60 FPS |
| Art Style | 8-bit pixel art drawn with `pygame.draw` — NO external image files |

---

## File Structure to Create

OpenCode must create the following files in `src/`:

```
src/
├── main.py          # Entry point — initializes pygame, creates Game, runs loop
├── constants.py     # All constants: colors, dimensions, physics values
├── game.py          # Game class — state machine (menu/playing/game_over)
├── player.py        # Player class — Sasha, physics, animation, drawing
├── monster.py       # Monster base class + 4 subclasses
├── world.py         # World class — scrolling, platform generation, backdrop
├── ui.py            # UI drawing — score, lives, game over screen, menu
└── sprites.py       # All sprite drawing functions (pure pygame.draw, no images)
```

---

## ⚠️ CURRENT STATUS: BUG FIX PASS (Phase 3)

**The code exists and partially works. Do NOT rewrite from scratch.**
Your task is to fix the bugs in `docs/BUGFIX.md`, Section 7.

**The game-breaking issues right now:**
1. **Stomping never works** — BUG 32 in Section 7: the stomp condition has `and not monster.alive` which inverts the logic. Fix this single line first.
2. **Gargoyles float in mid-air** — BUG 33: wrong spawn y for ground monsters.
3. **Imp is invisible** — BUG 34: Imp draw still uses absolute coords on local surface.

Fix BUG 32 first. It is a 10-line change to `check_collisions()` in `src/game.py`.

## Reading Order for OpenCode

1. **`docs/BUGFIX.md` ← READ THIS FIRST — current priority task**
2. `docs/GAME_DESIGN.md` — Gameplay rules, controls, scoring
3. `docs/ARCHITECTURE.md` — Class structure, game loop, collision logic
4. `docs/PIXEL_ART.md` — Exact drawing specs for every visual element
5. `docs/TASKS.md` — Original implementation tasks (for reference only)

---

## Quick-Start Commands

```bash
# Install dependency
pip3 install pygame

# Run the game
python3 src/main.py
```

---

## Constraints for OpenCode

- **Do NOT** use external image files, font files, or sound files unless explicitly noted
- **Do NOT** use any library other than `pygame` and Python stdlib
- All visual elements must be drawn with `pygame.draw.rect`, `pygame.draw.circle`, `pygame.draw.polygon`, `pygame.draw.line`
- Keep each source file under 300 lines. If a file grows beyond that, refactor
- All constants live in `constants.py`, never hardcoded inline
- Write clean, well-commented Python — the GLM4.7-FLASH model will extend this code later
