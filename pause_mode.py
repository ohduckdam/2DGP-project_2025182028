from pico2d import load_image, clear_canvas, update_canvas, get_canvas_width, get_canvas_height
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE, SDLK_q

import game_framework
import game_world
import title_mode
from events import get_events
from ui import text, draw_center

dark = None


def init():
    global dark
    dark = load_image('resource/dark.png')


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
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.pop_mode()                        # 게임으로 돌아가기
        elif event.type == SDL_KEYDOWN and event.key == SDLK_q:
            game_framework.pop_mode()
            game_framework.change_mode(title_mode)


def update():
    pass                                                    # 일시 정지 중에는 게임을 업데이트하지 않는다


def render():
    clear_canvas()
    game_world.render()                                     # 멈춘 게임 화면 위에
    w, h = get_canvas_width(), get_canvas_height()
    dark.opacify(0.6)                                       # 반투명하게 어둡게 덮고
    dark.draw(w / 2, h / 2, w, h)
    dark.opacify(1.0)
    draw_center(text('pause'), w / 2, h * 0.55)
    draw_center(text('pause_hint'), w / 2, h * 0.42)
    update_canvas()
