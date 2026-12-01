import random

import game_framework
import game_world
import server
from boss import Boss
from enemy import Enemy, Shade, Ghost, random_edge_position, spawn

# 밤별 설정: 길이(초), 적 생성 간격(초), 유령 비율
NIGHTS = [
    {'duration': 90, 'interval': 3.0, 'ghost_ratio': 0.0},
    {'duration': 120, 'interval': 1.6, 'ghost_ratio': 0.3},
    {'duration': 60, 'interval': 1.5, 'ghost_ratio': 0.35},    # 이 밤이 끝나면 보스 등장
]
HP_SCALE = [1.0, 1.3, 1.6]  # 밤이 지날수록 적 체력 배율 (증강으로 강해지는 만큼)
CLEAR_TIME = 3.0          # 밤과 밤 사이 쉬는 시간
NIGHT_BONUS_OIL = 50      # 밤을 버티면 회복하는 기름


class WaveManager:
    """3개의 밤 진행: NIGHT(적 생성) → CLEAR(휴식) → 다음 밤 … → BOSS → DAWN(끝)"""

    def __init__(self):
        self.start_night(0)

    def start_night(self, index):
        self.night = index
        self.state = 'NIGHT'
        self.time_left = NIGHTS[index]['duration']
        self.spawn_timer = 1.0
        server.stats['night'] = index + 1

    def spawn_enemy(self):
        cfg = NIGHTS[self.night]
        cls = Ghost if random.random() < cfg['ghost_ratio'] else Shade
        x, y = random_edge_position()
        enemy = spawn(cls, x, y)
        enemy.max_hp = enemy.hp = enemy.max_hp * HP_SCALE[self.night]

    def clear_enemies(self):
        for o in game_world.objects(game_world.OBJECT)[:]:
            if isinstance(o, Enemy):
                game_world.remove_object(o)

    def start_boss(self):
        self.state = 'BOSS'
        self.boss_banner = 2.5               # '보스 등장' 안내를 보여줄 시간
        server.boss = Boss()
        game_world.add_object(server.boss, game_world.GLOW)
        game_world.add_collision_pair('player:enemy', None, server.boss)

    def update(self):
        dt = game_framework.frame_time
        if self.state == 'NIGHT':
            self.time_left -= dt
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_timer = NIGHTS[self.night]['interval']
                self.spawn_enemy()
            if self.time_left <= 0:
                self.time_left = 0
                self.clear_enemies()
                if self.night == len(NIGHTS) - 1:
                    self.start_boss()
                else:
                    self.state = 'CLEAR'
                    self.clear_timer = CLEAR_TIME
                    server.player.add_oil(NIGHT_BONUS_OIL)
        elif self.state == 'CLEAR':
            self.clear_timer -= dt
            if self.clear_timer <= 0:
                self.start_night(self.night + 1)
        elif self.state == 'BOSS':
            self.boss_banner -= dt
            if server.boss.dead:
                self.clear_enemies()
                self.state = 'DAWN'

    def draw(self):
        pass
