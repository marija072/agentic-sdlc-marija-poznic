import json
import logging
import os
import subprocess  # nosec B404 - Used for process isolation in tests.
import sys
from contextlib import ExitStack
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import pytest

from src import game
from src.board import Board
from src.game import new_game


def test_game_be_001_1_s1_new_game_returns_an_initialised_board_in_progress(
    monkeypatch,
):
    # GIVEN
    default_rows, default_columns, default_mine_count = 3, 4, 2
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, count: [cells[0], cells[6]]
    )
    game_logic = (
        import_module("src.game") if find_spec("src.game") is not None else None
    )
    new_game = getattr(game_logic, "new_game", None)

    # WHEN
    with patch.object(Board, "__init__", autospec=True, side_effect=Board.__init__) as (
        create_board
    ):
        initial_state = (
            new_game(default_rows, default_columns, default_mine_count)
            if callable(new_game)
            else None
        )

    # THEN
    assert initial_state is not None, "Game Logic does not return an initial game state"
    create_board.assert_called_once()
    board = initial_state.board
    assert board is create_board.call_args.args[0]
    assert initial_state.status == "IN_PROGRESS"
    assert len(board.grid) == default_rows
    assert all(len(row) == default_columns for row in board.grid)
    assert sum(cell.is_mine for row in board.grid for cell in row) == default_mine_count
    assert all(cell.state == "hidden" for row in board.grid for cell in row)
    assert [[cell.adjacent_mine_count for cell in row] for row in board.grid] == [
        [None, 2, 1, 1],
        [1, 2, None, 1],
        [0, 1, 1, 1],
    ]


def test_game_infra_001_2_s1_new_game_keeps_state_and_configuration_in_memory(
    monkeypatch, tmp_path
):
    # GIVEN
    monkeypatch.chdir(tmp_path)
    rows, columns, mine_count = 3, 4, 2

    # WHEN
    with patch("sqlite3.connect") as connect:
        state = new_game(rows, columns, mine_count)

    # THEN
    assert state.status == "IN_PROGRESS"
    assert (state.board.rows, state.board.columns) == (rows, columns)
    assert sum(cell.is_mine for row in state.board.grid for cell in row) == mine_count
    connect.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_game_infra_001_2_s2_game_state_is_not_restored_after_process_exit(tmp_path):
    # GIVEN
    project_root = Path(__file__).resolve().parents[1]
    env = {**os.environ, "PYTHONPATH": str(project_root)}
    script = """
import contextlib
import io
import json
import sys

from src.game import new_game

with contextlib.redirect_stdout(io.StringIO()):
    state = new_game(2, 3, 1)

if sys.argv[1] == "first":
    state.board.mark_revealed(0, 0)
    state.board.mark_flagged(0, 1)
    state.status = "LOST"

print(json.dumps({
    "status": state.status,
    "cells": [cell.state for row in state.board.grid for cell in row],
}))
"""

    def run_session(session):
        result = subprocess.run(  # nosec B603 - Fixed script and arguments; no shell.
            [sys.executable, "-c", script, session],
            capture_output=True,
            text=True,
            check=True,
            cwd=tmp_path,
            env=env,
        )
        return json.loads(result.stdout)

    previous = run_session("first")

    # WHEN
    fresh = run_session("second")

    # THEN
    assert previous["status"] == "LOST"
    assert previous["cells"][:2] == ["revealed", "flagged"]
    assert fresh == {"status": "IN_PROGRESS", "cells": ["hidden"] * 6}


def test_game_infra_001_4_s1_reports_successful_initialisation(caplog, capsys):
    # GIVEN
    logger = logging.getLogger("src.game")
    caplog.set_level(logging.INFO, logger=logger.name)
    console = logging.StreamHandler()
    logger.addHandler(console)

    # WHEN
    try:
        new_game(3, 4, 2)
    finally:
        logger.removeHandler(console)

    # THEN
    assert "Game initialised: 3 rows, 4 columns, 2 mines" in capsys.readouterr().err


def test_game_infra_001_4_s2_unexpected_initialisation_error_produces_traceback():
    # GIVEN
    project_root = Path(__file__).resolve().parents[1]
    script = """
from unittest.mock import patch

from src.game import new_game

error = RuntimeError("Simulated initialisation error")
with patch("src.game.Board", side_effect=error):
    new_game(3, 4, 2)
"""

    # WHEN
    result = subprocess.run(  # nosec B603 - Fixed test script; no shell.
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        cwd=project_root,
    )

    # THEN
    assert result.returncode != 0
    assert "Traceback (most recent call last):" in result.stderr
    assert "RuntimeError: Simulated initialisation error" in result.stderr


def test_game_be_001_1_s2_initialises_without_a_display_or_tkinter():
    # GIVEN
    project_root = Path(__file__).resolve().parents[1]
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"DISPLAY", "WAYLAND_DISPLAY"}
    }
    script = """
import sys

from pytest import MonkeyPatch

tkinter_imports = []

def record_import(event, args):
    if event == "import" and args[0].split(".")[0] in {"tkinter", "_tkinter"}:
        tkinter_imports.append(args[0])

sys.addaudithook(record_import)

from tests.test_game import (
    test_game_be_001_1_s1_new_game_returns_an_initialised_board_in_progress,
)

with MonkeyPatch.context() as monkeypatch:
    test_game_be_001_1_s1_new_game_returns_an_initialised_board_in_progress(monkeypatch)

assert not tkinter_imports, tkinter_imports
"""

    # WHEN
    result = subprocess.run(  # nosec B603 - Fixed test script; no shell.
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        cwd=project_root,
        env=env,
    )

    # THEN
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("completed_status", ["WON", "LOST"])
def test_game_be_001_2_s1_new_game_replaces_a_completed_game(completed_status):
    # GIVEN
    parameters = (3, 4, 2)
    current = new_game(*parameters)
    current.status = completed_status
    previous_board = current.board
    previous_board.mark_revealed(0, 0)
    previous_board.mark_flagged(0, 1)

    # WHEN
    current = new_game(*parameters)

    # THEN
    assert current.board is not previous_board
    assert current.status == "IN_PROGRESS"
    assert all(cell.state == "hidden" for row in current.board.grid for cell in row)


@pytest.fixture
def game_with_centre_mine(monkeypatch):
    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[4]])
    return new_game(3, 3, 1)


def _snapshot_game_state(state):
    return (
        state.status,
        state.dimensions,
        tuple(
            tuple((cell.is_mine, cell.adjacent_mine_count, cell.state) for cell in row)
            for row in state.board.grid
        ),
    )


def test_game_be_002_1_s1_reveals_only_the_safe_cell_with_a_nonzero_count(
    game_with_centre_mine,
):
    # GIVEN
    state = game_with_centre_mine

    # WHEN
    updated = game.reveal_cell(state, 0, 0)

    # THEN
    assert updated.board.get_cell(0, 0).adjacent_mine_count == 1
    assert [[cell.state for cell in row] for row in updated.board.grid] == [
        ["revealed", "hidden", "hidden"],
        ["hidden", "hidden", "hidden"],
        ["hidden", "hidden", "hidden"],
    ]
    assert updated.status == "IN_PROGRESS"


def test_game_be_002_1_s2_revealing_an_already_revealed_cell_leaves_state_unchanged(
    game_with_centre_mine,
):
    # GIVEN
    state = game_with_centre_mine
    state.board.mark_revealed(0, 0)
    before = _snapshot_game_state(state)

    # WHEN
    updated = game.reveal_cell(state, 0, 0)

    # THEN
    assert _snapshot_game_state(updated) == before == _snapshot_game_state(state)


def test_game_be_002_1_s3_revealing_a_flagged_cell_leaves_state_unchanged(
    game_with_centre_mine,
):
    # GIVEN
    state = game_with_centre_mine
    state.board.mark_flagged(1, 0)
    before = _snapshot_game_state(state)

    # WHEN
    updated = game.reveal_cell(state, 1, 0)

    # THEN
    assert updated.board.get_cell(1, 0).state == "flagged"
    assert _snapshot_game_state(updated) == before == _snapshot_game_state(state)

    # WHEN the flag is removed from that same cell (GAME-STORY-003-S3)
    unflagged = game.toggle_flag(updated, 1, 0)

    # THEN removing the flag does not reveal the cell
    assert unflagged.board.get_cell(1, 0).state == "hidden"
    assert unflagged.visible_adjacent_mine_count(1, 0) is None

    # WHEN the cell is revealed again
    revealed = game.reveal_cell(unflagged, 1, 0)

    # THEN the cell is revealed and its count is available to the UI
    assert revealed.board.get_cell(1, 0).state == "revealed"
    assert revealed.visible_adjacent_mine_count(1, 0) == 1


@pytest.fixture
def game_with_corner_mine(monkeypatch):
    monkeypatch.setattr("src.board.random.sample", lambda cells, _count: [cells[0]])
    return new_game(3, 3, 1)


def test_game_be_002_2_s1_cascade_reveals_all_safe_cells_in_one_update(
    game_with_corner_mine,
):
    # GIVEN
    state = game_with_corner_mine
    coordinates = {(row, column) for row in range(3) for column in range(3)}
    mine = (0, 0)

    # WHEN
    updated = game.reveal_cell(state, 2, 2)

    # THEN
    states = {
        position: updated.board.get_cell(*position).state for position in coordinates
    }
    assert {
        position for position, status in states.items() if status == "revealed"
    } == (coordinates - {mine})
    assert {position for position, status in states.items() if status == "hidden"} == {
        mine
    }


def test_game_be_002_2_s2_cascade_leaves_flagged_cell_unrevealed(game_with_corner_mine):
    # GIVEN
    state = game_with_corner_mine
    state.board.mark_flagged(0, 2)

    # WHEN
    updated = game.reveal_cell(state, 2, 2)

    # THEN
    assert [[cell.state for cell in row] for row in updated.board.grid] == [
        ["hidden", "revealed", "flagged"],
        ["revealed", "revealed", "revealed"],
        ["revealed", "revealed", "revealed"],
    ]
    assert updated.status == "IN_PROGRESS"


def test_game_be_002_2_s3_cascade_stops_at_numbered_boundary_cells(monkeypatch):
    # GIVEN
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[0], cells[3]]
    )
    state = new_game(4, 4, 2)

    # WHEN
    updated = game.reveal_cell(state, 3, 0)

    # THEN
    assert [[cell.state for cell in row] for row in updated.board.grid] == [
        ["hidden"] * 4,  # Both mines and the two safe cells beyond the boundary.
        ["revealed"] * 4,  # Numbered boundary.
        ["revealed"] * 4,
        ["revealed"] * 4,
    ]
    assert updated.status == "IN_PROGRESS"


def test_game_be_002_3_s1_revealing_a_mine_exposes_all_mines_and_sets_lost(
    game_with_two_mines,
):
    # GIVEN
    state = game_with_two_mines
    state.board.mark_revealed(0, 0)
    state.board.mark_flagged(0, 1)

    # WHEN
    updated = game.reveal_cell(state, 1, 1)

    # THEN
    assert updated.status == "LOST"
    assert [[cell.state for cell in row] for row in updated.board.grid] == [
        ["revealed", "flagged", "hidden"],
        ["hidden", "revealed", "hidden"],
        ["hidden", "hidden", "revealed"],
    ]


def test_game_be_002_3_s2_revealing_the_last_safe_cell_wins_without_flags(
    game_with_centre_mine,
):
    # GIVEN
    state = game_with_centre_mine
    first_seven = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]

    # WHEN
    intermediate_statuses = []
    for row, column in first_seven:
        state = game.reveal_cell(state, row, column)
        intermediate_statuses.append(state.status)
    updated = game.reveal_cell(state, 2, 2)

    # THEN
    # GAME-STORY-002-S5: Only the eighth reveal wins the unflagged game.
    assert intermediate_statuses == ["IN_PROGRESS"] * 7
    assert updated.status == "WON"
    assert updated.board.get_cell(2, 2).adjacent_mine_count == 1
    assert [[cell.state for cell in row] for row in updated.board.grid] == [
        ["revealed", "revealed", "revealed"],
        ["revealed", "hidden", "revealed"],
        ["revealed", "revealed", "revealed"],
    ]


def test_game_be_002_3_s3_winning_cascade_returns_won_in_the_same_update(
    game_with_corner_mine,
):
    # GIVEN
    state = game_with_corner_mine
    intermediate_statuses = []
    mark_revealed = state.board.mark_revealed

    def track_reveal(row, column):
        mark_revealed(row, column)
        intermediate_statuses.append(state.status)

    # WHEN
    with patch.object(state.board, "mark_revealed", side_effect=track_reveal):
        updated = game.reveal_cell(state, 2, 2)

    # THEN
    assert intermediate_statuses == ["IN_PROGRESS"] * 8
    assert all(
        cell.is_mine or cell.state == "revealed"
        for row in updated.board.grid
        for cell in row
    )
    assert updated.status == "WON"


@pytest.mark.parametrize(
    ("initial_state", "expected_state", "board_method"),
    [
        ("hidden", "flagged", "mark_flagged"),
        ("flagged", "hidden", "clear_flag"),
    ],
)
def test_game_be_003_1_s1_toggles_only_the_addressed_unrevealed_cell(
    game_with_centre_mine, initial_state, expected_state, board_method
):
    # GIVEN
    state = game_with_centre_mine
    row, column = 1, 0
    if initial_state == "flagged":
        state.board.mark_flagged(row, column)
    _, dimensions, cells = _snapshot_game_state(state)
    expected_cells = [list(cell_row) for cell_row in cells]
    is_mine, count, _ = expected_cells[row][column]
    expected_cells[row][column] = (is_mine, count, expected_state)
    update_cell = getattr(state.board, board_method)

    # WHEN
    with patch.object(state.board, board_method, wraps=update_cell) as update:
        updated = game.toggle_flag(state, row, column)

    # THEN
    update.assert_called_once_with(row, column)
    assert _snapshot_game_state(updated) == (
        "IN_PROGRESS",
        dimensions,
        tuple(tuple(cell_row) for cell_row in expected_cells),
    )


def test_game_be_003_1_s2_toggling_a_revealed_cell_does_not_mutate_the_board(
    game_with_centre_mine,
):
    # GIVEN
    state = game_with_centre_mine
    board = state.board
    board.mark_revealed(1, 0)
    before = _snapshot_game_state(state)

    # WHEN
    with (
        patch.object(board, "mark_flagged", wraps=board.mark_flagged) as mark_flagged,
        patch.object(board, "clear_flag", wraps=board.clear_flag) as clear_flag,
        patch.object(
            board, "mark_revealed", wraps=board.mark_revealed
        ) as mark_revealed,
    ):
        updated = game.toggle_flag(state, 1, 0)

    # THEN
    assert _snapshot_game_state(updated) == before == _snapshot_game_state(state)
    mark_flagged.assert_not_called()
    clear_flag.assert_not_called()
    mark_revealed.assert_not_called()


@pytest.mark.parametrize("outcome", ["WON", "LOST"])
@pytest.mark.parametrize("target_state", ["revealed", "hidden", "flagged"])
@pytest.mark.parametrize("action_name", ["reveal_cell", "toggle_flag"])
def test_game_be_004_1_s1_rejects_post_game_actions_before_accessing_the_board(
    completed_game, outcome, target_state, action_name
):
    # GIVEN
    state, targets = completed_game
    board = state.board
    target = targets[target_state]
    cell = board.get_cell(*target)
    assert state.status == outcome
    assert cell.state == target_state
    assert cell.is_mine == (outcome == "WON" and target_state != "revealed")
    before = _snapshot_game_state(state)

    # WHEN
    with ExitStack() as stack:
        board_methods = [
            stack.enter_context(patch.object(board, name, wraps=getattr(board, name)))
            for name in (
                "get_cell",
                "mark_revealed",
                "mark_flagged",
                "clear_flag",
                "calculate_adjacent_counts",
            )
        ]
        updated = getattr(game, action_name)(state, *target)

    # THEN
    for method in board_methods:
        method.assert_not_called()
    assert _snapshot_game_state(updated) == before == _snapshot_game_state(state)


def test_ui_be_001_1_s1_consecutive_actions_preserve_reveal_and_flag_state(monkeypatch):
    # GIVEN
    rows, columns = 3, 5
    mines = [(0, 1), (2, 4)]
    monkeypatch.setattr(
        "src.board.random.sample",
        lambda cells, _count: [cells[row * columns + column] for row, column in mines],
    )
    state = new_game(rows, columns, len(mines))

    # WHEN
    first = game.reveal_cell(state, 0, 0)
    first_count = first.visible_adjacent_mine_count(0, 0)
    first_status = first.status
    second = game.toggle_flag(first, 2, 4)

    # THEN
    assert first_count == second.visible_adjacent_mine_count(0, 0) == 1
    assert first_status == second.status == "IN_PROGRESS"
    positions = {(row, column) for row in range(rows) for column in range(columns)}
    revealed = {coord for coord in positions if second.is_cell_revealed(*coord)}
    flagged = {coord for coord in positions if second.is_flag_visible(*coord)}
    assert revealed == {(0, 0)}
    assert flagged == {(2, 4)}


def test_ui_be_002_1_s1_loss_exposes_flagged_mine_but_not_flagged_safe_cell(
    mixed_visual_game,
):
    # GIVEN
    state = mixed_visual_game
    rows, columns = state.dimensions
    earlier_counts = {(1, 0): 1, (1, 1): 2}

    # WHEN
    lost = game.reveal_cell(state, 0, 0)

    # THEN
    assert lost.status == "LOST"
    visible_mines = {
        (row, column)
        for row in range(rows)
        for column in range(columns)
        if lost.is_mine_visible(row, column)
    }
    assert visible_mines == {(0, 0), (0, 2)}
    assert lost.is_flag_visible(1, 2)
    assert not lost.is_cell_revealed(1, 2)
    for position, count in earlier_counts.items():
        assert lost.is_cell_revealed(*position)
        assert lost.visible_adjacent_mine_count(*position) == count
        assert not lost.is_flag_visible(*position)


def test_game_story_006_s1_new_game_has_zero_flags_and_count_is_read_only():
    # GIVEN
    state = new_game(3, 4, 2)

    # WHEN
    count = state.flag_count

    # THEN
    assert count == 0
    with pytest.raises(AttributeError):
        state.flag_count = 1


def test_game_story_006_s2_flag_count_tracks_placement_and_removal(game_with_two_mines):
    # GIVEN
    state = game_with_two_mines
    mine = (1, 1)
    safe = (0, 0)
    assert state.status == "IN_PROGRESS"
    assert state.flag_count == 0
    assert state.board.get_cell(*mine).is_mine
    assert not state.board.get_cell(*safe).is_mine
    assert state.board.get_cell(*mine).state == "hidden"
    assert state.board.get_cell(*safe).state == "hidden"

    # WHEN
    state = game.toggle_flag(state, *mine)
    after_first_flag = state.flag_count
    state = game.toggle_flag(state, *safe)
    after_second_flag = state.flag_count
    state = game.toggle_flag(state, *mine)
    after_removal = state.flag_count

    # THEN
    assert (after_first_flag, after_second_flag, after_removal) == (1, 2, 1)


def test_game_story_007_s1_initial_remaining_safe_cell_count_is_read_only(monkeypatch):
    # GIVEN
    rows, columns, mine_count = 3, 4, 2
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[0], cells[6]]
    )
    state = new_game(rows, columns, mine_count)
    before = _snapshot_game_state(state)

    # WHEN
    count = state.remaining_safe_cells

    # THEN
    assert count == rows * columns - mine_count
    assert _snapshot_game_state(state) == before
    with pytest.raises(AttributeError):
        state.remaining_safe_cells = 0


def test_game_story_007_s2_remaining_count_follows_safe_reveals(game_with_corner_mine):
    # GIVEN
    state = game_with_corner_mine
    flagged_safe_cell = (0, 2)
    initial_count = state.remaining_safe_cells
    state = game.toggle_flag(state, *flagged_safe_cell)
    after_flag = state.remaining_safe_cells

    # WHEN
    state = game.reveal_cell(state, 0, 1)
    after_single_reveal = state.remaining_safe_cells
    state = game.reveal_cell(state, 2, 2)
    after_cascade = state.remaining_safe_cells
    flag_survived_cascade = state.is_flag_visible(*flagged_safe_cell)
    state = game.toggle_flag(state, *flagged_safe_cell)
    after_unflagging = state.remaining_safe_cells
    state = game.reveal_cell(state, *flagged_safe_cell)

    # THEN
    assert initial_count == after_flag == 8
    assert after_single_reveal == 7
    assert after_cascade == after_unflagging == 1
    assert flag_survived_cascade
    assert state.remaining_safe_cells == 0
    assert state.status == "WON"
