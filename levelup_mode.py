from pico2d import load_image, clear_canvas, update_canvas, get_canvas_width, get_canvas_height
from sdl2 import SDL_QUIT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_BUTTON_LEFT, SDLK_1, SDLK_2, SDLK_3

import augment
import game_framework
import game_world
import server
from events import get_events
from ui import text, draw_center, Digits

CARD_W, CARD_H, GAP = 300, 380, 40
KEYS = [SDLK_1, SDLK_2, SDLK_3]
options = []          # 이번에 보여줄 증강 키들
images = {}


def init():
    global options
    options = augment.choices()
    for name in ('dark', 'card', 'pip_on', 'pip_new', 'pip_off'):
        images[name] = load_image(f'resource/{name}.png')


def finish():
    pass


def pause():
    pass


def resume():
    pass


def card_center(i):
    w, h = get_canvas_width(), get_canvas_height()
    cx = w / 2 + (i - (len(options) - 1) / 2) * (CARD_W + GAP)
    return cx, h / 2 - 10


def choose(i):
    """i 번째 카드의 증강을 얻고 게임으로 돌아간다. 골랐으면 True"""
    if i >= len(options):
        return False
    augment.take(options[i])
    server.player.pending_levelups -= 1
    game_framework.pop_mode()
    return True


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type == SDL_KEYDOWN and event.key in KEYS:
            if choose(KEYS.index(event.key)):
                return
        elif event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
            mx, my = event.x, get_canvas_height() - 1 - event.y
            for i in range(len(options)):
                cx, cy = card_center(i)
                if abs(mx - cx) <= CARD_W / 2 and abs(my - cy) <= CARD_H / 2:
                    if choose(i):
                        return


def update():
    pass                                        # 고르는 동안 게임은 멈춰 있다


def render():
    clear_canvas()
    game_world.render()
    w, h = get_canvas_width(), get_canvas_height()
    images['dark'].opacify(0.7)
    images['dark'].draw(w / 2, h / 2, w, h)
    images['dark'].opacify(1.0)
    draw_center(text('levelup'), w / 2, h * 0.86)
    draw_center(text('levelup_hint'), w / 2, h * 0.1)
    for i, key in enumerate(options):
        cx, cy = card_center(i)
        images['card'].draw(cx, cy)
        Digits.draw(str(i + 1), cx - CARD_W / 2 + 18, cy + CARD_H / 2 - 30)      # 단축키 번호
        draw_center(text(f'aug_{key}_name'), cx, cy + 90)
        lv = augment.level(key)
        for j in range(augment.MAX_LEVEL):                                       # 단계 표시
            pip = 'pip_on' if j < lv else 'pip_new' if j == lv else 'pip_off'
            images[pip].draw(cx + (j - 1) * 40, cy + 20)
        draw_center(text(f'aug_{key}_desc'), cx, cy - 60)
    update_canvas()
