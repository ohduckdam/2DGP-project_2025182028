import math

from pico2d import load_image

import game_framework
import game_world
import server


class Shard:
    """빛 조각 (경험치): 적을 태우면 떨어진다. 가까이 가면 호롱에게 빨려 들어온다."""
    image = None
    radius = 12
    LIFE = 15.0
    MAGNET_RANGE = 120        # 이 거리 안이면 끌려온다
    MAGNET_SPEED = 320

    def __init__(self, x, y, amount):
        if Shard.image is None:
            Shard.image = load_image('resource/shard.png')
        self.x, self.y = x, y
        self.amount = amount
        self.life = Shard.LIFE

    def update(self):
        dt = game_framework.frame_time
        self.life -= dt
        if self.life <= 0:
            game_world.remove_object(self)
            return
        p = server.player
        dx, dy = p.x - self.x, p.y - self.y
        d = math.hypot(dx, dy)
        if 0 < d < Shard.MAGNET_RANGE:
            step = min(d, Shard.MAGNET_SPEED * dt)
            self.x += dx / d * step
            self.y += dy / d * step

    def draw(self):
        if self.life < 3 and int(self.life * 8) % 2 == 0:
            return
        Shard.image.draw(self.x, self.y, 14, 14)

    def handle_collision(self, group, other):
        if group == 'player:shard':
            game_world.remove_object(self)
