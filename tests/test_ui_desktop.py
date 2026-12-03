import os

import pytest

from src.game import new_game


@pytest.mark.skipif(
    os.environ.get("RUN_TKINTER_TESTS") != "1",
    reason="requires a desktop display; set RUN_TKINTER_TESTS=1 to run",
)
def test_game_fe_001_1_s1_renders_a_complete_hidden_grid():
    # GIVEN
    import tkinter as tk

    from src.ui import render_initial_board

    rows, columns, mine_count = 3, 4, 2
    state = new_game(rows, columns, mine_count)
    root = tk.Tk()

    try:
        # WHEN
        render_initial_board(root, state)
        root.update()

        # THEN
        cells = root.grid_slaves()
        assert len(cells) == rows * columns
        assert {
            (cell.grid_info()["row"], cell.grid_info()["column"]) for cell in cells
        } == {(row, column) for row in range(rows) for column in range(columns)}
        assert all(cell.winfo_ismapped() for cell in cells)
        assert all(
            cell.cget("text") == "" and cell.cget("relief") == "raised"
            for cell in cells
        )
    finally:
        root.destroy()
