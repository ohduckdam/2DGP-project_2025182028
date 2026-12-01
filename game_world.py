# 레이어 순서대로 그린다. GLOW 는 어둠 위에 그려서 어둠 속에서도 보이는 것 (붉은 눈, 유령, 불꽃, 보스)
BACKGROUND, ITEM, OBJECT, DARKNESS, GLOW, UI = 0, 1, 2, 3, 4, 5

world = [[] for _ in range(6)]


def add_object(o, depth=OBJECT):
    world[depth].append(o)


def remove_object(o):
    for layer in world:
        if o in layer:
            layer.remove(o)
            return


def objects(depth):
    return world[depth]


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
