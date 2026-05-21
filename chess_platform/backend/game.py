from abc import ABC, abstractmethod
from .board import Board
from .move import Move
from .player import Player


class IllegalMoveError(Exception):
    pass


class Game(ABC):
    """棋类游戏抽象基类。
    子类只需要实现规则相关的方法,通用流程由本类提供。
    """

    def __init__(self, size: int):
        self.board = Board(size)
        self.current_player = Player.BLACK
        self.history = []          # 历史快照,用于悔棋
        self.move_log = []         # 已执行的着法记录
        self.winner = None
        self.finished = False
        self.resign_player = None
        self._observers = []

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def is_legal(self, move: Move) -> tuple[bool, str]: ...

    @abstractmethod
    def apply_move(self, move: Move): ...

    @abstractmethod
    def check_end(self): ...

    @abstractmethod
    def supports_pass(self) -> bool: ...

    # ---- 观察者 ----
    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, **payload):
        for ob in self._observers:
            ob.on_game_event(self, event, payload)

    # ---- 通用流程 ----
    def play(self, move: Move):
        if self.finished:
            raise IllegalMoveError("对局已结束")
        if move.player != self.current_player:
            raise IllegalMoveError(f"当前应由 {self.current_player.name_cn()} 落子")
        if move.is_pass and not self.supports_pass():
            raise IllegalMoveError("当前游戏不支持虚着")

        ok, reason = self.is_legal(move)
        if not ok:
            raise IllegalMoveError(reason)

        self._push_history()
        self.apply_move(move)
        self.move_log.append(move)
        self.check_end()
        if not self.finished:
            self.current_player = self.current_player.opponent()
        self.notify('move', move=move)

    def undo(self) -> bool:
        if not self.history:
            return False
        snap = self.history.pop()
        self.board.restore(snap['board'])
        self.current_player = Player(snap['player'])
        self.finished = snap['finished']
        self.winner = Player(snap['winner']) if snap['winner'] else None
        self.resign_player = Player(snap['resign']) if snap['resign'] else None
        self._restore_extra(snap.get('extra'))
        if self.move_log:
            self.move_log.pop()
        self.notify('undo')
        return True

    def resign(self, player: Player):
        if self.finished:
            raise IllegalMoveError("对局已结束")
        self._push_history()
        self.resign_player = player
        self.winner = player.opponent()
        self.finished = True
        self.notify('resign', player=player)

    def _push_history(self):
        self.history.append({
            'board': self.board.snapshot(),
            'player': self.current_player.value,
            'finished': self.finished,
            'winner': self.winner.value if self.winner else 0,
            'resign': self.resign_player.value if self.resign_player else 0,
            'extra': self._extra_state(),
        })

    def _extra_state(self):
        return None

    def _restore_extra(self, extra):
        pass

    # ---- 存档 ----
    def serialize(self) -> dict:
        return {
            'type': self.name,
            'size': self.board.size,
            'board': [[cell.value if cell else 0 for cell in row]
                      for row in self.board._grid],
            'current': self.current_player.value,
            'finished': self.finished,
            'winner': self.winner.value if self.winner else 0,
            'resign': self.resign_player.value if self.resign_player else 0,
            'move_log': [m.to_dict() for m in self.move_log],
            'extra': self._extra_state(),
        }

    def load_from(self, data: dict):
        if data.get('size') != self.board.size:
            raise IllegalMoveError("存档棋盘大小与当前不匹配")
        for r in range(self.board.size):
            for c in range(self.board.size):
                v = data['board'][r][c]
                self.board.set(r, c, Player(v) if v else None)
        self.current_player = Player(data['current'])
        self.finished = data['finished']
        self.winner = Player(data['winner']) if data['winner'] else None
        self.resign_player = Player(data['resign']) if data['resign'] else None
        self.move_log = [Move.from_dict(d) for d in data['move_log']]
        self.history.clear()
        self._restore_extra(data.get('extra'))
        self.notify('load')
