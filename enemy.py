import math
import random

from pico2d import load_image, get_canvas_width, get_canvas_height

import augment
import game_framework
import game_world
import server
from oil import Oil
from xp import Shard

SPREAD_SLOW = 0.5     # 확산 빛 안에서 이동 속도 배율
BEAM_DPS = 40         # 광선이 주는 초당 피해
KNOCKBACK = 40        # 호롱과 부딪혔을 때 밀려나는 거리
HP_BAR_W, HP_BAR_H = 40, 4


def random_edge_position(margin=30):
    """화면 가장자리 바로 바깥의 무작위 위치"""
    w, h = get_canvas_width(), get_canvas_height()
    side = random.choice(['left', 'right', 'top', 'bottom'])
    if side == 'left':
        return -margin, random.uniform(0, h)
    if side == 'right':
        return w + margin, random.uniform(0, h)
    if side == 'top':
        return random.uniform(0, w), h + margin
    return random.uniform(0, w), -margin


def spawn(cls, x, y):
    """적을 만들어 게임 월드와 충돌 그룹에 등록한다"""
    enemy = cls(x, y)
    game_world.add_object(enemy, game_world.OBJECT)
    game_world.add_collision_pair('player:enemy', None, enemy)
    return enemy


class Ember:
    """적이 광선에 탈 때 튀는 불꽃"""
    image = None
    LIFE = 0.4

    def __init__(self, x, y):
        if Ember.image is None:
            Ember.image = load_image('resource/ember.png')
        self.x = x + random.uniform(-14, 14)
        self.y = y + random.uniform(-10, 8)
        self.life = Ember.LIFE

    def update(self):
        self.life -= game_framework.frame_time
        self.y += 50 * game_framework.frame_time
        if self.life <= 0:
            game_world.remove_object(self)

    def draw(self):
        Ember.image.opacify(max(0.0, self.life / Ember.LIFE))
        Ember.image.draw(self.x, self.y, 6, 6)
        Ember.image.opacify(1.0)


class Enemy:
    """적 공통: 호롱을 향해 다가오고, 광선에 타서 체력이 줄고, 0이 되면 사라진다."""
    image_file = None
    image = None
    radius = 18
    draw_size = 48
    speed = 100
    max_hp = 60
    contact_damage = 15
    oil_drop = 4
    xp = 1                     # 떨어뜨리는 빛 조각
    slowed_by_light = True
    hp_back = None
    hp_fill = None

    def __init__(self, x, y):
        cls = type(self)
        if cls.image is None:
            cls.image = load_image(cls.image_file)
        if Enemy.hp_back is None:
            Enemy.hp_back = load_image('resource/hp_bar_back.png')
            Enemy.hp_fill = load_image('resource/hp_bar_fill.png')
        self.x, self.y = x, y
        self.hp = self.max_hp
        self.dead = False
        self.burning = 0.0          # 남은 불꽃 효과 시간
        self.ember_timer = 0.0

    def move_speed(self):
        speed = self.speed
        if self.slowed_by_light and server.light.in_spread_light(self.x, self.y):
            speed *= SPREAD_SLOW
        return speed

    def steer(self, ux, uy):
        """이동 방향을 바꾸고 싶은 적은 이 함수를 고친다 (기본: 곧장 추격)"""
        return ux, uy

    def update(self):
        p = server.player
        dx, dy = p.x - self.x, p.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 1:
            ux, uy = self.steer(dx / dist, dy / dist)
            step = self.move_speed() * game_framework.frame_time
            self.x += ux * step
            self.y += uy * step

        if server.light.in_beam(self.x, self.y, self.radius):
            self.burning = 0.2
            self.take_damage(BEAM_DPS * augment.beam_damage_mult() * game_framework.frame_time)
        elif augment.spread_dps() > 0 and server.light.in_spread_light(self.x, self.y):     # 타오르는 원
            self.burning = 0.2
            self.take_damage(augment.spread_dps() * game_framework.frame_time)

        if self.burning > 0:
            self.burning -= game_framework.frame_time
            self.ember_timer -= game_framework.frame_time
            if self.ember_timer <= 0:
                self.ember_timer = 0.05
                game_world.add_object(Ember(self.x, self.y), game_world.GLOW)

    def take_damage(self, amount):
        if self.dead:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.die()

    def die(self):
        self.dead = True
        game_world.remove_object(self)
        oil = Oil(self.x, self.y, self.oil_drop)
        game_world.add_object(oil, game_world.ITEM)
        game_world.add_collision_pair('player:oil', None, oil)
        shard = Shard(self.x + 12, self.y + 8, self.xp)
        game_world.add_object(shard, game_world.ITEM)
        game_world.add_collision_pair('player:shard', None, shard)
        if augment.blast():                                     # 연쇄 폭발
            from effects import Explosion                        # (effects 가 enemy 를 import 하므로 여기서)
            game_world.add_object(Explosion(self.x, self.y), game_world.GLOW)
        server.stats['kills'] += 1

    def handle_collision(self, group, other):
        if group == 'player:enemy':
            # 호롱과 부딪히면 반대쪽으로 밀려난다
            dx, dy = self.x - other.x, self.y - other.y
            d = math.hypot(dx, dy) or 1
            self.x += dx / d * KNOCKBACK
            self.y += dy / d * KNOCKBACK

    def draw_hp_bar(self):
        y = self.y + self.draw_size / 2 + 6
        Enemy.hp_back.draw(self.x, y, HP_BAR_W + 2, HP_BAR_H + 2)
        ratio = max(0.0, self.hp / self.max_hp)
        fill_w = HP_BAR_W * ratio
        if fill_w >= 1:
            # 남은 체력 비율만큼만 잘라서 왼쪽부터 그린다
            Enemy.hp_fill.clip_draw(0, 0, max(1, int(64 * ratio)), 6,
                                    self.x - HP_BAR_W / 2 + fill_w / 2, y, fill_w, HP_BAR_H)

    def draw(self):
        self.image.draw(self.x, self.y, self.draw_size, self.draw_size)
        self.draw_hp_bar()


class Shade(Enemy):
    """그림자: 곧장 추격. 확산 빛 안에서 느려진다. 어둠 속에서도 붉은 눈이 보인다."""
    image_file = 'resource/enemy_shade.png'
    eyes = None

    def draw_glow(self):
        if Shade.eyes is None:
            Shade.eyes = load_image('resource/shade_eyes.png')
        Shade.eyes.draw(self.x, self.y, self.draw_size, self.draw_size)


class Ghost(Enemy):
    """유령: 흔들리며 다가온다. 빛에 느려지지 않고, 확산 빛 안에서는 거의 투명해진다."""
    image_file = 'resource/enemy_ghost.png'
    speed = 80
    max_hp = 40
    oil_drop = 8
    xp = 2
    slowed_by_light = False

    def __init__(self, x, y):
        super().__init__(x, y)
        self.wobble = random.uniform(0, 6.28)

    def steer(self, ux, uy):
        self.wobble += 3 * game_framework.frame_time
        a = math.sin(self.wobble) * 0.7            # 좌우로 최대 40도 정도 흔들림
        return (ux * math.cos(a) - uy * math.sin(a),
                ux * math.sin(a) + uy * math.cos(a))

    def draw(self):
        pass                                        # 유령은 어둠 위(GLOW)에만 그린다

    def draw_glow(self):
        alpha = 0.25 if server.light.in_spread_light(self.x, self.y) else 0.75
        self.image.opacify(alpha)
        self.image.draw(self.x, self.y, self.draw_size, self.draw_size)
        self.image.opacify(1.0)
        self.draw_hp_bar()


class GlowPainter:
    """GLOW 레이어에서 적들의 draw_glow 를 불러 준다 (어둠 위에 그려야 하는 부분)"""

    def update(self):
        pass

    def draw(self):
        for o in game_world.objects(game_world.OBJECT):
            if hasattr(o, 'draw_glow'):
                o.draw_glow()
