import pygame
from pygame.locals import *
from time import time
from sys import exit

from constants import *
from graphics import *

pygame.init()
pygame.font.init()
pygame.mixer.init()
pygame.display.set_icon(pygame.image.load("simba.ico"))
pygame.display.set_caption("The Lion King Arcade")
pygame.mouse.set_visible(False)

SCREEN_SIZE = 800, 600
CANVAS_SIZE = 400, 300
FONT1 = pygame.font.Font('press-start-2p.ttf', 8)
FONT2 = pygame.font.Font('press-start-2p.ttf', 16)
CLOCK = pygame.time.Clock()

# music and sounds
sel_sound = pygame.mixer.Sound("sfx/select.mp3")
my_sound = pygame.mixer.Sound("sfx/950_1024.mp3")
jump = pygame.mixer.Sound("sfx/jump.mp3")
roar = pygame.mixer.Sound("sfx/roar.mp3")
spin = pygame.mixer.Sound("sfx/spin.mp3")
ring = pygame.mixer.Sound("sfx/ring.mp3")
power_up = pygame.mixer.Sound("sfx/power_up.mp3")
one_up = pygame.mixer.Sound("sfx/1up.mp3")
hurt = pygame.mixer.Sound("sfx/hurt.mp3")
death = pygame.mixer.Sound("sfx/die.mp3")
lvl_complete = pygame.mixer.Sound("sfx/level_completed.mp3")


class TheLionKingArcade:
    def __init__(self):
        self.fullscreen_mode = False
        self.fullscreen = FULLSCREEN | HWSURFACE | DOUBLEBUF  # HW = hardware
        self.screen = pygame.display.set_mode(SCREEN_SIZE, SRCALPHA)  # pygame.SRCALPHA - przezroczystość
        self.canvas = pygame.Surface(CANVAS_SIZE, SRCALPHA)
        self.screen_state = START_STATE
        self.mouse_pressed = False  # czy naciśnięty jest dowolny klawisz myszy
        self.selected = 1  # w menu głównym
        self.start_time = time()
        self.lvl_map = None
        self.player1_rect = pygame.Rect(SIMBA_RECT)
        self.player2_rect = pygame.Rect(HYENA_RECT)
        self.multiplayer = False

        # stan gry
        self.player1_lives = 4
        self.player2_lives = 4
        self.player1_health = 4
        self.player2_health = 4
        self.player1_score = 0
        self.player2_score = 0
        self.player1_rings = 0
        self.player2_rings = 0
        self.time_left = 0

        # stan gracza 1
        self.simba_moving_left = False
        self.simba_moving_right = False
        self.simba_vertical_momentum = 0
        self.simba_air_timer = 0
        self.simba_up_pressed = False
        self.simba_down_pressed = False
        self.simba_roaring = False
        self.simba_rolling = False
        self.simba_press_time = None  # wymagane do funkcji patrzenia postaci gracza w górę w i dół
        self.simba_flashing_time = None
        self.simba_action = None
        self.simba_frame = None
        self.simba_flip = False
        self.simba_animation_frames = {}

        # stan gracza 2
        self.hyena_moving_left = False
        self.hyena_moving_right = False
        self.hyena_vertical_momentum = 0
        self.hyena_air_timer = 0
        self.hyena_up_pressed = False
        self.hyena_down_pressed = False
        self.hyena_roaring = False
        self.hyena_rolling = False
        self.hyena_press_time = None  # wymagane do funkcji patrzenia postaci gracza w górę w i dół
        self.hyena_flashing_time = None
        self.hyena_action = None
        self.hyena_frame = None
        self.hyena_flip = False
        self.hyena_animation_frames = {}

        # kolizje gracza 1
        self.simba_collisions = None
        self.simba_ring_collisions = None
        self.simba_heart_collisions = None
        self.simba_one_up_collisions = None
        self.simba_enemy_collisions = None
        self.simba_switch_collisions = None
        self.simba_flag_collisions = None

        # kolizje gracza 2
        self.hyena_collisions = None
        self.hyena_ring_collisions = None
        self.hyena_heart_collisions = None
        self.hyena_one_up_collisions = None
        self.hyena_enemy_collisions = None
        self.hyena_switch_collisions = None
        self.hyena_flag_collisions = None

        self.enemy_x = 0                # ruch przeciwników
        self.true_scroll = [0, 0]       # przewijanie ekranu
        self.switch_pressed = False
        self.looking_time = None        # do patrzenia w górę i w dół

        # W kwadratowych nawiasach podajemy, ile ma trwać każda pojedyncza klatka
        self.animation_database1 = {'idle': self.load_animation1('sprites/simba/idle', [8, 8, 8, 8, 8, 8, 8, 8, 8]),
                                    'run': self.load_animation1('sprites/simba/run', [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
                                                                                      4, 4]),
                                    'jump': self.load_animation1('sprites/simba/jump', [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
                                                                                        8, 8, 8]),
                                    'roar': self.load_animation1('sprites/simba/roar', [8, 8, 8, 8, 8, 8, 8, 8, 8]),
                                    'roll': self.load_animation1('sprites/simba/roll', [8, 8, 8, 8, 8, 8, 8, 8]),
                                    'up': self.load_animation1('sprites/simba/up', [8, 8, 2048]),
                                    'crouch': self.load_animation1('sprites/simba/crouch', [8, 8, 2048]),
                                    'die': self.load_animation1('sprites/simba/die', [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
                                                                                      8, 8, 8, 8, 24, 8, 8, 8, 8, 8, 8,
                                                                                      256])}
        self.animation_database2 = {'h_idle': self.load_animation2('sprites/hyena/h_idle', [8]),
                                    'h_run': self.load_animation2('sprites/hyena/h_run', [4, 4, 4, 4, 4, 4, 4, 4, 4,
                                                                                          4, 4, 4]),
                                    'h_die': self.load_animation2('sprites/hyena/h_die', [8, 8, 8, 8, 8, 8, 8, 8, 256])}

        self.tile_rects = 0
        self.ring_rects = 0
        self.heart_rects = 0
        self.one_up_rects = 0
        self.enemy_rects = 0
        self.switch_rects = 0
        self.flag_rects = 0

        self.camera_switched = False

        self.screen_state = START_STATE
        pygame.mixer.music.load("music/main_menu.mp3")
        pygame.mixer.music.play(-1)

    def load_level(self):
        """Załaduj mapę danego poziomu"""
        self.time_left = 400

        f = open("level_map.txt", 'r')  # 'r' - read, 'w' - write
        data = f.read()
        f.close()
        data = data.split('\n')
        level_map = []
        for row in data:
            level_map.append(list(row))

        self.simba_moving_right = False
        self.simba_moving_left = False
        self.simba_vertical_momentum = 0
        self.simba_air_timer = 0
        self.simba_up_pressed = False
        self.simba_down_pressed = False
        self.simba_roaring = False
        self.simba_rolling = False
        self.simba_press_time = None
        self.simba_action = 'idle'
        self.simba_frame = 0
        self.simba_flip = False

        if self.multiplayer:
            self.hyena_moving_left = False
            self.hyena_moving_right = False
            self.hyena_vertical_momentum = 0
            self.hyena_air_timer = 0
            self.hyena_action = 'h_idle'
            self.hyena_frame = 0
            self.hyena_flip = False

        return level_map

    def load_animation1(self, path, frame_durations):
        """Animacja postaci gracza 1"""
        animation_name = path.split('/')[-1]
        animation_frame_data = []
        n = 0
        for frame in frame_durations:
            animation_frame_id = animation_name + str(n)
            img_loc = path + '/' + animation_frame_id + '.png'
            # np. sprites/simba/idle/idle0.png
            animation_image = pygame.image.load(img_loc)
            self.simba_animation_frames[animation_frame_id] = animation_image.copy()
            for f in range(frame):
                animation_frame_data.append(animation_frame_id)
            n += 1
        return animation_frame_data

    def load_animation2(self, path, frame_durations):
        """Animacja postaci gracza 2"""
        animation_name = path.split('/')[-1]
        animation_frame_data = []
        n = 0
        for frame in frame_durations:
            animation_frame_id = animation_name + str(n)
            img_loc = path + '/' + animation_frame_id + '.png'
            animation_image = pygame.image.load(img_loc)
            self.hyena_animation_frames[animation_frame_id] = animation_image.copy()
            for f in range(frame):
                animation_frame_data.append(animation_frame_id)
            n += 1
        return animation_frame_data

    @staticmethod
    def change_action(action_var, frame, new_value):
        """Zmiana animacji postaci gracza"""
        if action_var != new_value:
            action_var = new_value
            frame = 0
        return action_var, frame

    @staticmethod
    def collision_test(rect, tiles):
        hit_list = []
        for tile_collision in tiles:
            if rect.colliderect(tile_collision):
                hit_list.append(tile_collision)
        return hit_list

    def move(self, rect, movement, tiles):
        """Dotyczy platform"""
        collision_types = {'top': False, 'bottom': False, 'right': False, 'left': False}
        rect.x += movement[0]
        hit_list = self.collision_test(rect, tiles)

        for tile_img in hit_list:
            if movement[0] > 0:
                rect.right = tile_img.left
                collision_types['right'] = True
            elif movement[0] < 0:
                rect.left = tile_img.right
                collision_types['left'] = True
        rect.y += movement[1]
        hit_list = self.collision_test(rect, tiles)
        for tile_obj in hit_list:
            if movement[1] > 0:
                rect.bottom = tile_obj.top
                collision_types['bottom'] = True
            elif movement[1] < 0:
                rect.top = tile_obj.bottom
                collision_types['top'] = True
        return rect, collision_types

    def touch(self, rect, tiles):
        """Dotyczy obiektów do zdobycia i przeciwników"""
        collision_data = self.collision_test(rect, tiles)
        return collision_data

    def restart(self):
        self.lvl_map = self.load_level()
        self.player1_rect.x, self.player1_rect.y = SIMBA_RECT[0], SIMBA_RECT[1]
        self.player1_health = 4
        if self.multiplayer:
            self.player2_rect.x, self.player2_rect.y = HYENA_RECT[0], HYENA_RECT[1]
            self.player2_health = 4
        self.true_scroll = [0, 0]
        self.time_left = 400
        pygame.mixer.music.load("music/level.mp3")
        pygame.mixer.music.play()

    def ring_collect(self, player):
        """Zdobycie pierścienia"""
        ring.play()
        if player == 'simba':
            self.player1_score += 100
            if self.player1_rings < 99:
                self.player1_rings += 1
            else:
                self.player1_rings = 0
                self.extra_life('simba')
        else:
            self.player2_score += 100
            if self.player2_rings < 99:
                self.player2_rings += 1
            else:
                self.player2_rings = 0
                self.extra_life('hyena')

    def heal(self, player):
        """Zdobycie serca"""
        power_up.play()
        if player == 'simba':
            self.player1_score += 200
            if self.player1_health < 4:
                self.player1_health += 1
        else:
            self.player2_score += 200
            if self.player2_health < 4:
                self.player2_health += 1

    def loose_hp(self, player):
        """Otrzymanie obrażenia"""
        hurt.play()
        if player == 'simba':
            if self.player1_health > 1:
                self.player1_health -= 1
            else:
                self.player1_health = 4
                self.death('simba')
        else:
            if self.player2_health > 1:
                self.player2_health -= 1
            else:
                self.player2_health = 4
                self.death('hyena')

    def death(self, player):
        """Utrata życia"""
        if player == 'simba':
            self.player1_lives -= 1
            pygame.mixer.music.stop()
            death.play()
            self.screen_state = DEATH1_STATE
            self.start_time = time()
            if self.player1_lives > 0:
                self.player1_health = 4
                self.enemy_x = 0
                self.switch_pressed = False
        else:
            self.player2_lives -= 1
            pygame.mixer.music.stop()
            death.play()
            self.screen_state = DEATH2_STATE
            self.start_time = time()
            if self.player2_lives > 0:
                self.player2_health = 4
                self.enemy_x = 0
                self.switch_pressed = False

    def extra_life(self, player):
        """Dodatkowe życie"""
        one_up.play()
        if player == 'simba' and self.player1_lives < 99:  # Limit ilości żyć
            self.player1_lives += 1
        elif self.player2_lives < 99:
            self.player2_lives += 1

    def level_complete(self):
        """Ukończenie poziomu"""
        pygame.mixer.music.stop()
        lvl_complete.play()
        self.screen_state = COMPLETED_STATE

    def selection_in_menu(self):
        sel_sound.play()
        if self.selected == 1:
            self.lvl_map = self.load_level()
            self.screen_state = SINGLE_PLAYER_STATE
            pygame.mixer.music.stop()
            pygame.mixer.music.load("music/level.mp3")
            pygame.mixer.music.play(-1)
            self.time_left = 400
        if self.selected == 2:
            self.multiplayer = True
            self.lvl_map = self.load_level()
            self.screen_state = MULTI_PLAYER_STATE
            pygame.mixer.music.stop()
            pygame.mixer.music.load("music/level.mp3")
            pygame.mixer.music.play(-1)
            self.time_left = 400
        elif self.selected == 3:
            self.screen_state = TUTORIAL_STATE
        elif self.selected == 4:
            exit()

    def looking_up(self):
        self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'up')

    def looking_down(self):
        self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'crouch')

    def back_to_idle(self):
        self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'idle')

    def lion_cub_roar(self):
        roar.play()
        self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'roar')

    def lion_cub_spin(self):
        spin.play()
        self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'roll')

    def single_player_mode(self):
        """Funkcja odpowiedzialna za poziom w trybie 1 gracza"""
        self.time_left -= 1 / FPS * 2
        self.canvas.blit(pridelands, (0, 0))

        if self.simba_flashing_time is not None:
            self.simba_flashing_time -= 1 / FPS
            if self.simba_flashing_time <= 0:
                self.simba_flashing_time = None

        # ruch przeciwników
        if int(self.time_left) % 4 >= 2:
            self.enemy_x += ENEMY_SPEED
            # obracanie przeciwników, gdy idą w prawo
            enemy1 = pygame.transform.flip(tileF, True, False)
            enemy2 = pygame.transform.flip(tileG, True, False)
        else:
            self.enemy_x -= ENEMY_SPEED
            enemy1 = tileF
            enemy2 = tileG

        # animacja pierścienia
        if int(self.time_left * 2) % 4 == 0:
            ring_tile = tileB1
        elif int(self.time_left * 2) % 4 == 1:
            ring_tile = tileB2
        elif int(self.time_left * 2) % 4 == 2:
            ring_tile = tileB3
        else:
            ring_tile = tileB4

        # przełącznik i pojawiające się / znikające bloki
        green_blocks = tile6_1 if not self.switch_pressed else tile6_2
        switch = tileS1 if not self.switch_pressed else tileS2

        # Tekst i piktogramy
        self.canvas.blit(simba_lives, (8, 0))
        text1 = FONT1.render(f'X {self.player1_lives:02d}', True, WHITE)
        self.canvas.blit(text1, (36, 2))
        for hp in range(self.player1_health):
            self.canvas.blit(heart, (36 + 10 * hp, 14))
        text2 = FONT1.render(f"{self.player1_score:06d}", True, WHITE)
        self.canvas.blit(text2, (36, 26))
        self.canvas.blit(tileB1, (8, 38))
        text3 = FONT1.render(f'X {self.player1_rings:02d}', True, WHITE)
        self.canvas.blit(text3, (36, 44))
        text4 = FONT1.render("TIME", True, WHITE)
        self.canvas.blit(text4, (200, 8))
        text5 = FONT1.render(f"{int(self.time_left):03d}", True, WHITE)
        self.canvas.blit(text5, (205, 20))

        # Przewijanie ekranu
        if not self.camera_switched:
            self.true_scroll[0] += (self.player1_rect.x - self.true_scroll[0] - 180) / 20
            self.true_scroll[1] += (self.player1_rect.y - self.true_scroll[1] - 119) / 20
        scroll = self.true_scroll.copy()

        if self.simba_up_pressed:
            self.looking_time += 1 / FPS * 2
            if 2 < self.looking_time < 2.5:
                scroll[1] -= LOOK_UP_DOWN * (self.looking_time - 2)
            elif self.looking_time >= 2.5:
                scroll[1] -= LOOK_UP_DOWN
        if self.simba_down_pressed:
            self.looking_time += 1 / FPS * 2
            if 2 < self.looking_time < 2.5:
                scroll[1] += LOOK_UP_DOWN * (self.looking_time - 2)
            elif self.looking_time >= 2.5:
                scroll[1] += LOOK_UP_DOWN

        scroll[0] = int(scroll[0])
        scroll[1] = int(scroll[1])

        # Obiekty na mapie poziomu
        self.tile_rects = []
        self.ring_rects = []
        self.heart_rects = []
        self.one_up_rects = []
        self.enemy_rects = []
        self.switch_rects = []
        self.flag_rects = []

        # Wyświetlanie obiektów na mapie poziomu
        y = 0
        for layer in self.lvl_map:
            x = 0
            for tile in layer:
                if tile == '1':
                    self.canvas.blit(tile1, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == '2':
                    self.canvas.blit(tile2, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == '3':
                    self.canvas.blit(tile3, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == '4':
                    self.canvas.blit(tile4, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == '5':
                    self.canvas.blit(tile5, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == '6':
                    self.canvas.blit(green_blocks, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    if not self.switch_pressed:
                        self.tile_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == 'A':
                    self.canvas.blit(tileA, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.one_up_rects.append(pygame.Rect(x * 16, y * 16, 23, 16))
                if tile == 'B':
                    self.canvas.blit(ring_tile, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.ring_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == 'C':
                    self.canvas.blit(tileC, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.heart_rects.append(pygame.Rect(x * 16, y * 16, 20, 32))
                if tile == 'D':
                    self.canvas.blit(tileD, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.flag_rects.append(pygame.Rect(x * 16, y * 16, 24, 32))
                if tile == 'E':
                    self.canvas.blit(tileE, (x * 16 - scroll[0], y * 16 - scroll[1]))
                if tile == 'F':
                    self.canvas.blit(enemy1, ((x + self.enemy_x) * 16 - scroll[0], y * 16 - scroll[1]))
                    self.enemy_rects.append(pygame.Rect((x + self.enemy_x) * 16, y * 16, 35, 32))
                if tile == 'G':
                    self.canvas.blit(enemy2, ((x + self.enemy_x) * 16 - scroll[0], y * 16 - scroll[1]))
                    self.enemy_rects.append(pygame.Rect((x + self.enemy_x) * 16, y * 16, 33, 32))
                if tile == 'H':
                    self.canvas.blit(tileH, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.enemy_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                if tile == 'S':
                    self.canvas.blit(switch, (x * 16 - scroll[0], y * 16 - scroll[1]))
                    self.switch_rects.append(pygame.Rect(x * 16, y * 16, 16, 16))
                x += 1
            y += 1

        # Poruszanie się postaci gracza
        simba_movement = [0, 0]
        if self.simba_moving_left:
            simba_movement[0] -= PLAYER_SPEED
        if self.simba_moving_right:
            simba_movement[0] += PLAYER_SPEED
        simba_movement[1] += self.simba_vertical_momentum
        self.simba_vertical_momentum += 0.16
        if self.simba_vertical_momentum > 3:
            self.simba_vertical_momentum = 3

        # Zmiana animacji postaci gracza
        if simba_movement[0] > 0:
            self.simba_flip = False
            self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'run')
        if simba_movement[0] < 0:
            self.simba_flip = True
            self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'run')
        if simba_movement[1] < 0:
            self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'jump')
        if simba_movement[0] == simba_movement[1] == 0 and not self.simba_up_pressed and not self.simba_down_pressed \
                and not self.simba_roaring and not self.simba_rolling:
            self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'idle')

        # Rodzaje kolizji
        player1_rect, self.simba_collisions = self.move(self.player1_rect, simba_movement, self.tile_rects)
        self.simba_ring_collisions = self.touch(self.player1_rect, self.ring_rects)
        self.simba_heart_collisions = self.touch(self.player1_rect, self.heart_rects)
        self.simba_one_up_collisions = self.touch(self.player1_rect, self.one_up_rects)
        self.simba_enemy_collisions = self.touch(self.player1_rect, self.enemy_rects)
        self.simba_switch_collisions = self.touch(self.player1_rect, self.switch_rects)
        self.simba_flag_collisions = self.touch(self.player1_rect, self.flag_rects)

        # Kolizje z powierzchnią
        if self.simba_collisions['bottom']:
            self.simba_air_timer = 0
            self.simba_vertical_momentum = 0
        else:
            self.simba_air_timer += 1

        if self.simba_collisions['top']:
            self.simba_air_timer += 0
            self.simba_vertical_momentum = 0

        # Kolizje z pierścieniami i powerupami
        if self.simba_ring_collisions:  # Jeśli lista ring_collisions[] nie jest pusta
            self.ring_collect('simba')
            # usunięcie obiektu z lvl_map
            x = int(self.simba_ring_collisions[0][0] / 16)
            y = int(self.simba_ring_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.simba_heart_collisions:
            self.heal('simba')
            x = int(self.simba_heart_collisions[0][0] / 16)
            y = int(self.simba_heart_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.simba_one_up_collisions:
            self.extra_life('simba')
            x = int(self.simba_one_up_collisions[0][0] / 16)
            y = int(self.simba_one_up_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.simba_enemy_collisions and not self.simba_flashing_time:
            self.loose_hp('simba')
            if self.player1_health in (1, 2, 3):
                self.simba_flashing_time = 3
        if self.simba_flag_collisions:
            self.level_complete()

        # Wyświetlanie animacji postaci gracza
        if not self.simba_flashing_time or (self.simba_flashing_time and (int(self.time_left * 10) % 2 == 0)):
            self.simba_frame += 1
            if self.simba_frame >= len(self.animation_database1[self.simba_action]):
                self.simba_frame = 0
            simba_img_id = self.animation_database1[self.simba_action][self.simba_frame]
            simba_img = self.simba_animation_frames[simba_img_id]
            self.canvas.blit(pygame.transform.flip(simba_img, self.simba_flip, False),
                             (player1_rect.x - scroll[0], player1_rect.y - scroll[1]))

        # Spadnięcie w przepaść lub koniec czasu
        if self.player1_rect.y > 400 or self.time_left <= 0:
            self.death('simba')

    def multi_player_mode(self):
        self.single_player_mode()  # wykonywanie wszystkiego, co robi poprzednia funkcja

        if self.hyena_flashing_time is not None:
            self.hyena_flashing_time -= 1 / FPS
            if self.hyena_flashing_time <= 0:
                self.hyena_flashing_time = None

        self.canvas.blit(hyena_lives, (318, 0))
        text8 = FONT1.render(f'X {self.player2_lives:02d}', True, WHITE)
        self.canvas.blit(text8, (346, 2))
        for hp in range(self.player2_health):
            self.canvas.blit(heart, (346 + 10 * hp, 14))
        text9 = FONT1.render(f"{self.player2_score:06d}", True, WHITE)
        self.canvas.blit(text9, (346, 26))
        self.canvas.blit(tileB1, (318, 38))
        text10 = FONT1.render(f'X {self.player2_rings:02d}', True, WHITE)
        self.canvas.blit(text10, (346, 44))

        if self.camera_switched:
            self.true_scroll[0] += (self.player2_rect.x - self.true_scroll[0] - 180) / 20
            self.true_scroll[1] += (self.player2_rect.y - self.true_scroll[1] - 119) / 20
        scroll = self.true_scroll.copy()

        if self.simba_up_pressed:
            self.looking_time += 1 / FPS * 2
            if 2 < self.looking_time < 2.5:
                scroll[1] -= LOOK_UP_DOWN * (self.looking_time - 2)
            elif self.looking_time >= 2.5:
                scroll[1] -= LOOK_UP_DOWN
        if self.simba_down_pressed:
            self.looking_time += 1 / FPS * 2
            if 2 < self.looking_time < 2.5:
                scroll[1] += LOOK_UP_DOWN * (self.looking_time - 2)
            elif self.looking_time >= 2.5:
                scroll[1] += LOOK_UP_DOWN

        scroll[0] = int(scroll[0])
        scroll[1] = int(scroll[1])

        # Poruszanie się postaci drugiego gracza
        hyena_movement = [0, 0]
        if self.hyena_moving_left:
            hyena_movement[0] -= PLAYER_SPEED
        if self.hyena_moving_right:
            hyena_movement[0] += PLAYER_SPEED
        hyena_movement[1] += self.hyena_vertical_momentum
        self.hyena_vertical_momentum += 0.16
        if self.hyena_vertical_momentum > 3:
            self.hyena_vertical_momentum = 3

        # Zmiana animacji postaci drugiego gracza
        if hyena_movement[0] > 0:
            self.hyena_flip = False
            self.hyena_action, self.hyena_frame = self.change_action(self.hyena_action, self.hyena_frame, 'h_run')
        if hyena_movement[0] < 0:
            self.hyena_flip = True
            self.hyena_action, self.hyena_frame = self.change_action(self.hyena_action, self.hyena_frame, 'h_run')
        if hyena_movement[0] == 0:
            self.hyena_action, self.hyena_frame = self.change_action(self.hyena_action, self.hyena_frame, 'h_idle')

        # Rodzaje kolizji
        player2_rect, self.hyena_collisions = self.move(self.player2_rect, hyena_movement, self.tile_rects)
        self.hyena_ring_collisions = self.touch(self.player2_rect, self.ring_rects)
        self.hyena_heart_collisions = self.touch(self.player2_rect, self.heart_rects)
        self.hyena_one_up_collisions = self.touch(self.player2_rect, self.one_up_rects)
        self.hyena_enemy_collisions = self.touch(self.player2_rect, self.enemy_rects)
        self.hyena_switch_collisions = self.touch(self.player2_rect, self.switch_rects)
        self.hyena_flag_collisions = self.touch(self.player2_rect, self.flag_rects)

        # Kolizje z powierzchnią
        if self.hyena_collisions['bottom']:
            self.hyena_air_timer = 0
            self.hyena_vertical_momentum = 0
        else:
            self.hyena_air_timer += 1

        if self.hyena_collisions['top']:
            self.hyena_air_timer += 0
            self.hyena_vertical_momentum = 0

        # Kolizje z pierścieniami i powerupami
        if self.hyena_ring_collisions:  # Jeśli lista ring_collisions[] nie jest pusta
            self.ring_collect('hyena')
            # usunięcie obiektu z lvl_map
            x = int(self.hyena_ring_collisions[0][0] / 16)
            y = int(self.hyena_ring_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.hyena_heart_collisions:
            self.heal('hyena')
            x = int(self.hyena_heart_collisions[0][0] / 16)
            y = int(self.hyena_heart_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.hyena_one_up_collisions:
            self.extra_life('hyena')
            x = int(self.hyena_one_up_collisions[0][0] / 16)
            y = int(self.hyena_one_up_collisions[0][1] / 16)
            self.lvl_map[y][x] = '0'
        if self.hyena_enemy_collisions and not self.hyena_flashing_time:
            self.loose_hp('hyena')
            if self.player2_health in (1, 2, 3):
                self.hyena_flashing_time = 3
        if self.hyena_flag_collisions:
            self.level_complete()

        # Wyświetlanie animacji postaci drugiego gracza
        if not self.hyena_flashing_time or (self.hyena_flashing_time and (int(self.time_left * 10) % 2 == 0)):
            self.hyena_frame += 1
            if self.hyena_frame >= len(self.animation_database2[self.hyena_action]):
                self.hyena_frame = 0
            hyena_img_id = self.animation_database2[self.hyena_action][self.hyena_frame]
            hyena_img = self.hyena_animation_frames[hyena_img_id]
            hyena_img_scaled = pygame.transform.scale(hyena_img, (int(hyena_img.get_size()[0] * 0.75),
                                                                  int(hyena_img.get_size()[1] * 0.75)))
            self.canvas.blit(pygame.transform.flip(hyena_img_scaled, self.hyena_flip, False),
                             (player2_rect.x - scroll[0], player2_rect.y - scroll[1]))

        if self.player2_rect.y > 400:
            self.death('hyena')

    def death1_animation(self):
        if abs(self.start_time - time()) < 5:
            self.simba_frame += 1
            self.simba_action, self.simba_frame = self.change_action(self.simba_action, self.simba_frame, 'die')
            if self.simba_frame >= len(self.animation_database1[self.simba_action]):
                self.simba_frame = 0
            player_img_id = self.animation_database1[self.simba_action][self.simba_frame]
            player_img = self.simba_animation_frames[player_img_id]
            self.canvas.blit(player_img, (180, 125))

        if abs(self.start_time - time()) >= 8:
            if self.player1_lives > 0:
                self.screen_state = SINGLE_PLAYER_STATE if not self.multiplayer else MULTI_PLAYER_STATE
                self.restart()
            else:
                exit()

    def death2_animation(self):
        if abs(self.start_time - time()) < 5:
            self.hyena_frame += 1
            self.hyena_action, self.hyena_frame = self.change_action(self.hyena_action, self.hyena_frame, 'h_die')
            if self.hyena_frame >= len(self.animation_database2[self.hyena_action]):
                self.hyena_frame = 0
            player_img_id = self.animation_database2[self.hyena_action][self.hyena_frame]
            player_img = self.hyena_animation_frames[player_img_id]
            player_img_scaled = pygame.transform.scale(player_img, (int(player_img.get_size()[0] * 0.75),
                                                                    int(player_img.get_size()[1] * 0.75)))
            self.canvas.blit(player_img_scaled, (180, 125))

        if abs(self.start_time - time()) >= 8:
            if self.player2_lives > 0:
                self.screen_state = MULTI_PLAYER_STATE
                self.restart()
            else:
                exit()

    def game_start(self):
        if abs(self.start_time - time()) <= 2:
            self.canvas.blit(FONT2.render("LISEK TOD PRESENTS", True, GREEN), (58, 140))
        if abs(self.start_time - time()) > 2:
            self.canvas.blit(start_background, (0, 0))
            if int(abs(self.start_time - time())) % 4 == 0:
                a_color = RED
            elif int(abs(self.start_time - time())) % 4 == 1:
                a_color = GREEN
            elif int(abs(self.start_time - time())) % 4 == 2:
                a_color = YELLOW
            else:
                a_color = CYAN
            text1 = FONT2.render("A R C A D E", False, a_color)
            self.canvas.blit(text1, (100, 58))

            if int(abs(self.start_time - time()) * 2) % 2 == 0:
                text2 = FONT2.render("PRESS ENTER!", False, YELLOW)
                self.canvas.blit(text2, (24, 240))

    def main_menu(self):
        """Menu główne"""
        self.canvas.blit(start_background, (0, 0))
        if int(abs(self.start_time - time())) % 4 == 0:
            a_color = RED
        elif int(abs(self.start_time - time())) % 4 == 1:
            a_color = GREEN
        elif int(abs(self.start_time - time())) % 4 == 2:
            a_color = YELLOW
        else:
            a_color = CYAN
        text1 = FONT2.render("A R C A D E", False, a_color)
        self.canvas.blit(text1, (100, 58))

        text2 = FONT2.render("1 PLAYER GAME", True, RED if self.selected == 1 else GREEN)
        self.canvas.blit(text2, (8, 158))
        text3 = FONT2.render("2 PLAYER GAME", True, RED if self.selected == 2 else GREEN)
        self.canvas.blit(text3, (8, 188))
        text4 = FONT2.render("HOW TO PLAY?", True, RED if self.selected == 3 else GREEN)
        self.canvas.blit(text4, (8, 218))
        text5 = FONT2.render("EXIT", True, RED if self.selected == 4 else GREEN)
        self.canvas.blit(text5, (8, 248))

    def level_completed(self):
        self.canvas.blit(completed, (0, 0))

    def how_to_play(self):
        self.canvas.blit(tutorial_background, (0, 0))

    def main_loop(self):
        while True:
            self.canvas.fill(BLACK)

            # FINITE STATEMENT MACHINES
            if self.screen_state == START_STATE:
                self.game_start()
            elif self.screen_state == MENU_STATE:
                self.main_menu()
            elif self.screen_state == SINGLE_PLAYER_STATE:
                self.single_player_mode()
            elif self.screen_state == MULTI_PLAYER_STATE:
                self.multi_player_mode()
            elif self.screen_state == DEATH1_STATE:
                self.death1_animation()
            elif self.screen_state == DEATH2_STATE:
                self.death2_animation()
            elif self.screen_state == COMPLETED_STATE:
                self.level_completed()
            elif self.screen_state == TUTORIAL_STATE:
                self.how_to_play()

            # PĘTLA EVENTÓW
            for event in pygame.event.get():
                if self.screen_state == START_STATE:
                    if event.type == KEYDOWN:
                        if event.key == K_RETURN and abs(self.start_time - time()) > 2:
                            sel_sound.play()
                            self.screen_state = MENU_STATE

                elif self.screen_state == MENU_STATE:
                    # ruch myszką
                    if event.type == MOUSEMOTION:
                        if 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 316 <= pygame.mouse.get_pos()[1] <= 343:
                            self.selected = 1
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 376 <= pygame.mouse.get_pos()[1] <= 403:
                            self.selected = 2
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 436 <= pygame.mouse.get_pos()[1] <= 463:
                            self.selected = 3
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 496 <= pygame.mouse.get_pos()[1] <= 526:
                            self.selected = 4

                    # kliknięcie myszką
                    if event.type == MOUSEBUTTONDOWN:
                        if 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 316 <= pygame.mouse.get_pos()[1] <= 343:
                            sel_sound.play()
                            self.selection_in_menu()
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 376 <= pygame.mouse.get_pos()[1] <= 403:
                            sel_sound.play()
                            self.selection_in_menu()
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 436 <= pygame.mouse.get_pos()[1] <= 463:
                            sel_sound.play()
                            self.selection_in_menu()
                        elif 20 <= pygame.mouse.get_pos()[0] <= 395 \
                                and 496 <= pygame.mouse.get_pos()[1] <= 526:
                            exit()

                    # klawiatura
                    if event.type == KEYDOWN:
                        if event.key == K_UP:
                            my_sound.play()
                            if self.selected != 1:
                                self.selected -= 1
                            else:
                                self.selected = 4
                        if event.key == K_DOWN:
                            my_sound.play()
                            if self.selected != 4:
                                self.selected += 1
                            else:
                                self.selected = 1
                        if event.key == K_RETURN:  # przycisk 'Enter'
                            self.selection_in_menu()

                elif self.screen_state == SINGLE_PLAYER_STATE or self.screen_state == MULTI_PLAYER_STATE:
                    if event.type == KEYDOWN:
                        if event.key == K_UP:
                            self.simba_up_pressed = True
                            self.looking_up()
                            self.looking_time = 0
                        if event.key == K_DOWN:
                            self.simba_down_pressed = True
                            self.looking_down()
                            self.looking_time = 0
                        if event.key == K_LEFT:
                            self.simba_moving_left = True
                        if event.key == K_RIGHT:
                            self.simba_moving_right = True
                        if event.key == K_z:
                            if self.simba_air_timer < 6:
                                self.simba_vertical_momentum = -5
                        if event.key == K_x:
                            self.simba_roaring = True
                            self.lion_cub_roar()
                        if event.key == K_c:
                            self.simba_rolling = True
                            self.lion_cub_spin()
                        if self.simba_switch_collisions and event.key == K_LCTRL:
                            my_sound.play()
                            self.switch_pressed = not self.switch_pressed

                    if event.type == KEYUP:
                        if event.key == K_UP:
                            self.simba_up_pressed = False
                            self.back_to_idle()
                            self.looking_time = None
                        if event.key == K_DOWN:
                            self.simba_down_pressed = False
                            self.back_to_idle()
                            self.looking_time = None
                        if event.key == K_LEFT:
                            self.simba_moving_left = False
                            self.back_to_idle()
                        if event.key == K_RIGHT:
                            self.simba_moving_right = False
                            self.back_to_idle()
                        if event.key == K_x:
                            self.back_to_idle()
                            self.simba_roaring = False
                        if event.key == K_c:
                            self.back_to_idle()
                            self.simba_rolling = False

                    if self.screen_state == MULTI_PLAYER_STATE:
                        if event.type == KEYDOWN:
                            if event.key == K_a:
                                self.hyena_moving_left = True
                            if event.key == K_d:
                                self.hyena_moving_right = True
                            if event.key == K_w:
                                if self.hyena_air_timer < 6:
                                    self.hyena_vertical_momentum = -5
                            if event.key == K_SPACE:
                                self.camera_switched = not self.camera_switched
                        if event.type == KEYUP:
                            if event.key == K_a:
                                self.hyena_moving_left = False
                            if event.key == K_d:
                                self.hyena_moving_right = False

                elif self.screen_state == COMPLETED_STATE:
                    if event.type == KEYDOWN:
                        if event.key == K_RETURN:
                            exit()

                elif self.screen_state == TUTORIAL_STATE:
                    if event.type == KEYDOWN:
                        if event.key == K_RETURN:
                            self.screen_state = MENU_STATE

                if event.type == pygame.QUIT:
                    exit()
                if event.type == MOUSEBUTTONDOWN:
                    self.mouse_pressed = True
                if event.type == MOUSEBUTTONUP:
                    self.mouse_pressed = False

                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        exit()
                    if event.key == K_F1:  # pełny ekran / widok w oknie
                        if self.fullscreen_mode:
                            self.screen = pygame.display.set_mode(SCREEN_SIZE, 0, SRCALPHA)
                        else:
                            self.screen = pygame.display.set_mode(SCREEN_SIZE, self.fullscreen, SRCALPHA)
                        self.fullscreen_mode = not self.fullscreen_mode

            self.screen.blit(pygame.transform.scale(self.canvas, SCREEN_SIZE), (0, 0))

            # łapkowy kursor
            if self.screen_state == MENU_STATE:
                self.screen.blit(cursor_1 if not self.mouse_pressed else cursor_2,
                                 (pygame.mouse.get_pos()[0] - 8, pygame.mouse.get_pos()[1] - 8))

            pygame.display.update()
            CLOCK.tick(FPS)


instance = TheLionKingArcade()


if __name__ == "__main__":
    instance.main_loop()
