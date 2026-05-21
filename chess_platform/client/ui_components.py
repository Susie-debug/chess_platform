from abc import ABC, abstractmethod


class Component(ABC):
    """UI 组件抽象基类。所有组件先创建(设计),再统一 render(建造)。"""

    def __init__(self, name: str = ''):
        self.name = name
        self.visible = True
        self.children = []

    def add(self, child):
        self.children.append(child)
        return self

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    @abstractmethod
    def render(self) -> str: ...


class TextLine(Component):
    def __init__(self, text: str, name: str = ''):
        super().__init__(name)
        self.text = text

    def render(self) -> str:
        if not self.visible:
            return ''
        return self.text


class Separator(Component):
    def __init__(self, char: str = '-', length: int = 60, name: str = ''):
        super().__init__(name)
        self.char = char
        self.length = length

    def render(self) -> str:
        if not self.visible:
            return ''
        return self.char * self.length


class Panel(Component):
    """容器组件:把多个子组件渲染拼接"""

    def __init__(self, name: str = '', sep: str = '\n'):
        super().__init__(name)
        self.sep = sep

    def render(self) -> str:
        if not self.visible:
            return ''
        parts = []
        for c in self.children:
            r = c.render()
            if r:
                parts.append(r)
        return self.sep.join(parts)


class BoardView(Component):
    """棋盘组件,渲染时实时反映 board 状态"""

    def __init__(self, board_ref_fn, name: str = 'board'):
        super().__init__(name)
        self.get_board = board_ref_fn

    def render(self) -> str:
        if not self.visible:
            return ''
        board = self.get_board()
        if board is None:
            return '(尚未开始游戏)'
        size = board.size
        lines = []
        # 列号
        header = '   ' + ' '.join(f'{i:2d}' for i in range(size))
        lines.append(header)
        for r in range(size):
            row_cells = []
            for c in range(size):
                cell = board.get(r, c)
                if cell is None:
                    row_cells.append(' .')
                else:
                    row_cells.append(' ' + cell.symbol())
            lines.append(f'{r:2d} ' + ' '.join(row_cells))
        return '\n'.join(lines)


class StatusView(Component):
    def __init__(self, status_fn, name: str = 'status'):
        super().__init__(name)
        self.get_status = status_fn

    def render(self) -> str:
        if not self.visible:
            return ''
        return self.get_status()


class HelpView(Component):
    """提示组件,用户可以隐藏/显示"""

    def __init__(self, lines, name: str = 'help'):
        super().__init__(name)
        self.lines = lines

    def render(self) -> str:
        if not self.visible:
            return ''
        result = ['【操作提示】']
        result.extend('  ' + line for line in self.lines)
        return '\n'.join(result)
