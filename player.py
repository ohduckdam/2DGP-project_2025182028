import math

from pico2d import load_image, get_canvas_width, get_canvas_height
from sdl2 import (SDL_KEYDOWN, SDL_KEYUP, SDLK_w, SDLK_a, SDLK_s, SDLK_d,
                  SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN, SDL_MOUSEBUTTONUP,
                  SDL_MOUSEWHEEL, SDL_BUTTON_LEFT)
from transitions import Machine

import augment
import game_framework

# ---- 수치 (기획서 기준, 나중에 밸런스 조정) ----
MOVE_SPEED = 200          # 이동 속도 (px/초)
MAX_OIL = 100.0
OIL_DRAIN = {'SPREAD': 2.0, 'FOCUS': 1.0}   # 모드별 초당 기름 소모
RADIUS = 20               # 충돌 반지름
INVINCIBLE_TIME = 1.0     # 맞은 뒤 무적 시간 (초)

# ---- 스프라이트 ----
FRAME_W, FRAME_H = 88, 80                 # horong_sheet.png 한 칸 크기 (4칸: 대기, 걷기1~3)
DRAW_W, DRAW_H = 66, 60                   # 화면에 그릴 크기
RUN_FRAMES = [1, 2, 3, 2]                 # 걷기 애니메이션 순서
RUN_FPS = 8                               # 걷기 애니메이션 초당 프레임

MOVE_KEYS = {SDLK_w: (0, 1), SDLK_s: (0, -1), SDLK_a: (-1, 0), SDLK_d: (1, 0)}


class Idle:
    def enter(self, player):
        player.frame = 0

    def do(self, player):
        pass

    def draw(self, player):
        player.draw_frame(0)


class Run:
    def enter(self, player):
        player.frame = 0

    def do(self, player):
        player.frame = (player.frame + RUN_FPS * game_framework.frame_time) % len(RUN_FRAMES)
        dx, dy = player.dir_x, player.dir_y
        if dx and dy:                         # 대각선은 같은 속도가 되도록 정규화
            dx, dy = dx / math.sqrt(2), dy / math.sqrt(2)
        speed = MOVE_SPEED * augment.move_speed_mult()
        player.x += dx * speed * game_framework.frame_time
        player.y += dy * speed * game_framework.frame_time
        half_w, half_h = DRAW_W // 2, DRAW_H // 2
        player.x = max(half_w, min(get_canvas_width() - half_w, player.x))
        player.y = max(half_h, min(get_canvas_height() - half_h, player.y))

    def draw(self, player):
        player.draw_frame(RUN_FRAMES[int(player.frame)])


class Player:
    def __init__(self):
        self.x, self.y = get_canvas_width() // 2, get_canvas_height() // 2
        self.image = load_image('resource/horong_sheet.png')
        self.frame = 0
        self.dir_x, self.dir_y = 0, 0
        self.face_dir = 1                     # 1: 오른쪽, -1: 왼쪽
        self.pressed_keys = set()

        # 빛
        self.oil = MAX_OIL
        self.light_mode = 'SPREAD'            # 'SPREAD'(확산) 또는 'FOCUS'(집중)
        self.wheel_mode = 'SPREAD'            # 휠로 고른 모드
        self.left_button_held = False         # 좌클릭을 누르는 동안은 집중 (휠이 불편할 때 대안)
        self.mouse_x, self.mouse_y = self.x + 100, self.y
        self.radius = RADIUS
        self.invincible = 0.0                 # 남은 무적 시간
        self.xp = 0                           # 빛 조각 (경험치)
        self.level = 1
        self.pending_levelups = 0             # 아직 고르지 않은 레벨업 수
        self.augments = {}                    # 증강 키 → 단계

        self.states = {'IDLE': Idle(), 'RUN': Run()}
        self.machine = Machine(
            model=self,
            states=['IDLE', 'RUN'],
            transitions=[
                {'trigger': 'start_run', 'source': 'IDLE', 'dest': 'RUN'},
                {'trigger': 'stop_run', 'source': 'RUN', 'dest': 'IDLE'},
            ],
            initial='IDLE',
            auto_transitions=False,
        )

    def on_enter_IDLE(self):
        self.states['IDLE'].enter(self)

    def on_enter_RUN(self):
        self.states['RUN'].enter(self)

    # ---- 빛 ----
    @property
    def aim_angle(self):
        """호롱에서 마우스를 향하는 각도 (라디안, 오른쪽 0, 반시계 방향 +)"""
        return math.atan2(self.mouse_y - self.y, self.mouse_x - self.x)

    def update_light_mode(self):
        self.light_mode = 'FOCUS' if self.left_button_held else self.wheel_mode

    # ---- 입력 ----
    def handle_event(self, event):
        if event.type == SDL_MOUSEMOTION:
            self.mouse_x, self.mouse_y = event.x, get_canvas_height() - 1 - event.y
            return
        if event.type == SDL_MOUSEWHEEL:
            self.wheel_mode = 'SPREAD' if event.wheel > 0 else 'FOCUS'
            self.update_light_mode()
            return
        if event.type in (SDL_MOUSEBUTTONDOWN, SDL_MOUSEBUTTONUP) and event.button == SDL_BUTTON_LEFT:
            self.left_button_held = (event.type == SDL_MOUSEBUTTONDOWN)
            self.mouse_x, self.mouse_y = event.x, get_canvas_height() - 1 - event.y
            self.update_light_mode()
            return

        if event.type not in (SDL_KEYDOWN, SDL_KEYUP) or event.key not in MOVE_KEYS:
            return
        if event.type == SDL_KEYDOWN:
            self.pressed_keys.add(event.key)
        else:
            self.pressed_keys.discard(event.key)

        self.dir_x = sum(MOVE_KEYS[k][0] for k in self.pressed_keys)
        self.dir_y = sum(MOVE_KEYS[k][1] for k in self.pressed_keys)
        if self.dir_x != 0:
            self.face_dir = self.dir_x

        moving = self.dir_x != 0 or self.dir_y != 0
        if moving and self.state == 'IDLE':
            self.start_run()
        elif not moving and self.state == 'RUN':
            self.stop_run()

    def pause(self):
        self.pressed_keys.clear()
        self.dir_x, self.dir_y = 0, 0
        self.left_button_held = False
        self.update_light_mode()
        if self.state == 'RUN':
            self.stop_run()

    # ---- 피격 / 아이템 ----
    def hit(self, damage):
        if self.invincible > 0:
            return
        damage *= augment.damage_taken_mult()
        self.oil = max(0.0, self.oil - damage)
        self.invincible = INVINCIBLE_TIME

    def add_oil(self, amount):
        self.oil = min(MAX_OIL, self.oil + amount)

    def add_xp(self, amount):
        self.xp += amount
        while self.xp >= self.xp_needed():
            self.xp -= self.xp_needed()
            self.level += 1
            self.pending_levelups += 1

    def xp_needed(self):
        """다음 레벨까지 필요한 빛 조각"""
        return 4 + 2 * self.level

    def handle_collision(self, group, other):
        if group == 'player:enemy':
            self.hit(other.contact_damage)
        elif group == 'player:oil':
            self.add_oil(other.amount)
        elif group == 'player:shard':
            self.add_xp(other.amount)

    # ---- 매 프레임 ----
    def update(self):
        self.states[self.state].do(self)
        self.oil = max(0.0, self.oil - OIL_DRAIN[self.light_mode] * game_framework.frame_time)
        self.invincible = max(0.0, self.invincible - game_framework.frame_time)

    def draw_frame(self, index):
        flip = '' if self.face_dir == 1 else 'h'
        self.image.clip_composite_draw(index * FRAME_W, 0, FRAME_W, FRAME_H,
                                       0, flip, self.x, self.y, DRAW_W, DRAW_H)

    def draw(self):
        if self.invincible > 0 and int(self.invincible * 10) % 2 == 0:    # 무적 시간에는 깜빡임
            return
        self.states[self.state].draw(self)
