# 리소스 생성 스크립트 (Pillow 필요: pip install pillow)
# 실행: 저장소 최상위 폴더에서  python tools/make_resources.py
# 어둠 마스크 크기나 부드러움을 바꾸고 싶을 때 다시 실행하면 resource/ 폴더 이미지가 새로 만들어진다.
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resource')
os.makedirs(OUT, exist_ok=True)

DARK = (5, 4, 15)          # 어둠 색
WARM = (255, 190, 90)      # 등불 빛 색

# 빛 설정 (light.py 의 값과 반드시 같아야 한다)
SPREAD_SIZE = 512          # 확산 마스크 이미지 크기
SPREAD_BASE_R = 128        # 확산 마스크의 기준 빛 반경 (이 반경을 기준으로 확대/축소)
FOCUS_SIZE = 1024          # 집중 마스크 이미지 크기
FOCUS_CIRCLE_R = 60        # 집중 모드에서 호롱 주변 작은 원
BEAM_LENGTH = 360          # 광선 길이
BEAM_HALF_WIDTH = 20       # 광선 반폭 (폭 40)


def mix(dark, warm):
    """어둠(투명도 dark)과 등불 빛(투명도 warm)을 끊김 없이 섞은 RGBA 한 픽셀"""
    a = dark + warm * (1 - dark)
    if a <= 0:
        return (0, 0, 0, 0)
    w2 = warm * (1 - dark)
    rgb = tuple(int((d * dark + c * w2) / a) for d, c in zip(DARK, WARM))
    return rgb + (int(255 * a),)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def make_spread_hole():
    """가운데가 뚫린 어둠. 반경 SPREAD_BASE_R 근처에서 부드럽게 어두워진다."""
    n = SPREAD_SIZE
    c = n / 2
    im = Image.new('RGBA', (n, n))
    px = im.load()
    r_in, r_out = SPREAD_BASE_R * 0.55, SPREAD_BASE_R * 1.15
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            dark = smooth((d - r_in) / (r_out - r_in))
            warm = 0.12 * max(0.0, 1 - d / r_out)
            px[x, y] = mix(dark, warm)
    im.save(os.path.join(OUT, 'spread_hole.png'))


def make_focus_hole(half_width=BEAM_HALF_WIDTH, name='focus_hole.png'):
    """작은 원 + 오른쪽(0도 방향)으로 뻗은 막대 모양 광선 구멍. 게임에서 마우스 방향으로 회전시킨다."""
    n = FOCUS_SIZE
    c = n / 2
    im = Image.new('RGBA', (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            dx, dy = x + 0.5 - c, c - (y + 0.5)          # y 위쪽이 + 가 되도록
            # 작은 원
            d = math.hypot(dx, dy)
            circle_dark = smooth((d - FOCUS_CIRCLE_R * 0.5) / (FOCUS_CIRCLE_R * 0.7))
            # 광선 (x 축 양의 방향)
            # 광선 끝 30px 동안 서서히 어두워져서 BEAM_LENGTH 에서 완전히 어두워진다
            along_out = max(0.0, dx - (BEAM_LENGTH - 30), -dx)
            side_out = max(0.0, abs(dy) - (half_width - 6))
            beam_dark = smooth(max(along_out / 30, side_out / 8))
            dark = min(circle_dark, beam_dark)
            beam_warm = 0.25 * max(0.0, 1 - max(dx, 0) / BEAM_LENGTH) * (1 - beam_dark)
            circle_warm = 0.12 * (1 - circle_dark)
            px[x, y] = mix(dark, max(beam_warm, circle_warm))
    im.save(os.path.join(OUT, name))


def make_dark():
    Image.new('RGBA', (4, 4), DARK + (255,)).save(os.path.join(OUT, 'dark.png'))


def make_oil_bar():
    back = Image.new('RGBA', (204, 20), (240, 220, 160, 255))
    ImageDraw.Draw(back).rectangle((2, 2, 201, 17), fill=(20, 16, 36, 255))
    back.save(os.path.join(OUT, 'oil_bar_back.png'))
    Image.new('RGBA', (200, 16), (255, 170, 60, 255)).save(os.path.join(OUT, 'oil_bar_fill.png'))


def make_background():
    """1280x720 숲 바닥. 640x360으로 그린 뒤 2배로 키워 도트 느낌을 낸다."""
    random.seed(7)
    w, h = 640, 360
    im = Image.new('RGB', (w, h), (46, 74, 52))
    d = ImageDraw.Draw(im)
    for _ in range(3600):
        x, y = random.randrange(w), random.randrange(h)
        d.point((x, y), fill=random.choice([(60, 96, 64), (38, 62, 44), (72, 110, 70)]))
    for _ in range(90):
        x, y = random.randrange(w), random.randrange(h)
        d.rectangle((x, y, x + 1, y + 1), fill=random.choice([(230, 200, 90), (200, 120, 160), (180, 200, 240)]))
    for x in range(0, w, 2):
        y = int(190 + 26 * math.sin(x / 60))
        d.rectangle((x, y - 10, x + 2, y + 10), fill=(92, 80, 58))
    trees = [(40, 40), (130, 25), (560, 50), (600, 260), (30, 300), (470, 330), (250, 340), (340, 20), (610, 140), (20, 170)]
    for tx, ty in trees:
        d.rectangle((tx - 3, ty, tx + 3, ty + 16), fill=(70, 46, 30))
        d.ellipse((tx - 18, ty - 24, tx + 18, ty + 8), fill=(24, 54, 34), outline=(14, 30, 20))
        d.ellipse((tx - 12, ty - 20, tx + 4, ty - 6), fill=(36, 74, 46))
    im.resize((w * 2, h * 2), Image.NEAREST).save(os.path.join(OUT, 'background.png'))


def make_ember():
    """적이 탈 때 튀는 불꽃 (4x4)"""
    im = Image.new('RGBA', (4, 4), (255, 140, 50, 255))
    im.putpixel((1, 1), (255, 230, 120, 255))
    im.putpixel((2, 1), (255, 230, 120, 255))
    for x, y in [(0, 0), (3, 0), (0, 3), (3, 3)]:
        im.putpixel((x, y), (0, 0, 0, 0))
    im.save(os.path.join(OUT, 'ember.png'))


def make_shade_eyes():
    """그림자 스프라이트에서 붉은 눈 픽셀만 남긴 이미지 (어둠 속에서도 보이게)"""
    src = Image.open(os.path.join(OUT, 'enemy_shade.png')).convert('RGBA')
    im = Image.new('RGBA', src.size, (0, 0, 0, 0))
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = src.getpixel((x, y))
            if a and r > 200 and g < 120:
                im.putpixel((x, y), (r, g, b, a))
    im.save(os.path.join(OUT, 'shade_eyes.png'))


def make_shard():
    """빛 조각: 가운데가 밝은 작은 마름모"""
    n = 14
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    for y in range(n):
        for x in range(n):
            d = abs(x + 0.5 - n / 2) + abs(y + 0.5 - n / 2)
            if d <= n / 2:
                t = d / (n / 2)
                im.putpixel((x, y), (int(255 - 80 * t), int(250 - 40 * t), int(200 + 40 * t), 255))
    im.save(os.path.join(OUT, 'shard.png'))


def make_xp_fill():
    Image.new('RGBA', (4, 4), (150, 220, 255, 255)).save(os.path.join(OUT, 'xp_fill.png'))


def make_card():
    """레벨업 증강 카드 배경 (300x380)"""
    im = Image.new('RGBA', (300, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 299, 379), radius=18, fill=(36, 32, 63, 245), outline=(255, 181, 71, 255), width=3)
    im.save(os.path.join(OUT, 'card.png'))


def make_pips():
    """증강 단계 표시 점: on(가진 단계), new(이번에 오를 단계), off(남은 단계)"""
    for name, fill, outline in [('pip_on', (255, 181, 71), (255, 181, 71)),
                                ('pip_new', (255, 236, 170), (255, 255, 255)),
                                ('pip_off', (60, 55, 90), (110, 104, 150))]:
        im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((2, 2, 21, 21), fill=fill + (255,), outline=outline + (255,), width=2)
        im.save(os.path.join(OUT, name + '.png'))


def make_ring():
    """연쇄 폭발 고리"""
    n = 128
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2)
            a = max(0.0, 1 - abs(d - 0.85) / 0.15)
            if a > 0:
                im.putpixel((x, y), (255, int(140 + 90 * a), 60, int(255 * a)))
    im.save(os.path.join(OUT, 'ring.png'))


def make_firefly():
    """반딧불: 가운데가 밝고 바깥으로 퍼지는 빛"""
    n = 20
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) / (n / 2)
            if d < 1:
                a = (1 - d) ** 1.5
                im.putpixel((x, y), (int(220 + 35 * a), 255, int(120 + 100 * a), int(255 * min(1, a * 1.6))))
    im.save(os.path.join(OUT, 'firefly.png'))


def make_red():
    """보스 돌진 예고선"""
    Image.new('RGBA', (8, 8), (230, 60, 70, 255)).save(os.path.join(OUT, 'red.png'))


# ---- 글자 이미지 (pico2d 에서 한글 폰트 없이 쓰려고 미리 그려 둔다) ----
PAPER = (246, 239, 217)
LAMP = (255, 181, 71)
MUTED = (201, 195, 223)
BLOOD = (235, 90, 100)
FONT_CANDIDATES = [                     # (폰트 파일, ttc 안의 번호)
    (r'C:\Windows\Fonts\malgunbd.ttf', 0),
    (r'C:\Windows\Fonts\malgun.ttf', 0),
    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 1),
    ('/System/Library/Fonts/AppleSDGothicNeo.ttc', 0),
]
TEXTS = {   # 이름: (글자, 크기, 색)
    'night1': ('첫 번째 밤 · 새벽까지', 26, PAPER),
    'night2': ('두 번째 밤 · 새벽까지', 26, PAPER),
    'night3': ('세 번째 밤 · 새벽까지', 26, PAPER),
    'night1_big': ('첫 번째 밤', 64, LAMP),
    'night2_big': ('두 번째 밤', 64, LAMP),
    'night3_big': ('세 번째 밤', 64, LAMP),
    'spread': ('확산', 24, LAMP),
    'focus': ('집중', 24, LAMP),
    'night3_boss': ('세 번째 밤 · 보스전', 26, PAPER),
    'boss_appear': ('어둠의 근원이 나타났다', 56, BLOOD),
    'boss_label': ('어둠의 근원', 24, PAPER),
    'gameover': ('빛이 꺼졌다', 96, LAMP),
    'gameover_hint': ('Enter  다시 하기   ·   ESC  타이틀로', 28, PAPER),
    'stat_night': ('도달한 밤', 32, MUTED),
    'stat_time': ('버틴 시간', 32, MUTED),
    'stat_kills': ('처치한 적', 32, MUTED),
    'title': ('어둠속 살아남기', 110, PAPER),
    'title_sub': ('빛이 곧 생명인, 어둠 속 생존 액션', 32, LAMP),
    'title_hint': ('Enter  시작   ·   ESC  종료', 28, PAPER),
    'controls': ('WASD 이동   ·   마우스 빛 방향   ·   휠 위 확산 / 휠 아래 집중 (좌클릭 유지도 집중)', 22, MUTED),
    'night_clear': ('새벽이 밝았다', 64, LAMP),
    'oil_bonus': ('기름 +50', 32, PAPER),
    'ending': ('마침내 해가 떴다', 96, LAMP),
    'ending_hint': ('Enter  타이틀로', 28, PAPER),
    'pause': ('일시 정지', 72, PAPER),
    'pause_hint': ('ESC  계속하기   ·   Q  타이틀로', 28, PAPER),
    'lv': ('Lv', 26, PAPER),
    'levelup': ('레벨 업!  증강을 하나 고르세요', 52, LAMP),
    'levelup_hint': ('1 · 2 · 3 키 또는 카드를 클릭해서 선택', 26, PAPER),
    'aug_hot_flame_name': ('뜨거운 불꽃', 34, PAPER),
    'aug_hot_flame_desc': ('광선 피해 +25%', 24, MUTED),
    'aug_wide_beam_name': ('굵은 광선', 34, PAPER),
    'aug_wide_beam_desc': ('광선 폭 +30%', 24, MUTED),
    'aug_warm_light_name': ('따스한 빛', 34, PAPER),
    'aug_warm_light_desc': ('확산 반경 +15%', 24, MUTED),
    'aug_burning_circle_name': ('타오르는 원', 34, PAPER),
    'aug_burning_circle_desc': ('확산 빛 안의 적도 탄다', 24, MUTED),
    'aug_swift_feet_name': ('가벼운 발', 34, PAPER),
    'aug_swift_feet_desc': ('이동 속도 +15%', 24, MUTED),
    'aug_thick_coat_name': ('두꺼운 외투', 34, PAPER),
    'aug_thick_coat_desc': ('받는 피해 -20%', 24, MUTED),
    'aug_chain_blast_name': ('연쇄 폭발', 34, PAPER),
    'aug_chain_blast_desc': ('처치한 적이 폭발한다', 24, MUTED),
    'aug_firefly_name': ('반딧불 친구', 34, PAPER),
    'aug_firefly_desc': ('주위를 도는 반딧불 +1', 24, MUTED),
}
DIGIT_CHARS = '0123456789:'
DIGIT_W, DIGIT_H = 20, 36       # ui.py 와 같아야 한다


def load_font(size):
    for path, index in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size, index=index)
    raise FileNotFoundError('한글 폰트를 찾을 수 없습니다. FONT_CANDIDATES 에 폰트 경로를 추가하세요.')


def render_text(s, size, color):
    """글자 + 아래쪽 그림자를 그린 투명 배경 이미지"""
    font = load_font(size)
    left, top, right, bottom = font.getbbox(s)
    pad = 4
    im = Image.new('RGBA', (right - left + pad * 2 + 2, bottom - top + pad * 2 + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad - left + 2, pad - top + 2), s, font=font, fill=(5, 4, 15, 200))
    d.text((pad - left, pad - top), s, font=font, fill=color + (255,))
    return im


def make_texts():
    folder = os.path.join(OUT, 'text')
    os.makedirs(folder, exist_ok=True)
    for name, (s, size, color) in TEXTS.items():
        render_text(s, size, color).save(os.path.join(folder, name + '.png'))


def make_digits():
    """숫자 시트: '0123456789:' 를 한 칸에 하나씩"""
    font = load_font(28)
    sheet = Image.new('RGBA', (DIGIT_W * len(DIGIT_CHARS), DIGIT_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)
    for i, ch in enumerate(DIGIT_CHARS):
        left, top, right, bottom = font.getbbox(ch)
        x = i * DIGIT_W + (DIGIT_W - (right - left)) / 2 - left
        y = (DIGIT_H - (bottom - top)) / 2 - top
        d.text((x + 2, y + 2), ch, font=font, fill=(5, 4, 15, 200))
        d.text((x, y), ch, font=font, fill=PAPER + (255,))
    sheet.save(os.path.join(OUT, 'text', 'digits.png'))


if __name__ == '__main__':
    make_spread_hole()
    make_focus_hole()
    for i in (1, 2, 3):                                     # 굵은 광선 단계별 마스크
        make_focus_hole(BEAM_HALF_WIDTH * (1 + 0.3 * i), f'focus_hole_{i}.png')
    make_dark()
    make_oil_bar()
    make_background()
    make_ember()
    make_shade_eyes()
    make_texts()
    make_digits()
    make_red()
    make_shard()
    make_xp_fill()
    make_card()
    make_pips()
    make_ring()
    make_firefly()
    print('resource/ 폴더에 이미지를 만들었습니다.')
