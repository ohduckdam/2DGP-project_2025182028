from pico2d import clear_canvas, update_canvas
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE

import game_framework
import game_world
import server
from background import Background
from enemy import GlowPainter
from events import get_events      # 마우스 휠까지 받기 위해 pico2d 대신 events.py 의 get_events 사용
from light import Light
from player import Player
from ui import OilGauge, NightTimer, Banner, BossBar
from wave import WaveManager
import gameover_mode


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        else:
            server.player.handle_event(event)


def init():
    server.player = Player()
    server.light = Light(server.player)
    server.wave = WaveManager()
    server.boss = None
    server.stats = {'night': 1, 'time': 0.0, 'kills': 0}

    game_world.add_object(Background(), game_world.BACKGROUND)
    game_world.add_object(server.wave, game_world.BACKGROUND)
    game_world.add_object(server.player, game_world.OBJECT)
    game_world.add_object(server.light, game_world.DARKNESS)
    game_world.add_object(GlowPainter(), game_world.GLOW)
    game_world.add_object(OilGauge(server.player), game_world.UI)
    game_world.add_object(NightTimer(), game_world.UI)
    game_world.add_object(Banner(), game_world.UI)
    game_world.add_object(BossBar(), game_world.UI)
    game_world.add_collision_pair('player:enemy', server.player, None)
    game_world.add_collision_pair('player:oil', server.player, None)


def finish():
    game_world.clear()
    server.player, server.light = None, None
    server.wave = None
    server.boss = None


def pause():
    server.player.pause()


def resume():
    pass


def update():
    game_world.update()
    game_world.handle_collisions()

    server.stats['time'] += game_framework.frame_time
    if server.player.oil <= 0:                      # 빛이 꺼지면 게임 오버
        game_framework.change_mode(gameover_mode)


def render():
    clear_canvas()
    game_world.render()
    update_canvas()
