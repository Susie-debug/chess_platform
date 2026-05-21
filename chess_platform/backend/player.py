from enum import Enum


class Player(Enum):
    BLACK = 1
    WHITE = 2

    def opponent(self):
        return Player.WHITE if self == Player.BLACK else Player.BLACK

    def symbol(self):
        return '●' if self == Player.BLACK else '○'

    def name_cn(self):
        return '黑方' if self == Player.BLACK else '白方'
