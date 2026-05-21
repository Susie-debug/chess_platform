from backend import GameSession, IllegalMoveError, Player
from .ui_components import (Panel, TextLine, Separator, BoardView,
                            StatusView, HelpView)


HELP_LINES = [
    'start <gomoku|go> <size>   开始新游戏 (size 范围 8-19)',
    'play <row> <col>           在指定位置落子',
    'pass                       不落子 (仅围棋)',
    'undo                       悔棋一步',
    'resign                     投子认负',
    'save <path>                保存当前局面到文件',
    'load <path>                从文件读取局面',
    'restart                    重新开始当前类型游戏',
    'end                        围棋: 结束对局并判定胜负',
    'help on / help off         显示/隐藏操作提示',
    'quit                       退出程序',
]


class ConsoleClient:
    """控制台客户端。
    所有用户输入都通过本类解析,再调用 GameSession,不直接操作 game 内部。
    """

    def __init__(self):
        self.session = GameSession()
        self.last_message = '欢迎使用棋类对战平台'
        self.running = True
        self._build_ui()

    def _build_ui(self):
        # 先设计:把所有组件挂在 root 下
        self.root = Panel(name='root')
        self.status = StatusView(self._get_status_text)
        self.board_view = BoardView(self._get_board)
        self.help_view = HelpView(HELP_LINES)
        self.message_line = TextLine('')

        self.root.add(Separator('=', 60))
        self.root.add(self.status)
        self.root.add(Separator())
        self.root.add(self.board_view)
        self.root.add(Separator())
        self.root.add(self.help_view)
        self.root.add(Separator())
        self.root.add(self.message_line)
        self.root.add(Separator('=', 60))

    def _get_status_text(self) -> str:
        game = self.session.game
        if game is None:
            return '[状态] 未开始游戏'
        gtype = '五子棋' if game.name == 'gomoku' else '围棋'
        if game.finished:
            if game.winner is None:
                outcome = '平局'
            else:
                outcome = f'{game.winner.name_cn()}获胜'
            extra = ''
            if game.name == 'go' and hasattr(game, 'final_score'):
                b, w = game.final_score
                extra = f' (黑 {b} / 白 {w:.1f},贴目 7.5)'
            return f'[状态] {gtype} | 棋盘 {game.board.size}x{game.board.size} | 已结束: {outcome}{extra}'
        cap = ''
        if game.name == 'go':
            cap = f' | 提子 黑{game.captured[Player.BLACK]}/白{game.captured[Player.WHITE]}'
        return (f'[状态] {gtype} | 棋盘 {game.board.size}x{game.board.size} | '
                f'轮到 {game.current_player.name_cn()} ({game.current_player.symbol()}){cap}')

    def _get_board(self):
        if self.session.game is None:
            return None
        return self.session.game.board

    def render(self):
        self.message_line.text = self.last_message
        print('\n' + self.root.render())

    def run(self):
        self.render()
        while self.running:
            try:
                raw = input('\n>>> ').strip()
            except (EOFError, KeyboardInterrupt):
                print('\n退出。')
                break
            if not raw:
                continue
            self._handle(raw)
            self.render()

    # ---- 指令分发 ----
    def _handle(self, raw: str):
        parts = raw.split()
        cmd = parts[0].lower()
        args = parts[1:]
        handlers = {
            'start': self._cmd_start,
            'play': self._cmd_play,
            'pass': self._cmd_pass,
            'undo': self._cmd_undo,
            'resign': self._cmd_resign,
            'save': self._cmd_save,
            'load': self._cmd_load,
            'restart': self._cmd_restart,
            'end': self._cmd_end,
            'help': self._cmd_help,
            'quit': self._cmd_quit,
            'exit': self._cmd_quit,
        }
        handler = handlers.get(cmd)
        if handler is None:
            self.last_message = f'未识别的指令: {cmd},输入 help on 查看指令'
            return
        try:
            handler(args)
        except IllegalMoveError as e:
            self.last_message = f'[错误] {e}'
        except Exception as e:
            self.last_message = f'[异常] {type(e).__name__}: {e}'

    # ---- 各指令实现 ----
    def _cmd_start(self, args):
        if self.session.is_active():
            self.last_message = '当前对局尚未结束,请先 restart 或 resign'
            return
        if len(args) < 2:
            self.last_message = '用法: start <gomoku|go> <size>'
            return
        gtype = args[0]
        try:
            size = int(args[1])
        except ValueError:
            self.last_message = f'棋盘大小必须为整数: {args[1]}'
            return
        try:
            self.session.start(gtype, size)
            self.last_message = f'新游戏开始: {gtype} {size}x{size}'
        except ValueError as e:
            self.last_message = f'[错误] {e}'

    def _cmd_play(self, args):
        if len(args) < 2:
            self.last_message = '用法: play <row> <col>'
            return
        try:
            r, c = int(args[0]), int(args[1])
        except ValueError:
            self.last_message = '坐标必须为整数'
            return
        self.session.play(r, c)
        self.last_message = f'落子 ({r},{c})'

    def _cmd_pass(self, args):
        self.session.pass_turn()
        self.last_message = '虚着 (pass)'

    def _cmd_undo(self, args):
        ok = self.session.undo()
        self.last_message = '悔棋成功' if ok else '[错误] 没有可悔的棋'

    def _cmd_resign(self, args):
        self.session.resign()
        self.last_message = '已投子认负'

    def _cmd_save(self, args):
        if not args:
            self.last_message = '用法: save <path>'
            return
        try:
            self.session.save(args[0])
            self.last_message = f'已保存到 {args[0]}'
        except OSError as e:
            self.last_message = f'[错误] 保存失败: {e}'

    def _cmd_load(self, args):
        if not args:
            self.last_message = '用法: load <path>'
            return
        self.session.load(args[0])
        self.last_message = f'已读取存档 {args[0]}'

    def _cmd_restart(self, args):
        if self.session.game is None:
            self.last_message = '尚未开始任何游戏'
            return
        gtype = self.session.game.name
        size = self.session.game.board.size
        self.session.start(gtype, size)
        self.last_message = f'已重新开始: {gtype} {size}x{size}'

    def _cmd_end(self, args):
        if self.session.game is None:
            self.last_message = '尚未开始游戏'
            return
        if self.session.game.name != 'go':
            self.last_message = 'end 指令仅用于围棋'
            return
        if self.session.game.finished:
            self.last_message = '对局已结束'
            return
        self.session.game.force_end()
        self.last_message = '已强制结束并判定胜负'

    def _cmd_help(self, args):
        if args and args[0].lower() == 'off':
            self.help_view.hide()
            self.last_message = '已隐藏操作提示 (help on 重新显示)'
        else:
            self.help_view.show()
            self.last_message = '已显示操作提示'

    def _cmd_quit(self, args):
        self.running = False
        self.last_message = '再见'
