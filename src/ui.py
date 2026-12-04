import tkinter as tk
from collections.abc import Callable
from functools import partial

from src.game import GameState, new_game, reveal_cell, toggle_flag

_OUTCOME_MESSAGES = {"LOST": "Game Over", "WON": "You Win!"}


def render_initial_board(parent: tk.Misc, state: GameState) -> None:
    rows, columns = state.dimensions
    for row in range(rows):
        for column in range(columns):
            count = state.visible_adjacent_mine_count(row, column)
            mine_visible = state.is_mine_visible(row, column)
            text = "" if count is None else str(count)
            if mine_visible:
                text = "*"
            elif state.is_flag_visible(row, column):
                text = "F"
            cell = tk.Button(
                parent,
                text=text,
                width=2,
                relief=tk.SUNKEN if count is not None or mine_visible else tk.RAISED,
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

    def _toggle_flag(self, row: int, column: int, _event: tk.Event) -> None:
        self._dispatch_board_action(toggle_flag, row, column)

    def _reveal_cell(self, row: int, column: int) -> None:
        self._dispatch_board_action(reveal_cell, row, column)

    def _dispatch_board_action(
        self, action: Callable[[GameState, int, int], GameState], row: int, column: int
    ) -> None:
        if self.state.status != "IN_PROGRESS" or self.state.is_cell_revealed(
            row, column
        ):
            return
        self.state = action(self.state, row, column)
        self._redraw_board()

    def _redraw_board(self) -> None:
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        render_initial_board(self.board_frame, self.state)
        for cell in self.board_frame.grid_slaves():
            position = cell.grid_info()
            row, column = position["row"], position["column"]
            cell.configure(command=partial(self._reveal_cell, row, column))
            cell.bind("<ButtonRelease-3>", partial(self._toggle_flag, row, column))
        message = _OUTCOME_MESSAGES.get(self.state.status)
        if message is not None:
            rows, columns = self.state.dimensions
            tk.Label(self.board_frame, text=message).grid(
                row=rows, column=0, columnspan=columns
            )
