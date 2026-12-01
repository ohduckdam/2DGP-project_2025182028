from pico2d import load_image, clear_canvas, update_canvas, get_canvas_width, get_canvas_height
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE, SDLK_RETURN

import game_framework
import title_mode
from events import get_events
from gameover_mode import draw_stats
from ui import text, draw_center

images = {}
elapsed = 0.0


def init():
    global elapsed
    images['bg'] = load_image('resource/background.png')
    images['horong'] = load_image('resource/horong_sheet.png')
    elapsed = 0.0


def finish():
    images.clear()


def pause():
    pass


def resume():
    pass


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key in (SDLK_RETURN, SDLK_ESCAPE):
            game_framework.change_mode(title_mode)


def update():
    global elapsed
    elapsed += game_framework.frame_time


def render():
    clear_canvas()
    w, h = get_canvas_width(), get_canvas_height()
    images['bg'].draw(w / 2, h / 2)                       # 해가 떠서 어둠 없이 숲 전체가 보인다
    images['horong'].clip_draw(0, 0, 88, 80, w / 2, h * 0.3, 99, 90)
    draw_center(text('ending'), w / 2, h * 0.78)
    draw_stats(w / 2, h * 0.6)
    if int(elapsed * 2) % 2 == 0:
        draw_center(text('ending_hint'), w / 2, h * 0.12)
    update_canvas()
