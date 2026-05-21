from .game import Game, IllegalMoveError
from .move import Move
from .player import Player


class Gomoku(Game):
    """五子棋:连成五子获胜,棋盘填满平局"""

    @property
    def name(self) -> str:
        return 'gomoku'

    def supports_pass(self) -> bool:
        return False

    def is_legal(self, move: Move):
        if move.is_pass:
            return False, "五子棋不支持虚着"
        r, c = move.row, move.col
        if not self.board.in_range(r, c):
            return False, f"位置 ({r},{c}) 超出棋盘范围"
        if not self.board.is_empty(r, c):
            return False, f"位置 ({r},{c}) 已有棋子"
        return True, ""

    def apply_move(self, move: Move):
        self.board.set(move.row, move.col, move.player)

    def check_end(self):
        if self.move_log:
            last = self.move_log[-1]
            if not last.is_pass and self._has_five(last.row, last.col, last.player):
                self.winner = last.player
                self.finished = True
                return
        if self.board.is_full():
            self.finished = True
            self.winner = None  # 平局

    def _has_five(self, r: int, c: int, player: Player) -> bool:
        dirs = ((1, 0), (0, 1), (1, 1), (1, -1))
        for dr, dc in dirs:
            count = 1
            i = 1
            while self.board.in_range(r + dr * i, c + dc * i) and \
                    self.board.get(r + dr * i, c + dc * i) == player:
                count += 1
                i += 1
            i = 1
            while self.board.in_range(r - dr * i, c - dc * i) and \
                    self.board.get(r - dr * i, c - dc * i) == player:
                count += 1
                i += 1
            if count >= 5:
                return True
        return False
