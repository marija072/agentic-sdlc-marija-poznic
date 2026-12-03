import tkinter as tk

from src.game import GameState


def render_initial_board(parent: tk.Misc, state: GameState) -> None:
    rows, columns = state.dimensions
    for row in range(rows):
        for column in range(columns):
            cell = tk.Button(parent, text="", width=2, relief=tk.RAISED)
            cell.grid(row=row, column=column)
