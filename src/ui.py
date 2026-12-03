import tkinter as tk

from src.game import GameState, new_game


def render_initial_board(parent: tk.Misc, state: GameState) -> None:
    rows, columns = state.dimensions
    for row in range(rows):
        for column in range(columns):
            count = state.visible_adjacent_mine_count(row, column)
            cell = tk.Button(
                parent,
                text="" if count is None else str(count),
                width=2,
                relief=tk.RAISED if count is None else tk.SUNKEN,
            )
            cell.grid(row=row, column=column)


class GameWindow:
    def __init__(
        self, parent: tk.Misc, state: GameState, defaults: tuple[int, int, int]
    ) -> None:
        self.state = state
        self._defaults = defaults
        self.board_frame = tk.Frame(parent)
        self.board_frame.pack()
        self._redraw_board()

        self.new_game_button = tk.Button(
            parent, text="New Game", command=self._start_new_game
        )
        self.new_game_button.pack()

    def _start_new_game(self) -> None:
        self.state = new_game(*self._defaults)
        self._redraw_board()

    def _redraw_board(self) -> None:
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        render_initial_board(self.board_frame, self.state)
