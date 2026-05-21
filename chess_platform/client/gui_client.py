import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from backend import GameSession, IllegalMoveError, Player


class BoardCanvas(tk.Canvas):
    """棋盘画布:只负责绘制和处理点击,不持有规则逻辑"""

    CELL = 32
    MARGIN = 25

    def __init__(self, master, on_click):
        super().__init__(master, bg='#d9b87a', highlightthickness=0)
        self.size = 15
        self.on_click = on_click
        self.board_ref = None
        self.bind('<Button-1>', self._handle_click)

    def set_board(self, board):
        self.board_ref = board
        self.size = board.size if board else self.size
        side = self.MARGIN * 2 + self.CELL * (self.size - 1)
        self.config(width=side, height=side)
        self.redraw()

    def redraw(self):
        self.delete('all')
        n = self.size
        # 棋盘线
        for i in range(n):
            x = self.MARGIN + i * self.CELL
            self.create_line(self.MARGIN, x,
                             self.MARGIN + (n - 1) * self.CELL, x)
            self.create_line(x, self.MARGIN, x,
                             self.MARGIN + (n - 1) * self.CELL)
        # 星位
        star_points = self._star_points(n)
        for r, c in star_points:
            x = self.MARGIN + c * self.CELL
            y = self.MARGIN + r * self.CELL
            self.create_oval(x - 3, y - 3, x + 3, y + 3, fill='black')
        # 棋子
        if self.board_ref:
            for r in range(n):
                for c in range(n):
                    cell = self.board_ref.get(r, c)
                    if cell:
                        self._draw_stone(r, c, cell)

    def _draw_stone(self, r, c, player):
        x = self.MARGIN + c * self.CELL
        y = self.MARGIN + r * self.CELL
        radius = self.CELL // 2 - 2
        color = 'black' if player == Player.BLACK else 'white'
        outline = 'black'
        self.create_oval(x - radius, y - radius, x + radius, y + radius,
                         fill=color, outline=outline, width=1)

    def _star_points(self, n):
        if n < 9:
            return []
        if n == 9:
            return [(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)]
        if n <= 13:
            return [(3, 3), (3, n - 4), (n - 4, 3), (n - 4, n - 4),
                    (n // 2, n // 2)]
        return [(3, 3), (3, n // 2), (3, n - 4),
                (n // 2, 3), (n // 2, n // 2), (n // 2, n - 4),
                (n - 4, 3), (n - 4, n // 2), (n - 4, n - 4)]

    def _handle_click(self, event):
        if self.board_ref is None:
            return
        c = round((event.x - self.MARGIN) / self.CELL)
        r = round((event.y - self.MARGIN) / self.CELL)
        if 0 <= r < self.size and 0 <= c < self.size:
            self.on_click(r, c)


class GuiClient:
    """GUI 客户端。
    显示逻辑(本类)与业务逻辑(GameSession)分离,
    本类只把事件翻译为 GameSession 调用,再把结果刷新到界面。
    """

    def __init__(self):
        self.session = GameSession()
        self.root = tk.Tk()
        self.root.title('棋类对战平台')
        self.root.resizable(False, False)
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        # 顶部控制区
        top = ttk.Frame(self.root, padding=8)
        top.grid(row=0, column=0, sticky='ew')

        ttk.Label(top, text='游戏类型:').grid(row=0, column=0)
        self.type_var = tk.StringVar(value='gomoku')
        ttk.Combobox(top, textvariable=self.type_var,
                     values=['gomoku', 'go'], width=10,
                     state='readonly').grid(row=0, column=1, padx=4)

        ttk.Label(top, text='棋盘大小:').grid(row=0, column=2, padx=(10, 0))
        self.size_var = tk.IntVar(value=15)
        ttk.Spinbox(top, from_=8, to=19, textvariable=self.size_var,
                    width=5).grid(row=0, column=3, padx=4)

        ttk.Button(top, text='开始新游戏',
                   command=self._on_start).grid(row=0, column=4, padx=4)
        ttk.Button(top, text='重新开始',
                   command=self._on_restart).grid(row=0, column=5, padx=4)

        # 中部:棋盘 + 右侧操作面板
        middle = ttk.Frame(self.root, padding=8)
        middle.grid(row=1, column=0)

        self.canvas = BoardCanvas(middle, on_click=self._on_board_click)
        self.canvas.grid(row=0, column=0, padx=(0, 12))

        side = ttk.Frame(middle)
        side.grid(row=0, column=1, sticky='n')

        ttk.Button(side, text='不落子 (pass)',
                   command=self._on_pass).grid(row=0, column=0, sticky='ew', pady=2)
        ttk.Button(side, text='悔棋',
                   command=self._on_undo).grid(row=1, column=0, sticky='ew', pady=2)
        ttk.Button(side, text='认负',
                   command=self._on_resign).grid(row=2, column=0, sticky='ew', pady=2)
        ttk.Button(side, text='结束并判负 (围棋)',
                   command=self._on_end).grid(row=3, column=0, sticky='ew', pady=2)
        ttk.Separator(side, orient='horizontal').grid(row=4, column=0,
                                                     sticky='ew', pady=6)
        ttk.Button(side, text='保存局面',
                   command=self._on_save).grid(row=5, column=0, sticky='ew', pady=2)
        ttk.Button(side, text='读取局面',
                   command=self._on_load).grid(row=6, column=0, sticky='ew', pady=2)
        ttk.Separator(side, orient='horizontal').grid(row=7, column=0,
                                                     sticky='ew', pady=6)
        self.hint_btn = ttk.Button(side, text='隐藏提示',
                                   command=self._on_toggle_hint)
        self.hint_btn.grid(row=8, column=0, sticky='ew', pady=2)

        # 底部:状态 + 提示
        bottom = ttk.Frame(self.root, padding=8)
        bottom.grid(row=2, column=0, sticky='ew')

        self.status_var = tk.StringVar(value='请开始新游戏')
        ttk.Label(bottom, textvariable=self.status_var,
                  font=('Arial', 10, 'bold')).pack(anchor='w')

        self.message_var = tk.StringVar(value='')
        ttk.Label(bottom, textvariable=self.message_var,
                  foreground='#a05000').pack(anchor='w')

        self.hint_var = tk.StringVar(
            value='提示: 点击棋盘交叉点落子。围棋可使用 pass 与 结束并判负。')
        self.hint_label = ttk.Label(bottom, textvariable=self.hint_var,
                                    foreground='#555555')
        self.hint_label.pack(anchor='w', pady=(4, 0))
        self.hint_visible = True

    # ---- 事件处理 ----
    def _on_start(self):
        if self.session.is_active():
            if not messagebox.askyesno('确认', '当前对局未结束,是否放弃当前对局开始新游戏?'):
                return
        try:
            self.session.start(self.type_var.get(), self.size_var.get())
            self._set_message(f'新游戏: {self.type_var.get()} {self.size_var.get()}x{self.size_var.get()}')
        except (ValueError, IllegalMoveError) as e:
            messagebox.showerror('错误', str(e))
            return
        self._refresh(force_resize=True)

    def _on_restart(self):
        if self.session.game is None:
            messagebox.showinfo('提示', '请先选择类型并开始游戏')
            return
        gtype = self.session.game.name
        size = self.session.game.board.size
        self.session.start(gtype, size)
        self._set_message('已重新开始')
        self._refresh(force_resize=True)

    def _on_board_click(self, r, c):
        if not self.session.has_game():
            self._set_message('请先开始新游戏')
            return
        try:
            self.session.play(r, c)
            self._set_message(f'落子 ({r},{c})')
        except IllegalMoveError as e:
            self._set_message(f'错误: {e}')
        self._refresh()
        self._check_finished()

    def _on_pass(self):
        try:
            self.session.pass_turn()
            self._set_message('虚着 (pass)')
        except IllegalMoveError as e:
            self._set_message(f'错误: {e}')
        self._refresh()
        self._check_finished()

    def _on_undo(self):
        try:
            ok = self.session.undo()
            self._set_message('已悔棋' if ok else '无可悔棋步')
        except IllegalMoveError as e:
            self._set_message(f'错误: {e}')
        self._refresh()

    def _on_resign(self):
        if not self.session.is_active():
            self._set_message('当前没有进行中的对局')
            return
        if not messagebox.askyesno('确认', '确定认负吗?'):
            return
        try:
            self.session.resign()
            self._set_message('已认负')
        except IllegalMoveError as e:
            self._set_message(f'错误: {e}')
        self._refresh()
        self._check_finished()

    def _on_end(self):
        if not self.session.has_game() or self.session.game.name != 'go':
            self._set_message('仅围棋支持')
            return
        if not self.session.is_active():
            self._set_message('对局已结束')
            return
        self.session.game.force_end()
        self._set_message('已结束并判定胜负')
        self._refresh()
        self._check_finished()

    def _on_save(self):
        if not self.session.has_game():
            self._set_message('暂无可保存的局面')
            return
        path = filedialog.asksaveasfilename(defaultextension='.json',
                                            filetypes=[('JSON', '*.json')])
        if not path:
            return
        try:
            self.session.save(path)
            self._set_message(f'已保存到 {path}')
        except (IllegalMoveError, OSError) as e:
            messagebox.showerror('保存失败', str(e))

    def _on_load(self):
        path = filedialog.askopenfilename(filetypes=[('JSON', '*.json'),
                                                     ('All', '*.*')])
        if not path:
            return
        try:
            self.session.load(path)
            self._set_message(f'已读取 {path}')
        except IllegalMoveError as e:
            messagebox.showerror('读取失败', str(e))
            return
        self._refresh(force_resize=True)

    def _on_toggle_hint(self):
        if self.hint_visible:
            self.hint_label.pack_forget()
            self.hint_btn.config(text='显示提示')
        else:
            self.hint_label.pack(anchor='w', pady=(4, 0))
            self.hint_btn.config(text='隐藏提示')
        self.hint_visible = not self.hint_visible

    # ---- 内部 ----
    def _refresh(self, force_resize=False):
        if self.session.has_game():
            if force_resize or self.canvas.board_ref is not self.session.game.board:
                self.canvas.set_board(self.session.game.board)
            else:
                self.canvas.redraw()
        self._update_status()

    def _update_status(self):
        game = self.session.game
        if game is None:
            self.status_var.set('未开始')
            return
        gtype = '五子棋' if game.name == 'gomoku' else '围棋'
        if game.finished:
            if game.winner is None:
                outcome = '平局'
            else:
                outcome = f'{game.winner.name_cn()}获胜'
            extra = ''
            if game.name == 'go' and hasattr(game, 'final_score'):
                b, w = game.final_score
                extra = f' (黑 {b} / 白 {w:.1f})'
            self.status_var.set(f'{gtype} {game.board.size}x{game.board.size} | 已结束: {outcome}{extra}')
        else:
            cap = ''
            if game.name == 'go':
                cap = f' | 提子 黑{game.captured[Player.BLACK]}/白{game.captured[Player.WHITE]}'
            self.status_var.set(
                f'{gtype} {game.board.size}x{game.board.size} | 轮到 {game.current_player.name_cn()}{cap}')

    def _check_finished(self):
        game = self.session.game
        if game and game.finished:
            if game.winner is None:
                msg = '平局'
            else:
                msg = f'{game.winner.name_cn()}获胜'
            if game.name == 'go' and hasattr(game, 'final_score'):
                b, w = game.final_score
                msg += f'\n黑方 {b} 目,白方 {w:.1f} 目 (含贴目 7.5)'
            messagebox.showinfo('对局结束', msg)

    def _set_message(self, msg):
        self.message_var.set(msg)

    def run(self):
        self.root.mainloop()
