import math
import random

from pico2d import load_image, get_canvas_width, get_canvas_height

import game_framework
import game_world
import server

SPREAD_SLOW = 0.5     # 확산 빛 안에서 이동 속도 배율
BEAM_DPS = 40         # 광선이 주는 초당 피해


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
    return enemy


class Enemy:
    """적 공통: 호롱을 향해 다가오고, 광선에 타서 체력이 줄고, 0이 되면 사라진다."""
    image_file = None
    image = None
    radius = 18
    draw_size = 48
    speed = 100
    max_hp = 60

    def __init__(self, x, y):
        cls = type(self)
        if cls.image is None:
            cls.image = load_image(cls.image_file)
        self.x, self.y = x, y
        self.hp = self.max_hp
        self.dead = False

    def move_speed(self):
        speed = self.speed
        if server.light.in_spread_light(self.x, self.y):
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
            self.take_damage(BEAM_DPS * game_framework.frame_time)

    def take_damage(self, amount):
        if self.dead:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.die()

    def die(self):
        self.dead = True
        game_world.remove_object(self)

    def draw(self):
        self.image.draw(self.x, self.y, self.draw_size, self.draw_size)


class Shade(Enemy):
    """그림자: 곧장 추격. 확산 빛 안에서 느려진다. 어둠 속에서도 붉은 눈이 보인다."""
    image_file = 'resource/enemy_shade.png'
