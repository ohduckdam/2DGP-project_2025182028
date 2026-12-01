import math

# 레이어 순서대로 그린다. GLOW 는 어둠 위에 그려서 어둠 속에서도 보이는 것 (붉은 눈, 유령, 불꽃, 보스)
BACKGROUND, ITEM, OBJECT, DARKNESS, GLOW, UI = 0, 1, 2, 3, 4, 5

world = [[] for _ in range(6)]
collision_pairs = {}      # 충돌 그룹 이름 → [A 쪽 목록, B 쪽 목록]


def add_object(o, depth=OBJECT):
    world[depth].append(o)


def remove_object(o):
    for layer in world:
        if o in layer:
            layer.remove(o)
            remove_collision_object(o)
            return


def objects(depth):
    return world[depth]


def add_collision_pair(group, a, b):
    if group not in collision_pairs:
        collision_pairs[group] = [[], []]
    if a:
        collision_pairs[group][0].append(a)
    if b:
        collision_pairs[group][1].append(b)


def remove_collision_object(o):
    for pairs in collision_pairs.values():
        if o in pairs[0]:
            pairs[0].remove(o)
        if o in pairs[1]:
            pairs[1].remove(o)


def collide(a, b):
    """원과 원 충돌: 중심 사이 거리가 두 반지름의 합보다 작으면 충돌"""
    return math.hypot(a.x - b.x, a.y - b.y) < a.radius + b.radius


def handle_collisions():
    for group, (list_a, list_b) in list(collision_pairs.items()):
        for a in list_a[:]:
            for b in list_b[:]:
                if a in list_a and b in list_b and collide(a, b):
                    a.handle_collision(group, b)
                    b.handle_collision(group, a)


def update():
    for layer in world:
        for o in layer[:]:
            o.update()


def render():
    for layer in world:
        for o in layer[:]:
            o.draw()


def clear():
    for layer in world:
        layer.clear()
    collision_pairs.clear()
