from .player import Player


class Move:
    """一步着法的描述,作为命令对象,可保存可恢复"""

    def __init__(self, player: Player, row: int = -1, col: int = -1, is_pass: bool = False):
        self.player = player
        self.row = row
        self.col = col
        self.is_pass = is_pass

    def __repr__(self):
        if self.is_pass:
            return f"<Move {self.player.name_cn()} PASS>"
        return f"<Move {self.player.name_cn()} ({self.row},{self.col})>"

    def to_dict(self):
        return {
            'player': self.player.value,
            'row': self.row,
            'col': self.col,
            'is_pass': self.is_pass,
        }

    @staticmethod
    def from_dict(d):
        return Move(
            player=Player(d['player']),
            row=d['row'],
            col=d['col'],
            is_pass=d['is_pass'],
        )
