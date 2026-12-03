import os
import subprocess  # nosec B404 - Used to exercise native startup in isolation.
import sys
from pathlib import Path
from threading import Thread, get_ident
from unittest.mock import patch

import pytest

from src.game import new_game

pytestmark = pytest.mark.skipif(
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


@pytest.mark.parametrize("completed_status", ["WON", "LOST"])
def test_game_infra_001_3_s1_new_game_click_is_handled_synchronously(completed_status):
    # GIVEN
    import tkinter as tk

    from src import ui

    parameters = (3, 4, 2)
    previous = new_game(*parameters)
    previous.status = completed_status
    root = tk.Tk()
    ui_thread = get_ident()
    events = []
    render = ui.render_initial_board

    try:
        window = ui.GameWindow(root, previous, parameters)
        root.update()

        def request_game(*args):
            state = new_game(*args)
            events.append(("game returned", get_ident(), id(state)))
            return state

        def redraw(parent, state):
            events.append(("render started", get_ident(), id(state)))
            render(parent, state)

        def click_new_game():
            button = window.new_game_button
            try:
                for event in ("<Enter>", "<ButtonPress-1>", "<ButtonRelease-1>"):
                    button.event_generate(event, x=5, y=5, when="now")
                events.append(("click returned", get_ident(), id(window.state)))
            finally:
                root.quit()

        # WHEN
        with (
            patch.object(ui, "new_game", side_effect=request_game),
            patch.object(ui, "render_initial_board", side_effect=redraw),
            patch.object(
                Thread, "start", side_effect=AssertionError("Unexpected worker thread")
            ) as start_worker,
        ):
            root.after_idle(click_new_game)
            root.mainloop()

        # THEN
        assert events == [
            ("game returned", ui_thread, id(window.state)),
            ("render started", ui_thread, id(window.state)),
            ("click returned", ui_thread, id(window.state)),
        ]
        start_worker.assert_not_called()
    finally:
        root.destroy()


def test_game_infra_001_1_s1_native_window_opens_and_closes_cleanly():
    # GIVEN
    project_root = Path(__file__).resolve().parents[1]
    script = """
import runpy
import socket
import sys
import tkinter as tk
from unittest.mock import patch

def deny_ip_sockets(event, args):
    if event == "socket.__new__" and args[1] in {socket.AF_INET, socket.AF_INET6}:
        raise RuntimeError("IP networking is unavailable")

sys.addaudithook(deny_ip_sockets)
create_root = tk.Tk
windows = []
mapped = []

def open_window(*args, **kwargs):
    root = create_root(*args, **kwargs)
    windows.append(root)

    def on_map(event):
        if event.widget is root:
            mapped.append(root)
            root.after_idle(lambda: root.tk.call(root.protocol("WM_DELETE_WINDOW")))

    root.bind("<Map>", on_map)
    return root

with patch.object(tk, "Tk", side_effect=open_window):
    runpy.run_module("src", run_name="__main__")

assert len(windows) == 1 and mapped == windows
assert not windows[0].tk.call("info", "commands", ".")
"""

    # WHEN
    result = subprocess.run(  # nosec B603 - Fixed test script; no shell.
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        cwd=project_root,
        timeout=10,
    )

    # THEN
    assert result.returncode == 0, result.stderr
    assert "INFO:src.game:Game initialised: 3 rows, 4 columns, 2 mines" in result.stderr


@pytest.mark.parametrize("completed_status", ["WON", "LOST"])
def test_game_fe_001_2_s1_new_game_replaces_the_displayed_board(completed_status):
    # GIVEN
    import tkinter as tk

    from src import ui
    from src.__main__ import DEFAULT_COLUMNS, DEFAULT_MINE_COUNT, DEFAULT_ROWS

    defaults = (DEFAULT_ROWS, DEFAULT_COLUMNS, DEFAULT_MINE_COUNT)
    previous = new_game(2, 3, 1)
    previous.status = completed_status
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, previous, defaults)
        outcome = tk.Label(window.board_frame, text=completed_status)
        outcome.grid(row=2, column=0)
        root.update()
        assert outcome.winfo_ismapped()

        # WHEN
        with patch.object(ui, "new_game", wraps=new_game) as request:
            window.new_game_button.invoke()

        # THEN
        request.assert_called_once_with(*defaults)
        assert window.state.board is not previous.board
        assert window.state.status == "IN_PROGRESS"
        assert not outcome.winfo_exists()
        cells = window.board_frame.grid_slaves()
        assert len(cells) == DEFAULT_ROWS * DEFAULT_COLUMNS
        assert all(
            cell.cget("text") == "" and cell.cget("relief") == "raised"
            for cell in cells
        )
        assert root.winfo_ismapped()
    finally:
        root.destroy()
