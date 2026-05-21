from .game import Game, IllegalMoveError
from .move import Move
from .player import Player


class Go(Game):
    """围棋:提子规则、禁止全局同型(简化:ko 仅限单子劫)、双方连续 pass 终局。
    胜负采用数子法(中国规则简化版)。
    """

    def __init__(self, size: int):
        super().__init__(size)
        self.captured = {Player.BLACK: 0, Player.WHITE: 0}
        self.consecutive_pass = 0
        self.last_capture_pos = None   # 用于简单劫争判定
        self.last_capture_player = None

    @property
    def name(self) -> str:
        return 'go'

    def supports_pass(self) -> bool:
        return True

    def is_legal(self, move: Move):
        if move.is_pass:
            return True, ""
        r, c = move.row, move.col
        if not self.board.in_range(r, c):
            return False, f"位置 ({r},{c}) 超出棋盘范围"
        if not self.board.is_empty(r, c):
            return False, f"位置 ({r},{c}) 已有棋子"

        # 模拟落子,检查自杀和劫
        clone = self.board.clone()
        clone.set(r, c, move.player)
        opp = move.player.opponent()
        captured_stones = []
        for nr, nc in clone.neighbors(r, c):
            if clone.get(nr, nc) == opp:
                group, liberties = self._group_and_liberties(clone, nr, nc)
                if not liberties:
                    captured_stones.extend(group)
                    for sr, sc in group:
                        clone.set(sr, sc, None)

        _, my_libs = self._group_and_liberties(clone, r, c)
        if not my_libs and not captured_stones:
            return False, "禁止自杀:落子后无气"

        # 简单劫争:若上一步是对方提走我方一子,且本次落子位置正是上一步的提走点,
        # 并且本次也只提走对方一子,且提走位置正是上一步对方落子位置 -> 禁手
        if len(captured_stones) == 1 and self.last_capture_pos is not None:
            if (r, c) == self.last_capture_pos and \
                    captured_stones[0] == self.last_capture_player_move:
                return False, "禁止劫争立即回提"

        return True, ""

    def apply_move(self, move: Move):
        if move.is_pass:
            self.consecutive_pass += 1
            self.last_capture_pos = None
            self.last_capture_player_move = None
            return

        self.consecutive_pass = 0
        r, c = move.row, move.col
        self.board.set(r, c, move.player)
        opp = move.player.opponent()
        all_captured = []
        for nr, nc in self.board.neighbors(r, c):
            if self.board.get(nr, nc) == opp:
                group, liberties = self._group_and_liberties(self.board, nr, nc)
                if not liberties:
                    for sr, sc in group:
                        self.board.set(sr, sc, None)
                        all_captured.append((sr, sc))

        self.captured[move.player] += len(all_captured)

        # 记录劫争信息:只提一子时,记录提走的位置和本次落子位置
        if len(all_captured) == 1:
            self.last_capture_pos = all_captured[0]
            self.last_capture_player_move = (r, c)
        else:
            self.last_capture_pos = None
            self.last_capture_player_move = None

    def check_end(self):
        if self.consecutive_pass >= 2:
            self.finished = True
            self._judge_score()

    def force_end(self):
        """玩家主动要求结束(双方都不想再下),进行胜负判断"""
        if self.finished:
            return
        self.finished = True
        self._judge_score()

    def _judge_score(self):
        """中国规则数子法简化:
        每方得分 = 自己活子数 + 自己独占空交叉点数
        贴目: 黑贴 7.5 目
        """
        black_score, white_score = self._area_score()
        komi = 7.5
        white_score += komi
        if black_score > white_score:
            self.winner = Player.BLACK
        elif white_score > black_score:
            self.winner = Player.WHITE
        else:
            self.winner = None
        self.final_score = (black_score, white_score)

    def _area_score(self):
        size = self.board.size
        black = self.board.count(Player.BLACK)
        white = self.board.count(Player.WHITE)

        visited = [[False] * size for _ in range(size)]
        black_territory = 0
        white_territory = 0
        for r in range(size):
            for c in range(size):
                if visited[r][c] or self.board.get(r, c) is not None:
                    continue
                # BFS 空区域,记录接触的颜色
                region = []
                touched = set()
                stack = [(r, c)]
                visited[r][c] = True
                while stack:
                    cr, cc = stack.pop()
                    region.append((cr, cc))
                    for nr, nc in self.board.neighbors(cr, cc):
                        cell = self.board.get(nr, nc)
                        if cell is None:
                            if not visited[nr][nc]:
                                visited[nr][nc] = True
                                stack.append((nr, nc))
                        else:
                            touched.add(cell)
                if touched == {Player.BLACK}:
                    black_territory += len(region)
                elif touched == {Player.WHITE}:
                    white_territory += len(region)
                # 双方都接触的为公气,不计入任何一方
        return black + black_territory, white + white_territory

    def _group_and_liberties(self, board, r: int, c: int):
        color = board.get(r, c)
        if color is None:
            return [], set()
        visited = set()
        group = []
        liberties = set()
        stack = [(r, c)]
        while stack:
            cr, cc = stack.pop()
            if (cr, cc) in visited:
                continue
            visited.add((cr, cc))
            group.append((cr, cc))
            for nr, nc in board.neighbors(cr, cc):
                cell = board.get(nr, nc)
                if cell is None:
                    liberties.add((nr, nc))
                elif cell == color and (nr, nc) not in visited:
                    stack.append((nr, nc))
        return group, liberties

    def _extra_state(self):
        return {
            'captured_b': self.captured[Player.BLACK],
            'captured_w': self.captured[Player.WHITE],
            'cpass': self.consecutive_pass,
            'last_cap': self.last_capture_pos,
            'last_cap_move': getattr(self, 'last_capture_player_move', None),
        }

    def _restore_extra(self, extra):
        if extra is None:
            return
        self.captured[Player.BLACK] = extra.get('captured_b', 0)
        self.captured[Player.WHITE] = extra.get('captured_w', 0)
        self.consecutive_pass = extra.get('cpass', 0)
        self.last_capture_pos = extra.get('last_cap')
        self.last_capture_player_move = extra.get('last_cap_move')
