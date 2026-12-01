from pico2d import load_image, get_canvas_width, get_canvas_height

import server
from player import MAX_OIL
from wave import NIGHTS

BAR_LEFT, BAR_TOP = 24, 24            # 화면 왼쪽 위에서 떨어진 거리
BACK_W, BACK_H = 204, 20
FILL_W, FILL_H = 200, 16

# ---- 글자 이미지 (tools/make_resources.py 가 resource/text/ 에 만든다) ----
DIGIT_CHARS = '0123456789:'
DIGIT_W, DIGIT_H = 20, 36             # digits.png 한 칸 크기 (make_resources.py 와 같아야 한다)
_texts = {}


def text(name):
    if name not in _texts:
        _texts[name] = load_image(f'resource/text/{name}.png')
    return _texts[name]


def draw_left(img, left, cy, scale=1.0):
    img.draw(left + img.w * scale / 2, cy, img.w * scale, img.h * scale)


def draw_right(img, right, cy, scale=1.0):
    img.draw(right - img.w * scale / 2, cy, img.w * scale, img.h * scale)


def draw_center(img, cx, cy, scale=1.0):
    img.draw(cx, cy, img.w * scale, img.h * scale)


def mmss(seconds):
    s = max(0, int(seconds + 0.999))
    return f'{s // 60:02d}:{s % 60:02d}'


class Digits:
    """숫자와 ':' 를 digits.png 에서 잘라서 그린다"""
    image = None

    @staticmethod
    def width(s, scale=1.0):
        return len(s) * DIGIT_W * scale

    @staticmethod
    def draw(s, left, cy, scale=1.0):
        if Digits.image is None:
            Digits.image = load_image('resource/text/digits.png')
        w, h = DIGIT_W * scale, DIGIT_H * scale
        for i, ch in enumerate(s):
            index = DIGIT_CHARS.index(ch)
            Digits.image.clip_draw(index * DIGIT_W, 0, DIGIT_W, DIGIT_H, left + w * i + w / 2, cy, w, h)


class OilGauge:
    """왼쪽 위 기름 게이지 (기름 = 체력)"""

    def __init__(self, player):
        self.player = player
        self.back = load_image('resource/oil_bar_back.png')
        self.fill = load_image('resource/oil_bar_fill.png')

    def update(self):
        pass

    def draw(self):
        cy = get_canvas_height() - BAR_TOP - BACK_H / 2
        self.back.draw(BAR_LEFT + BACK_W / 2, cy)
        w = int(FILL_W * self.player.oil / MAX_OIL)
        if w > 0:
            # 남은 기름 비율만큼만 잘라서 왼쪽부터 그린다
            self.fill.clip_draw(0, 0, w, FILL_H, BAR_LEFT + 2 + w / 2, cy)
        mode = 'spread' if self.player.light_mode == 'SPREAD' else 'focus'                    # 빛 모드 표시
        draw_left(text(mode), BAR_LEFT + BACK_W + 16, cy)


class NightTimer:
    """오른쪽 위: 몇 번째 밤인지와 새벽까지 남은 시간"""

    def update(self):
        pass

    def draw(self):
        wave = server.wave
        right = get_canvas_width() - 24
        cy = get_canvas_height() - BAR_TOP - BACK_H / 2
        if wave.state in ('NIGHT', 'CLEAR'):
            t = mmss(wave.time_left)
            Digits.draw(t, right - Digits.width(t), cy)
            draw_right(text(f'night{wave.night + 1}'), right - Digits.width(t) - 12, cy)
        elif wave.state == 'BOSS':
            draw_right(text('night3_boss'), right, cy)


class Banner:
    """화면 가운데 큰 안내 문구 (밤 시작, 밤 클리어, 보스 등장)"""

    def update(self):
        pass

    def draw(self):
        wave = server.wave
        cx, cy = get_canvas_width() / 2, get_canvas_height() * 0.7
        if wave.state == 'NIGHT' and NIGHTS[wave.night]['duration'] - wave.time_left < 2.0:
            draw_center(text(f'night{wave.night + 1}_big'), cx, cy)
        elif wave.state == 'CLEAR':
            draw_center(text('night_clear'), cx, cy)
            draw_center(text('oil_bonus'), cx, cy - 64)
        elif wave.state == 'BOSS' and wave.boss_banner > 0:
            draw_center(text('boss_appear'), cx, cy)


class BossBar:
    """보스가 있을 때 화면 위쪽 가운데 체력바"""
    W, H = 600, 14

    def __init__(self):
        self.back = load_image('resource/hp_bar_back.png')
        self.fill = load_image('resource/hp_bar_fill.png')

    def update(self):
        pass

    def draw(self):
        boss = server.boss
        if boss is None or boss.dead:
            return
        cx, top = get_canvas_width() / 2, get_canvas_height()
        draw_center(text('boss_label'), cx, top - 30)
        y = top - 62
        self.back.draw(cx, y, BossBar.W + 4, BossBar.H + 4)
        ratio = max(0.0, boss.hp / boss.max_hp)
        w = BossBar.W * ratio
        if w >= 1:
            self.fill.clip_draw(0, 0, max(1, int(64 * ratio)), 6, cx - BossBar.W / 2 + w / 2, y, w, BossBar.H)


class XPBar:
    """화면 아래쪽: 빛 조각(경험치) 바와 레벨"""

    def __init__(self):
        self.back = load_image('resource/dark.png')
        self.fill = load_image('resource/xp_fill.png')

    def update(self):
        pass

    def draw(self):
        p = server.player
        w = get_canvas_width()
        self.back.opacify(0.8)
        self.back.draw(w / 2, 6, w, 12)
        self.back.opacify(1.0)
        ratio = min(1.0, p.xp / p.xp_needed())
        if ratio > 0:
            self.fill.draw(w * ratio / 2, 6, w * ratio, 8)
        lv = text('lv')
        draw_left(lv, 16, 34)
        Digits.draw(str(p.level), 16 + lv.w + 6, 34)
