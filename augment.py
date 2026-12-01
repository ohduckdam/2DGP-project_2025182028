import random

import server

MAX_LEVEL = 3

# 증강 목록: 키 → (이름, 설명).  이름/설명 글자 이미지는 tools/make_resources.py 가 resource/text/ 에 만든다
AUGMENTS = {
    'hot_flame': ('뜨거운 불꽃', '광선 피해 +25%'),
    'wide_beam': ('굵은 광선', '광선 폭 +30%'),
    'warm_light': ('따스한 빛', '확산 반경 +15%'),
    'burning_circle': ('타오르는 원', '확산 빛 안의 적도 탄다'),
    'swift_feet': ('가벼운 발', '이동 속도 +15%'),
    'thick_coat': ('두꺼운 외투', '받는 피해 -20%'),
    'chain_blast': ('연쇄 폭발', '처치한 적이 폭발한다'),
    'firefly': ('반딧불 친구', '주위를 도는 반딧불 +1'),
}


def level(key):
    """호롱이 가진 증강 단계 (없으면 0)"""
    return server.player.augments.get(key, 0)


def choices(n=3):
    """아직 최대 단계가 아닌 증강 중 무작위 n개"""
    available = [k for k in AUGMENTS if level(k) < MAX_LEVEL]
    return random.sample(available, min(n, len(available)))


def take(key):
    server.player.augments[key] = level(key) + 1


# ---- 증강 효과 (다른 모듈이 이 값을 읽어서 쓴다) ----
def beam_damage_mult():
    return 1 + 0.25 * level('hot_flame')


def beam_width_mult():
    return 1 + 0.3 * level('wide_beam')


def spread_radius_mult():
    return 1 + 0.15 * level('warm_light')


def spread_dps():
    """타오르는 원: 확산 빛 안의 적이 받는 초당 피해"""
    return 8 * level('burning_circle')


def move_speed_mult():
    return 1 + 0.15 * level('swift_feet')


def damage_taken_mult():
    return 1 - 0.2 * level('thick_coat')


def blast():
    """연쇄 폭발: (반경, 피해). 단계 0이면 None"""
    lv = level('chain_blast')
    if lv == 0:
        return None
    return 70 + 20 * lv, 20 + 15 * lv


def firefly_count():
    return level('firefly')
