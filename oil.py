from pico2d import load_image

import game_framework
import game_world


class Oil:
    """기름 방울: 적을 태우면 떨어진다. 주우면 기름이 회복되고, 10초가 지나면 사라진다."""
    image = None
    radius = 14
    LIFE = 10.0

    def __init__(self, x, y, amount):
        if Oil.image is None:
            Oil.image = load_image('resource/item_oil.png')
        self.x, self.y = x, y
        self.amount = amount
        self.life = Oil.LIFE

    def update(self):
        self.life -= game_framework.frame_time
        if self.life <= 0:
            game_world.remove_object(self)

    def draw(self):
        if self.life < 3 and int(self.life * 8) % 2 == 0:     # 사라지기 3초 전부터 깜빡임
            return
        Oil.image.draw(self.x, self.y, 24, 24)

    def handle_collision(self, group, other):
        if group == 'player:oil':
            game_world.remove_object(self)
