from pico2d import load_image, clear_canvas, update_canvas, get_canvas_width, get_canvas_height
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE, SDLK_RETURN

import game_framework
import play_mode
from events import get_events
from ui import text, draw_center

images = {}
elapsed = 0.0


def init():
    global elapsed
    images['bg'] = load_image('resource/background.png')
    images['hole'] = load_image('resource/spread_hole.png')
    images['dark'] = load_image('resource/dark.png')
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
        elif event.type == SDL_KEYDOWN and event.key == SDLK_RETURN:
            game_framework.change_mode(play_mode)
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()


def update():
    global elapsed
    elapsed += game_framework.frame_time


def render():
    clear_canvas()
    w, h = get_canvas_width(), get_canvas_height()
    images['bg'].draw(w / 2, h / 2)
    # 호롱 주변만 등불처럼 밝게 (반경이 천천히 숨 쉬듯 커졌다 작아짐)
    cx, cy = w / 2, h * 0.38
    size = 600 + 30 * ((elapsed * 1.5) % 2 - 1) ** 2
    images['hole'].draw(cx, cy, size, size)
    half = size / 2 - 4                     # 겹치게 칠해서 사각형 사이에 틈이 생기지 않도록
    d = images['dark']
    d.draw((cx - half) / 2, h / 2, cx - half + 2, h)
    d.draw((cx + half + w) / 2, h / 2, w - cx - half + 2, h)
    d.draw(cx, (cy - half) / 2, 2 * half + 4, cy - half + 2)
    d.draw(cx, (cy + half + h) / 2, 2 * half + 4, h - cy - half + 2)
    images['horong'].clip_draw(0, 0, 88, 80, cx, cy, 99, 90)

    draw_center(text('title'), w / 2, h * 0.78)
    draw_center(text('title_sub'), w / 2, h * 0.66)
    draw_center(text('controls'), w / 2, h * 0.12)
    if int(elapsed * 2) % 2 == 0:
        draw_center(text('title_hint'), w / 2, h * 0.2)
    update_canvas()
