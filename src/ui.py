import tkinter as tk

from src.game import GameState, new_game

_OUTCOME_MESSAGES = {"LOST": "Game Over", "WON": "You Win!"}


def render_initial_board(parent: tk.Misc, state: GameState) -> None:
    rows, columns = state.dimensions
    for row in range(rows):
        for column in range(columns):
            count = state.visible_adjacent_mine_count(row, column)
            text = "" if count is None else str(count)
            if state.is_mine_visible(row, column):
                text = "*"
            cell = tk.Button(
                parent,
                text=text,
                width=2,
                relief=tk.SUNKEN if text else tk.RAISED,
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
        message = _OUTCOME_MESSAGES.get(self.state.status)
        if message is not None:
            rows, columns = self.state.dimensions
            tk.Label(self.board_frame, text=message).grid(
                row=rows, column=0, columnspan=columns
            )
