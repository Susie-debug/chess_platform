from .game import Game
from .gomoku import Gomoku
from .go import Go


class GameFactory:
    """工厂模式:根据类型名创建对应的游戏实例"""

    _registry = {
        'gomoku': Gomoku,
        'go': Go,
        '五子棋': Gomoku,
        '围棋': Go,
    }

    @classmethod
    def create(cls, game_type: str, size: int) -> Game:
        key = game_type.strip().lower()
        if key in cls._registry:
            return cls._registry[key](size)
        # 兼容中文输入
        if game_type in cls._registry:
            return cls._registry[game_type](size)
        raise ValueError(f"未知的游戏类型: {game_type}")

    @classmethod
    def available_types(cls):
        return ['gomoku', 'go']
