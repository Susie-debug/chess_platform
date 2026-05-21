import json
import os
from .game_factory import GameFactory
from .game import IllegalMoveError
from .move import Move
from .player import Player


class GameSession:
    """游戏会话:封装当前 game 对象,统一对外接口。
    客户端只通过 GameSession 操作后端,降低耦合。
    """

    def __init__(self):
        self.game = None

    def is_active(self) -> bool:
        return self.game is not None and not self.game.finished

    def has_game(self) -> bool:
        return self.game is not None

    def start(self, game_type: str, size: int):
        self.game = GameFactory.create(game_type, size)
        return self.game

    def play(self, row: int, col: int):
        if self.game is None:
            raise IllegalMoveError("尚未开始游戏")
        move = Move(self.game.current_player, row, col, is_pass=False)
        self.game.play(move)

    def pass_turn(self):
        if self.game is None:
            raise IllegalMoveError("尚未开始游戏")
        move = Move(self.game.current_player, is_pass=True)
        self.game.play(move)

    def resign(self):
        if self.game is None:
            raise IllegalMoveError("尚未开始游戏")
        self.game.resign(self.game.current_player)

    def undo(self) -> bool:
        if self.game is None:
            raise IllegalMoveError("尚未开始游戏")
        return self.game.undo()

    def save(self, path: str):
        if self.game is None:
            raise IllegalMoveError("尚未开始游戏,无可保存内容")
        data = self.game.serialize()
        dir_path = os.path.dirname(path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, path: str):
        if not os.path.exists(path):
            raise IllegalMoveError(f"存档文件不存在: {path}")
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise IllegalMoveError(f"存档文件格式错误: {e}")

        required = {'type', 'size', 'board', 'current'}
        if not required.issubset(data.keys()):
            raise IllegalMoveError("存档文件字段缺失")

        try:
            new_game = GameFactory.create(data['type'], data['size'])
            new_game.load_from(data)
            # 仅在完全成功后才替换当前 game,失败时保持原状
            self.game = new_game
        except (ValueError, KeyError) as e:
            raise IllegalMoveError(f"存档文件内容不合法: {e}")
