import logging
import tkinter as tk

from src.game import new_game
from src.ui import GameWindow

DEFAULT_ROWS = 3
DEFAULT_COLUMNS = 4
DEFAULT_MINE_COUNT = 2


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    defaults = (DEFAULT_ROWS, DEFAULT_COLUMNS, DEFAULT_MINE_COUNT)
    state = new_game(*defaults)

    window = tk.Tk()
    window.title("Minesweeper")
    GameWindow(window, state, defaults)
    window.mainloop()


if __name__ == "__main__":
    main()
