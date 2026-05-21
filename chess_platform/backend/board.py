from .player import Player


class Board:
    """棋盘,只负责存储和访问格点状态,不包含规则"""

    def __init__(self, size: int):
        if size < 8 or size > 19:
            raise ValueError(f"棋盘大小需在 8-19 之间,当前为 {size}")
        self.size = size
        self._grid = [[None] * size for _ in range(size)]

    def in_range(self, r: int, c: int) -> bool:
        return 0 <= r < self.size and 0 <= c < self.size

    def get(self, r: int, c: int):
        return self._grid[r][c]

    def set(self, r: int, c: int, value):
        self._grid[r][c] = value

    def is_empty(self, r: int, c: int) -> bool:
        return self._grid[r][c] is None

    def is_full(self) -> bool:
        for row in self._grid:
            for cell in row:
                if cell is None:
                    return False
        return True

    def neighbors(self, r: int, c: int):
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if self.in_range(nr, nc):
                yield nr, nc

    def snapshot(self):
        return tuple(tuple(row) for row in self._grid)

    def restore(self, snap):
        for r in range(self.size):
            for c in range(self.size):
                self._grid[r][c] = snap[r][c]

    def clone(self):
        new_board = Board(self.size)
        for r in range(self.size):
            for c in range(self.size):
                new_board._grid[r][c] = self._grid[r][c]
        return new_board

    def count(self, player: Player) -> int:
        n = 0
        for row in self._grid:
            for cell in row:
                if cell == player:
                    n += 1
        return n
