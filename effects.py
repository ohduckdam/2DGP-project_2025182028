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


class FireflyRing:
    """반딧불 친구: 호롱 주위를 도는 반딧불. 닿은 적에게 피해 (같은 적은 0.5초에 한 번)"""
    image = None
    ORBIT_R = 80
    TURN_SPEED = 2.5          # 초당 회전 (라디안)
    HIT_R = 10
    DAMAGE = 12
    HIT_COOLDOWN = 0.5

    def __init__(self):
        if FireflyRing.image is None:
            FireflyRing.image = load_image('resource/firefly.png')
        self.angle = 0.0
        self.time = 0.0
        self.next_hit = {}    # 적 → 다시 맞을 수 있는 시각

    def positions(self):
        n = augment.firefly_count()
        p = server.player
        return [(p.x + math.cos(self.angle + 2 * math.pi * i / n) * FireflyRing.ORBIT_R,
                 p.y + math.sin(self.angle + 2 * math.pi * i / n) * FireflyRing.ORBIT_R) for i in range(n)]

    def update(self):
        dt = game_framework.frame_time
        self.time += dt
        self.angle += FireflyRing.TURN_SPEED * dt
        for fx, fy in self.positions():
            for t in damage_targets():
                if (math.hypot(t.x - fx, t.y - fy) <= FireflyRing.HIT_R + t.radius
                        and self.next_hit.get(t, 0) <= self.time):
                    self.next_hit[t] = self.time + FireflyRing.HIT_COOLDOWN
                    t.take_damage(FireflyRing.DAMAGE)
        self.next_hit = {t: v for t, v in self.next_hit.items() if not t.dead}

    def draw(self):
        for fx, fy in self.positions():
            FireflyRing.image.draw(fx, fy, 28, 28)
