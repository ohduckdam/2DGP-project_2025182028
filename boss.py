import math
import random

from pico2d import load_image, get_canvas_width, get_canvas_height

import augment
import game_framework
import game_world
import server
from enemy import BEAM_DPS, Ember, Shade, spawn

MAX_HP = 1000
SPEED = 60
CHASE_TIME = 4.0              # 패턴 사이에 추격하는 시간
CONTACT_DAMAGE = 20
TELEGRAPH_TIME = 1.0          # 돌진 전 예고선 시간
CHARGE_TIME = 1.0
CHARGE_SPEED = 400
CHARGE_DAMAGE = 25
ABSORB_TIME = 3.0             # 빛 흡수 시간
ABSORB_DRAIN = 5              # 초당 빨아들이는 기름
ABSORB_DAMAGE_MULT = 2        # 흡수 중에는 광선 피해 2배
SUMMON_INTERVAL = 10.0        # 체력 50% 이하에서 그림자 소환 간격
SUMMON_COUNT = 3


class Boss:
    """보스: 빛을 빨아들이는 그림자 달. 세 번째 밤이 끝나면 나타난다. (GLOW 레이어에 그린다)"""
    image = None
    red = None
    radius = 60
    draw_size = 160
    max_hp = MAX_HP

    def __init__(self):
        if Boss.image is None:
            Boss.image = load_image('resource/boss.png')
            Boss.red = load_image('resource/red.png')
        self.x, self.y = get_canvas_width() / 2, get_canvas_height() + 100     # 화면 위에서 내려온다
        self.hp = MAX_HP
        self.dead = False
        self.state = 'CHASE'
        self.timer = CHASE_TIME
        self.burning = 0.0
        self.ember_timer = 0.0
        self.charge_dir = 0.0
        self.summon_timer = 1.0             # 체력이 절반 아래로 내려가면 1초 뒤 첫 소환

    @property
    def contact_damage(self):
        return CHARGE_DAMAGE if self.state == 'CHARGE' else CONTACT_DAMAGE

    def angle_to_player(self):
        p = server.player
        return math.atan2(p.y - self.y, p.x - self.x)

    def next_pattern(self):
        pattern = random.choice(['CHARGE', 'ABSORB'])
        if pattern == 'CHARGE':
            self.state, self.timer = 'TELEGRAPH', TELEGRAPH_TIME
            self.charge_dir = self.angle_to_player()            # 예고하는 순간의 방향으로 돌진
        else:
            self.state, self.timer = 'ABSORB', ABSORB_TIME

    def update(self):
        dt = game_framework.frame_time
        self.timer -= dt
        if self.state == 'CHASE':
            a = self.angle_to_player()
            self.x += math.cos(a) * SPEED * dt
            self.y += math.sin(a) * SPEED * dt
            if self.timer <= 0:
                self.next_pattern()
        elif self.state == 'TELEGRAPH':
            if self.timer <= 0:
                self.state, self.timer = 'CHARGE', CHARGE_TIME
        elif self.state == 'CHARGE':
            self.x += math.cos(self.charge_dir) * CHARGE_SPEED * dt
            self.y += math.sin(self.charge_dir) * CHARGE_SPEED * dt
            m = self.radius
            self.x = max(m, min(get_canvas_width() - m, self.x))
            self.y = max(m, min(get_canvas_height() - m, self.y))
            if self.timer <= 0:
                self.state, self.timer = 'CHASE', CHASE_TIME
        elif self.state == 'ABSORB':
            p = server.player
            p.oil = max(0.0, p.oil - ABSORB_DRAIN * dt)
            if self.timer <= 0:
                self.state, self.timer = 'CHASE', CHASE_TIME

        if server.light.in_beam(self.x, self.y, self.radius):
            mult = ABSORB_DAMAGE_MULT if self.state == 'ABSORB' else 1
            mult *= augment.beam_damage_mult()
            self.take_damage(BEAM_DPS * mult * dt)
            self.burning = 0.2
        elif augment.spread_dps() > 0 and server.light.in_spread_light(self.x, self.y):
            self.take_damage(augment.spread_dps() * dt)
            self.burning = 0.2
        if self.burning > 0:
            self.burning -= dt
            self.ember_timer -= dt
            if self.ember_timer <= 0:
                self.ember_timer = 0.03
                game_world.add_object(Ember(self.x + random.uniform(-40, 40), self.y), game_world.GLOW)

        if self.hp <= MAX_HP / 2:
            self.summon_timer -= dt
            if self.summon_timer <= 0:
                self.summon_timer = SUMMON_INTERVAL
                for i in range(SUMMON_COUNT):
                    a = 2 * math.pi * i / SUMMON_COUNT
                    spawn(Shade, self.x + math.cos(a) * 100, self.y + math.sin(a) * 100)

    def take_damage(self, amount):
        if self.dead:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.dead = True
            game_world.remove_object(self)

    def handle_collision(self, group, other):
        pass                                    # 보스는 밀려나지 않는다 (피해는 호롱 쪽에서 처리)

    def draw(self):
        if self.state == 'TELEGRAPH':
            # 돌진할 방향으로 붉은 예고선
            length = 600
            mx = self.x + math.cos(self.charge_dir) * length / 2
            my = self.y + math.sin(self.charge_dir) * length / 2
            Boss.red.opacify(0.35 + 0.35 * (int(self.timer * 10) % 2))
            Boss.red.rotate_draw(self.charge_dir, mx, my, length, 24)
            Boss.red.opacify(1.0)
        size = self.draw_size
        if self.state == 'ABSORB':
            size *= 1.0 + 0.06 * math.sin(self.timer * 20)     # 흡수 중에는 꿈틀거린다
        Boss.image.draw(self.x, self.y, size, size)
