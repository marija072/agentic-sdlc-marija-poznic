import json
import os
import subprocess  # nosec B404 - Used to exercise native startup in isolation.
import sys
from pathlib import Path
from threading import Thread, get_ident
from time import monotonic
from unittest.mock import Mock, patch

import pytest

from src.game import new_game, reveal_cell, toggle_flag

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


@pytest.fixture
def rectangular_game_parameters(monkeypatch):
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[1], cells[14]]
    )
    return 3, 5, 2


def _display_state(state):
    return Mock(
        wraps=state,
        spec_set=[
            "dimensions",
            "status",
            "visible_adjacent_mine_count",
            "is_mine_visible",
            "is_flag_visible",
            "is_cell_revealed",
        ],
        dimensions=state.dimensions,
        status=state.status,
    )


def test_ui_fe_001_1_s1_renders_each_rectangular_board_coordinate(
    rectangular_game_parameters,
):
    # GIVEN
    import tkinter as tk

    from src.ui import render_initial_board

    rows, columns, mines = rectangular_game_parameters
    state = new_game(rows, columns, mines)
    state = reveal_cell(state, 0, 2)
    state = toggle_flag(state, 2, 4)
    root = tk.Tk()

    try:
        # WHEN
        render_initial_board(root, _display_state(state))
        root.update()

        # THEN
        cells = root.grid_slaves()
        assert len(cells) == rows * columns
        assert all(cell.winfo_ismapped() for cell in cells)
        observed = {
            (cell.grid_info()["row"], cell.grid_info()["column"]): (
                cell.cget("text"),
                cell.cget("relief"),
            )
            for cell in cells
        }
        expected = {
            (row, column): ("", "raised")
            for row in range(rows)
            for column in range(columns)
        }
        expected[0, 2] = ("1", "sunken")
        expected[2, 4] = ("F", "raised")
        assert observed == expected
    finally:
        root.destroy()


def test_game_fe_002_1_s1_renders_the_adjacent_count_on_the_revealed_cell(monkeypatch):
    # GIVEN
    import tkinter as tk

    from src.ui import GameWindow

    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[4]])
    parameters = (3, 3, 1)
    state = reveal_cell(new_game(*parameters), 0, 0)
    root = tk.Tk()

    try:
        # WHEN
        window = GameWindow(root, state, parameters)
        root.update()

        # THEN
        cells = window.board_frame.grid_slaves()
        revealed = window.board_frame.grid_slaves(row=0, column=0)[0]
        assert len(cells) == 9 and all(cell.winfo_ismapped() for cell in cells)
        assert revealed.cget("text") == "1"
        assert revealed.cget("relief") == "sunken"
        assert all(
            cell.cget("text") == "" and cell.cget("relief") == "raised"
            for cell in cells
            if cell is not revealed
        )
    finally:
        root.destroy()


def test_game_fe_002_1_s2_renders_the_complete_cascade_in_one_update(monkeypatch):
    # GIVEN
    import tkinter as tk

    from src import ui

    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[0], cells[3]]
    )
    parameters = (4, 4, 2)
    state = toggle_flag(new_game(*parameters), 0, 3)
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, state, parameters)
        root.update()
        updated = reveal_cell(state, 3, 0)

        # WHEN
        with patch.object(
            ui, "render_initial_board", wraps=ui.render_initial_board
        ) as render:
            window.state = updated
            window._redraw_board()
            root.update()

        # THEN
        render.assert_called_once_with(window.board_frame, updated)
        cells = window.board_frame.grid_slaves()
        assert len(cells) == 16 and all(cell.winfo_ismapped() for cell in cells)
        observed = {
            (cell.grid_info()["row"], cell.grid_info()["column"]): (
                cell.cget("text"),
                cell.cget("relief"),
            )
            for cell in cells
        }
        expected_rows = [
            ("", "raised"),
            ("1", "sunken"),
            ("0", "sunken"),
            ("0", "sunken"),
        ]
        expected_display = {
            (row, column): expected
            for row, expected in enumerate(expected_rows)
            for column in range(4)
        }
        # UI-FE-002.1-S1: The flagged mine shows only a flag alongside hidden
        # cells and the revealed zero counts.
        expected_display[0, 3] = ("F", "raised")
        assert observed == expected_display
    finally:
        root.destroy()


def _click(root, cell, button, *, after_dispatch=None):
    def dispatch():
        try:
            if button == 1:
                cell.event_generate("<Enter>", x=5, y=5, when="now")
            cell.event_generate(f"<ButtonPress-{button}>", x=5, y=5, when="now")
            cell.event_generate(f"<ButtonRelease-{button}>", x=5, y=5, when="now")
            if after_dispatch is not None:
                after_dispatch()
        finally:
            root.quit()

    root.after_idle(dispatch)
    root.mainloop()
    root.update_idletasks()


def _right_click(root, cell):
    _click(root, cell, 3)


@pytest.mark.parametrize("row,column", [(2, 3), (1, 3)], ids=["edge", "interior"])
@pytest.mark.parametrize("button", [1, 3], ids=["reveal", "flag"])
def test_ui_fe_001_1_s2_routes_one_action_and_renders_the_returned_state(
    rectangular_game_parameters, row, column, button
):
    # GIVEN
    import tkinter as tk

    from src import ui

    parameters = rectangular_game_parameters
    original = _display_state(new_game(*parameters))
    action = reveal_cell if button == 1 else toggle_flag
    returned = _display_state(action(new_game(*parameters), row, column))
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, original, parameters)
        root.update()
        target = window.board_frame.grid_slaves(row=row, column=column)[0]

        # WHEN
        with (
            patch.object(ui, "reveal_cell", return_value=returned) as reveal,
            patch.object(ui, "toggle_flag", return_value=returned) as flag,
        ):
            _click(root, target, button)

        # THEN
        expected, unexpected = (reveal, flag) if button == 1 else (flag, reveal)
        expected.assert_called_once_with(original, row, column)
        unexpected.assert_not_called()
        assert window.state is returned
        displayed = window.board_frame.grid_slaves(row=row, column=column)[0]
        assert displayed.winfo_ismapped()
        assert displayed.cget("text") == ("1" if button == 1 else "F")
    finally:
        root.destroy()


def test_ui_story_001_s1_left_then_right_click_preserves_the_first_display_update(
    rectangular_game_parameters,
):
    # GIVEN
    import tkinter as tk

    from src.ui import GameWindow

    parameters = rectangular_game_parameters
    state = new_game(*parameters)
    root = tk.Tk()
    updates = []

    try:
        window = GameWindow(root, state, parameters)
        root.update()

        def observe_update():
            display = {
                (cell.grid_info()["row"], cell.grid_info()["column"]): cell.cget("text")
                for cell in window.board_frame.grid_slaves()
            }
            updates.append(
                (window.board_frame.winfo_toplevel(), window.state.status, display)
            )

        # WHEN
        safe_cell = window.board_frame.grid_slaves(row=0, column=0)[0]
        _click(root, safe_cell, 1, after_dispatch=observe_update)
        mine_cell = window.board_frame.grid_slaves(row=2, column=4)[0]
        _click(root, mine_cell, 3, after_dispatch=observe_update)

        # THEN
        hidden = {(row, column): "" for row in range(3) for column in range(5)}
        after_reveal = {**hidden, (0, 0): "1"}
        after_flag = {**after_reveal, (2, 4): "F"}
        assert updates == [
            (root, "IN_PROGRESS", after_reveal),
            (root, "IN_PROGRESS", after_flag),
        ]
        assert root.winfo_ismapped()
        assert all(cell.winfo_ismapped() for cell in window.board_frame.grid_slaves())
    finally:
        root.destroy()


def _board_display(window):
    return [
        (widget, widget.cget("text"), widget.cget("relief"))
        for widget in window.board_frame.grid_slaves()
    ]


@pytest.mark.parametrize(
    ("initially_flagged", "expected_text"),
    [(False, "F"), (True, "")],
    ids=["place-flag", "remove-flag"],
)
def test_game_fe_003_1_s1_right_click_toggles_the_flag_once(
    monkeypatch, initially_flagged, expected_text
):
    # GIVEN
    import tkinter as tk

    from src import ui

    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[4]])
    parameters = (3, 3, 1)
    state = new_game(*parameters)
    row, column = 1, 2
    if initially_flagged:
        toggle_flag(state, row, column)
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, state, parameters)
        root.update()

        def board_display():
            return {
                (cell.grid_info()["row"], cell.grid_info()["column"]): (
                    cell.cget("text"),
                    cell.cget("relief"),
                    bool(cell.winfo_ismapped()),
                )
                for cell in window.board_frame.grid_slaves()
            }

        before = board_display()
        assert before[row, column] == ("F" if initially_flagged else "", "raised", True)

        # WHEN
        with patch.object(ui, "toggle_flag", wraps=toggle_flag) as toggle:
            cell = window.board_frame.grid_slaves(row=row, column=column)[0]
            _right_click(root, cell)
            toggle.assert_called_once_with(state, row, column)
            after_first = board_display()
            first_status = window.state.status
            state_after_first = window.state

            toggle.reset_mock()
            cell = window.board_frame.grid_slaves(row=row, column=column)[0]
            _right_click(root, cell)

        # THEN
        # GAME-STORY-003-S1: Observe the first change before sending the second click.
        toggle.assert_called_once_with(state_after_first, row, column)
        assert after_first == {**before, (row, column): (expected_text, "raised", True)}
        assert board_display() == before
        assert first_status == window.state.status == "IN_PROGRESS"
    finally:
        root.destroy()


def test_game_fe_003_1_s2_right_click_on_a_revealed_cell_leaves_display_unchanged(
    monkeypatch,
):
    # GIVEN
    import tkinter as tk

    from src import ui

    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[4]])
    parameters = (3, 3, 1)
    state = reveal_cell(new_game(*parameters), 1, 2)
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, state, parameters)
        root.update()
        target = window.board_frame.grid_slaves(row=1, column=2)[0]

        previous_display = _board_display(window)
        previous_windows = root.winfo_children()

        # WHEN
        with (
            patch.object(ui, "toggle_flag", wraps=toggle_flag) as toggle,
            patch.object(root, "report_callback_exception") as report_error,
        ):
            _right_click(root, target)

        # THEN
        toggle.assert_not_called()
        assert _board_display(window) == previous_display
        assert root.winfo_children() == previous_windows
        report_error.assert_not_called()
    finally:
        root.destroy()


def test_ui_fe_001_1_s3_left_click_on_a_revealed_cell_leaves_game_unchanged(
    rectangular_game_parameters,
):
    # GIVEN
    import tkinter as tk

    from src import ui
    from tests.test_game import _snapshot_game_state

    parameters = rectangular_game_parameters
    state = reveal_cell(new_game(*parameters), 0, 2)
    assert state.status == "IN_PROGRESS"
    assert state.is_cell_revealed(0, 2)
    before = _snapshot_game_state(state)
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, state, parameters)
        root.update()
        target = window.board_frame.grid_slaves(row=0, column=2)[0]
        previous_display = _board_display(window)
        previous_windows = root.winfo_children()

        # WHEN
        with (
            patch.object(ui, "reveal_cell", wraps=reveal_cell) as reveal,
            patch.object(ui, "toggle_flag", wraps=toggle_flag) as toggle,
            patch.object(root, "report_callback_exception") as report_error,
        ):
            _click(root, target, 1)

        # THEN
        reveal.assert_not_called()
        toggle.assert_not_called()
        after = _snapshot_game_state(window.state)
        assert after == before == _snapshot_game_state(state)
        assert _board_display(window) == previous_display
        assert root.winfo_children() == previous_windows
        report_error.assert_not_called()
    finally:
        root.destroy()


@pytest.mark.parametrize("outcome", ["WON", "LOST"])
@pytest.mark.parametrize("target_state", ["revealed", "hidden", "flagged"])
@pytest.mark.parametrize("mouse_action", ["left-dispatch", "right-click"])
def test_game_fe_004_1_s1_post_game_board_actions_leave_the_display_unchanged(
    completed_game, outcome, target_state, mouse_action
):
    # GIVEN
    import tkinter as tk

    from src import ui

    state, targets = completed_game
    assert state.status == outcome
    row, column = targets[target_state]
    root = tk.Tk()

    try:
        window = ui.GameWindow(root, state, (3, 3, 2))
        root.update()
        previous_display = _board_display(window)
        previous_windows = root.winfo_children()

        # WHEN
        with (
            patch.object(ui, "toggle_flag", wraps=toggle_flag) as toggle,
            patch("src.game.reveal_cell", wraps=reveal_cell) as reveal,
            patch.object(root, "report_callback_exception") as report_error,
        ):
            if mouse_action == "right-click":
                target = window.board_frame.grid_slaves(row=row, column=column)[0]
                _right_click(root, target)
            else:
                # Exercise the shared filter directly until left-click is wired.
                window._dispatch_board_action(reveal, row, column)

        # THEN
        toggle.assert_not_called()
        reveal.assert_not_called()
        assert _board_display(window) == previous_display
        assert root.winfo_children() == previous_windows
        report_error.assert_not_called()
    finally:
        root.destroy()


def test_game_infra_002_2_s1_cascade_returns_complete_state_before_redraw(monkeypatch):
    # GIVEN
    import tkinter as tk

    from src import ui

    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[0]])
    parameters = (3, 3, 1)
    state = new_game(*parameters)
    root = tk.Tk()
    ui_thread = get_ident()
    events = []
    visible_at_return = []
    render_board = ui.render_initial_board

    try:
        window = ui.GameWindow(root, state, parameters)
        root.update()

        def track_render(parent, updated):
            events.append(("render", get_ident(), id(updated), updated.status))
            render_board(parent, updated)

        def submit_reveal():
            try:
                started = monotonic()
                updated = reveal_cell(window.state, 2, 2)
                returned = monotonic()
                events.append(("return", get_ident(), id(updated), updated.status))
                visible_at_return.append(
                    sum(
                        updated.visible_adjacent_mine_count(row, column) is not None
                        for row in range(3)
                        for column in range(3)
                    )
                )
                window.state = updated
                window._redraw_board()
                root.update_idletasks()
                redraw_ms = (monotonic() - started) * 1000
                print(
                    f"Game Logic: {(returned - started) * 1000:.1f} ms; "
                    f"test callback through redraw: {redraw_ms:.1f} ms"
                )
            finally:
                root.quit()

        # WHEN
        with (
            patch.object(ui, "render_initial_board", side_effect=track_render),
            patch.object(
                Thread, "start", side_effect=AssertionError("Unexpected worker thread")
            ) as start_worker,
        ):
            root.after_idle(submit_reveal)
            root.mainloop()

        # THEN
        assert visible_at_return == [8]
        assert events == [
            ("return", ui_thread, id(window.state), "WON"),
            ("render", ui_thread, id(window.state), "WON"),
        ]
        start_worker.assert_not_called()
    finally:
        root.destroy()


def test_game_fe_002_2_s1_first_loss_render_shows_all_mines_and_game_over(
    hidden_visual_game,
):
    # GIVEN
    import tkinter as tk

    from src.ui import GameWindow

    state = hidden_visual_game
    rows, columns = state.dimensions
    root = tk.Tk()

    try:
        window = GameWindow(root, state, (rows, columns, 2))
        root.update()

        def display():
            cells = [
                widget
                for widget in window.board_frame.grid_slaves()
                if isinstance(widget, tk.Button)
            ]
            assert len(cells) == rows * columns
            assert all(cell.winfo_ismapped() for cell in cells)
            return {
                (cell.grid_info()["row"], cell.grid_info()["column"]): (
                    cell.cget("text"),
                    cell.cget("relief"),
                )
                for cell in cells
            }

        hidden = {
            (row, column): ("", "raised")
            for row in range(rows)
            for column in range(columns)
        }
        assert display() == hidden

        # WHEN the player reveals and flags the approved cells (UI-STORY-002-S1)
        for row, column, button in [(1, 0, 1), (1, 1, 1), (0, 2, 3), (1, 2, 3)]:
            cell = window.board_frame.grid_slaves(row=row, column=column)[0]
            _click(root, cell, button)

        # THEN only the two counts and two flags are displayed
        active = {
            **hidden,
            (1, 0): ("1", "sunken"),
            (1, 1): ("2", "sunken"),
            (0, 2): ("F", "raised"),
            (1, 2): ("F", "raised"),
        }
        assert display() == active
        assert window.state.status == "IN_PROGRESS"

        # WHEN the player reveals the unflagged mine
        mine = window.board_frame.grid_slaves(row=0, column=0)[0]
        _click(root, mine, 1)

        # THEN both mines are exposed, including the flagged one (UI-FE-002.1-S2)
        assert display() == {**active, (0, 0): ("*", "sunken"), (0, 2): ("*", "sunken")}
        messages = [
            widget
            for widget in window.board_frame.winfo_children()
            if isinstance(widget, tk.Label)
        ]
        assert [message.cget("text") for message in messages] == ["Game Over"]
        assert messages[0].winfo_ismapped()
        assert messages[0].winfo_toplevel() is root
    finally:
        root.destroy()


def test_game_fe_002_3_s1_renders_a_win_message_without_exposing_mines(monkeypatch):
    # GIVEN
    import tkinter as tk

    from src.ui import GameWindow

    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[0]])
    parameters = (3, 3, 1)
    state = reveal_cell(new_game(*parameters), 2, 2)
    root = tk.Tk()

    try:
        # WHEN
        window = GameWindow(root, state, parameters)
        root.update()

        # THEN
        messages = [
            widget
            for widget in window.board_frame.winfo_children()
            if isinstance(widget, tk.Label)
        ]
        assert [message.cget("text") for message in messages] == ["You Win!"]
        assert messages[0].winfo_ismapped() and messages[0].winfo_toplevel() is root

        # GAME-STORY-002-S2: All eight counts are visible on the winning layout.
        cells = [
            [
                window.board_frame.grid_slaves(row=row, column=column)[0]
                for column in range(3)
            ]
            for row in range(3)
        ]
        assert all(cell.winfo_ismapped() for row in cells for cell in row)
        assert [[cell.cget("text") for cell in row] for row in cells] == [
            ["", "1", "0"],
            ["1", "1", "0"],
            ["0", "0", "0"],
        ]
        assert cells[0][0].cget("relief") == "raised"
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


def _run_native_startup(*, observe_board=False, restart_from=""):
    project_root = Path(__file__).resolve().parents[1]
    script = """
import json
import os
import runpy
import socket
import sys
import time
import tkinter as tk
from unittest.mock import patch

def deny_ip_sockets(event, args):
    if event == "socket.__new__" and args[1] in {socket.AF_INET, socket.AF_INET6}:
        raise RuntimeError("IP networking is unavailable")

sys.addaudithook(deny_ip_sockets)

from src import ui

started_at = float(sys.argv[1])
observe_board = sys.argv[2] == "True"
restart_from = sys.argv[3]
wait_for_board = observe_board or bool(restart_from)
startup_pid = os.getpid()
create_root = tk.Tk
create_game_window = ui.GameWindow
windows = []
mapped = []
game_windows = []

def open_game_window(*args, **kwargs):
    game_window = create_game_window(*args, **kwargs)
    game_windows.append(game_window)
    return game_window

def observe_and_close(root):
    try:
        if restart_from:
            game_window = game_windows[0]
            previous = game_window.state
            previous.status = restart_from
            game_window.new_game_button.invoke()
            print(json.dumps({
                "same_process": os.getpid() == startup_pid,
                "same_window": (
                    game_window.board_frame.winfo_toplevel() is root
                    and bool(root.winfo_ismapped())
                ),
                "new_session": (
                    game_window.state is not previous
                    and game_window.state.status == "IN_PROGRESS"
                ),
            }))
        elif observe_board:
            elapsed = time.monotonic() - started_at
            game_window = game_windows[0]
            cells = game_window.board_frame.grid_slaves()
            button = game_window.new_game_button
            print(json.dumps({
                "elapsed": elapsed,
                "coordinates": [
                    [cell.grid_info()["row"], cell.grid_info()["column"]]
                    for cell in cells if cell.winfo_ismapped()
                ],
                "cells_hidden": all(
                    cell.cget("text") == "" and cell.cget("relief") == "raised"
                    for cell in cells
                ),
                "status": game_window.state.status,
                "new_game_visible": (
                    button.winfo_ismapped() and button.cget("text") == "New Game"
                ),
            }))
    finally:
        root.tk.call(root.protocol("WM_DELETE_WINDOW"))

def open_window(*args, **kwargs):
    root = create_root(*args, **kwargs)
    windows.append(root)
    observation_scheduled = False

    def on_map(event):
        nonlocal observation_scheduled
        if event.widget is root:
            mapped.append(root)
            if not wait_for_board:
                root.after_idle(observe_and_close, root)

        if not wait_for_board or observation_scheduled or not game_windows:
            return

        game_window = game_windows[0]
        if game_window.new_game_button.winfo_ismapped() and all(
            cell.winfo_ismapped() for cell in game_window.board_frame.grid_slaves()
        ):
            observation_scheduled = True
            root.after_idle(observe_and_close, root)

    root.bind("<Map>", on_map)
    return root

with (
    patch.object(tk, "Tk", side_effect=open_window),
    patch.object(ui, "GameWindow", side_effect=open_game_window),
):
    runpy.run_module("src", run_name="__main__")

assert len(windows) == 1 and mapped == windows
assert not windows[0].tk.call("info", "commands", ".")
"""

    return subprocess.run(  # nosec B603 - Fixed test script; no shell.
        [
            sys.executable,
            "-c",
            script,
            str(monotonic()),
            str(observe_board),
            restart_from,
        ],
        capture_output=True,
        text=True,
        cwd=project_root,
        timeout=10,
    )


def test_game_infra_001_1_s1_native_window_opens_and_closes_cleanly():
    # GIVEN a local Tkinter display

    # WHEN
    result = _run_native_startup()

    # THEN
    assert result.returncode == 0, result.stderr
    assert "INFO:src.game:Game initialised: 3 rows, 4 columns, 2 mines" in result.stderr


def test_game_story_001_s1_native_startup_displays_the_board_within_two_seconds():
    # GIVEN
    from src.__main__ import DEFAULT_COLUMNS, DEFAULT_ROWS

    expected = {
        (row, column)
        for row in range(DEFAULT_ROWS)
        for column in range(DEFAULT_COLUMNS)
    }

    # WHEN
    result = _run_native_startup(observe_board=True)

    # THEN
    assert result.returncode == 0, result.stderr
    observed = json.loads(result.stdout.splitlines()[-1])
    assert 0 <= observed["elapsed"] <= 2, observed["elapsed"]
    assert len(observed["coordinates"]) == len(expected)
    assert {tuple(position) for position in observed["coordinates"]} == expected
    assert observed["cells_hidden"]
    assert observed["status"] == "IN_PROGRESS"
    assert observed["new_game_visible"]


@pytest.mark.parametrize("completed_status", ["WON", "LOST"])
def test_game_story_001_s2_native_new_game_keeps_the_application_running(
    completed_status,
):
    # GIVEN a native session with the completed outcome seeded as a fixture
    # WHEN the player selects New Game in that running session
    result = _run_native_startup(restart_from=completed_status)

    # THEN
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout.splitlines()[-1]) == {
        "same_process": True,
        "same_window": True,
        "new_session": True,
    }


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
