import math

from pico2d import load_image

import augment
import game_framework
import game_world
import server
import enemy


def damage_targets():
    """피해를 줄 수 있는 대상: 살아 있는 적과 보스"""
    targets = [o for o in game_world.objects(game_world.OBJECT) if isinstance(o, enemy.Enemy) and not o.dead]
    if server.boss is not None and not server.boss.dead:
        targets.append(server.boss)
    return targets


class Explosion:
    """연쇄 폭발: 처치한 적 자리에서 퍼지는 불꽃 고리. 범위 안의 적에게 한 번 피해 (그 적이 죽으면 또 폭발)"""
    image = None
    LIFE = 0.3

    def __init__(self, x, y):
        if Explosion.image is None:
            Explosion.image = load_image('resource/ring.png')
        self.x, self.y = x, y
        self.radius, self.damage = augment.blast()
        self.life = Explosion.LIFE
        self.exploded = False

    def update(self):
        if not self.exploded:                   # 생긴 다음 프레임에 터진다 (연쇄가 한 번에 몰리지 않도록)
            self.exploded = True
            for t in damage_targets():
                if math.hypot(t.x - self.x, t.y - self.y) <= self.radius + t.radius:
                    t.take_damage(self.damage)
        self.life -= game_framework.frame_time
        if self.life <= 0:
            game_world.remove_object(self)

    def draw(self):
        progress = 1 - self.life / Explosion.LIFE
        size = 2 * self.radius * (0.4 + 0.6 * progress)
        Explosion.image.opacify(max(0.0, 1 - progress))
        Explosion.image.draw(self.x, self.y, size, size)
        Explosion.image.opacify(1.0)
