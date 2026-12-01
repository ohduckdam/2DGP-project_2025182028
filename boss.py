import math

from pico2d import load_image, get_canvas_width, get_canvas_height

import game_framework
import game_world
import server
from enemy import BEAM_DPS, Ember

MAX_HP = 800
SPEED = 60
CHASE_TIME = 4.0              # 패턴 사이에 추격하는 시간
CONTACT_DAMAGE = 20


class Boss:
    """보스: 빛을 빨아들이는 그림자 달. 세 번째 밤이 끝나면 나타난다. (GLOW 레이어에 그린다)"""
    image = None
    radius = 60
    draw_size = 160
    max_hp = MAX_HP

    def __init__(self):
        if Boss.image is None:
            Boss.image = load_image('resource/boss.png')
        self.x, self.y = get_canvas_width() / 2, get_canvas_height() + 100     # 화면 위에서 내려온다
        self.hp = MAX_HP
        self.dead = False
        self.state = 'CHASE'
        self.timer = CHASE_TIME
        self.burning = 0.0
        self.ember_timer = 0.0

    @property
    def contact_damage(self):
        return CONTACT_DAMAGE

    def angle_to_player(self):
        p = server.player
        return math.atan2(p.y - self.y, p.x - self.x)

    def next_pattern(self):
        self.state, self.timer = 'CHASE', CHASE_TIME

    def update(self):
        dt = game_framework.frame_time
        self.timer -= dt
        if self.state == 'CHASE':
            a = self.angle_to_player()
            self.x += math.cos(a) * SPEED * dt
            self.y += math.sin(a) * SPEED * dt
            if self.timer <= 0:
                self.next_pattern()

        if server.light.in_beam(self.x, self.y, self.radius):
            mult = 1
            self.take_damage(BEAM_DPS * mult * dt)
            self.burning = 0.2
        if self.burning > 0:
            self.burning -= dt
            self.ember_timer -= dt
            if self.ember_timer <= 0:
                self.ember_timer = 0.03
                game_world.add_object(Ember(self.x, self.y), game_world.GLOW)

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
        size = self.draw_size
        Boss.image.draw(self.x, self.y, size, size)
