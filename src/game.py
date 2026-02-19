import pygame
from constants import *
from world import World
from player import Player
from monster import (
    Gargoyle, Ghost, Bat, Imp, Monster
)
from ui import UI
from audio import Audio

class Game:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.state = "menu"
        self.score = 0
        self.high_score = 0
        self.lives = STARTING_LIVES
        self.frames = 0
        self.scroll_progress = 0
        self.monster_spawn_timer = 0

        self.world = World()
        self.player = Player()
        self.monsters = []
        self.ui = UI()
        self.audio = Audio()
        self.start_menu()

    def start_game(self):
        self.state = "playing"
        self.score = 0
        self.lives = 3
        self.scroll_progress = 0
        self.scroll_speed = INITIAL_SCROLL_SPEED
        self.monster_spawn_timer = 0
        self.monsters.clear()
        self.player.x = 150.0
        self.player.y = float(GROUND_Y)
        self.player.vel_x = 0.0
        self.player.vel_y = 0.0
        self.player.on_ground = True
        self.player.invincible = 0
        self.player.alive = True

    def finish_game(self):
        self.state = "game_over"
        if self.score > self.high_score:
            self.high_score = self.score
        self.audio.stop_music()
        self.audio.play_death()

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

    def handle_playing(self, events):
        self.frames += 1
        keys = pygame.key.get_pressed()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    self.player.jump()
                elif event.key == pygame.K_ESCAPE:
                    return True

        if keys[pygame.K_LEFT]:
            self.player.vel_x = -PLAYER_WALK_SPEED
            self.player.facing_right = False
        elif keys[pygame.K_RIGHT]:
            self.player.vel_x = PLAYER_WALK_SPEED
            self.player.facing_right = True
        else:
            self.player.vel_x = 0.0

        self.player.update(self.world.platforms)
        self.world.update()
        self.update_playing()
        self.check_collisions()

    def handle_game_over(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.start_game()
                elif event.key == pygame.K_q:
                    return True
                elif event.key == pygame.K_ESCAPE:
                    return True

        self.frames = (self.frames + 1) % 20

    def update_playing(self):
        self.scroll_progress += self.scroll_speed

        if self.scroll_progress >= 2000:
            self.scroll_progress = 0

        self.scroll_speed = min(MAX_SCROLL_SPEED,
                               self.scroll_speed + SCROLL_ACCEL)

        for monster in self.monsters:
            monster.update(self.scroll_speed)

        # Remove dead monsters and off-screen monsters
        self.monsters = [m for m in self.monsters if m.alive and m.x > -100]

        self.spawn_monsters()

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
        if MonsterClass == Bat:
            spawn_y = GROUND_Y - 160    # bat starts high and swoops down
        elif MonsterClass == Ghost:
            spawn_y = GROUND_Y - 80    # ghost floats; y overridden each frame anyway
        else:
            spawn_y = GROUND_Y         # Gargoyle, Imp — ground level
        self.monsters.append(MonsterClass(SCREEN_W + 50, spawn_y, self.scroll_speed))

    def draw_playing(self):
        self.world.draw(self.screen)

        for monster in self.monsters:
            monster.draw(self.screen)

        self.player.draw(self.screen)

        self.ui.draw_hud(self.screen, self.score, self.lives)

    def draw_menu(self):
        self.world.draw(self.screen)
        self.ui.draw_menu(self.screen, self.frames)

    def draw_game_over(self):
        self.world.draw(self.screen)
        self.ui.draw_game_over(self.screen, self.score, self.high_score)

    def run(self):
        running = True

        while running:
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        if self.audio.enabled:
                            self.audio.stop_music()
                            self.audio.enabled = False
                        else:
                            self.audio.enabled = True
                            self.audio.play('switch')

            if self.state == "menu":
                if self.handle_menu(events):
                    running = False
                self.menu_results = self.state
                self.draw_menu()

            elif self.state == "playing":
                self.handle_playing(events)
                self.game_state = None
                self.draw_playing()

            elif self.state == "game_over":
                if self.handle_game_over(events):
                    running = False
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

        self.audio.stop_music()
        return running