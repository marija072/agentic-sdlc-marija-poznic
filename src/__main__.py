import logging
import tkinter as tk

from src.game import new_game
from src.ui import render_initial_board

DEFAULT_ROWS = 3
DEFAULT_COLUMNS = 4
DEFAULT_MINE_COUNT = 2


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    state = new_game(DEFAULT_ROWS, DEFAULT_COLUMNS, DEFAULT_MINE_COUNT)

    window = tk.Tk()
    window.title("Minesweeper")
    render_initial_board(window, state)
    window.mainloop()


if __name__ == "__main__":
    main()
