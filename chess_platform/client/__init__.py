from .console_client import ConsoleClient


def __getattr__(name):
    if name == 'GuiClient':
        from .gui_client import GuiClient
        return GuiClient
    raise AttributeError(name)


__all__ = ['ConsoleClient', 'GuiClient']
