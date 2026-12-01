import random

from pico2d import clear_canvas, update_canvas
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE

import game_framework
import game_world
import server
from background import Background
from enemy import Shade, Ghost, random_edge_position, spawn
from enemy import GlowPainter
from events import get_events      # 마우스 휠까지 받기 위해 pico2d 대신 events.py 의 get_events 사용
from light import Light
from player import Player
from ui import OilGauge

SPAWN_INTERVAL = 3.0      # 임시 적 생성 간격 (다음 단계에서 웨이브로 바꿀 예정)
spawn_timer = 0.0


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        else:
            server.player.handle_event(event)


def init():
    global spawn_timer
    server.player = Player()
    server.light = Light(server.player)
    spawn_timer = 1.0

    game_world.add_object(Background(), game_world.BACKGROUND)
    game_world.add_object(server.player, game_world.OBJECT)
    game_world.add_object(server.light, game_world.DARKNESS)
    game_world.add_object(GlowPainter(), game_world.GLOW)
    game_world.add_object(OilGauge(server.player), game_world.UI)
    game_world.add_collision_pair('player:enemy', server.player, None)
    game_world.add_collision_pair('player:oil', server.player, None)


def finish():
    game_world.clear()
    server.player, server.light = None, None


def pause():
    server.player.pause()


def resume():
    pass


def update():
    global spawn_timer
    game_world.update()
    game_world.handle_collisions()

    # 임시: 일정 간격으로 화면 가장자리에서 그림자 생성
    spawn_timer -= game_framework.frame_time
    if spawn_timer <= 0:
        spawn_timer = SPAWN_INTERVAL
        x, y = random_edge_position()
        spawn(Ghost if random.random() < 0.3 else Shade, x, y)


def render():
    clear_canvas()
    game_world.render()
    update_canvas()
