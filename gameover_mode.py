from pico2d import load_image, clear_canvas, update_canvas, get_canvas_width, get_canvas_height
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE, SDLK_RETURN

import game_framework
import play_mode
import server
import title_mode
from events import get_events
from ui import text, draw_center, draw_right, Digits, mmss

dark = None
elapsed = 0.0


def init():
    global dark, elapsed
    dark = load_image('resource/dark.png')
    elapsed = 0.0


def finish():
    pass


def pause():
    pass


def resume():
    pass


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_RETURN:
            game_framework.change_mode(play_mode)            # 첫 번째 밤부터 다시
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.change_mode(title_mode)


def update():
    global elapsed
    elapsed += game_framework.frame_time


def draw_stats(cx, top):
    """도달한 밤, 버틴 시간, 처치한 적 (게임 오버와 엔딩 화면에서 함께 씀)"""
    rows = [('stat_night', str(server.stats['night'])),
            ('stat_time', mmss(server.stats['time'])),
            ('stat_kills', str(server.stats['kills']))]
    for i, (label, value) in enumerate(rows):
        y = top - i * 56
        draw_right(text(label), cx - 16, y)
        Digits.draw(value, cx + 16, y)


def render():
    clear_canvas()
    w, h = get_canvas_width(), get_canvas_height()
    dark.draw(w / 2, h / 2, w, h)
    draw_center(text('gameover'), w / 2, h * 0.72)
    draw_stats(w / 2, h * 0.52)
    if int(elapsed * 2) % 2 == 0:
        draw_center(text('gameover_hint'), w / 2, h * 0.18)
    update_canvas()
