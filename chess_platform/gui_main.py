import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from client import GuiClient


def main():
    GuiClient().run()


if __name__ == '__main__':
    main()
