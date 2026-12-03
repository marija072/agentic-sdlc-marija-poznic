from unittest.mock import patch

import pytest

from src.board import Board


def test_board_infra_001_2_s1_board_state_held_in_memory_no_disk_or_db_access():
    # GIVEN
    # A 3×3 board with 2 mines. No database or persistent file storage exists
    # for board data. All file-opening and database mechanisms are intercepted.

    # WHEN
    with (
        patch("builtins.open") as mock_builtin_open,
        patch("io.open") as mock_io_open,
        patch("os.open") as mock_os_open,
        patch("sqlite3.connect") as mock_db,
    ):

        board = Board(3, 3, 2)

        # THEN — no board data written to disk
        mock_builtin_open.assert_not_called()
        mock_io_open.assert_not_called()
        mock_os_open.assert_not_called()

        # THEN — no database connection opened
        mock_db.assert_not_called()

    # THEN — all cell states, mine positions and adjacent counts accessible in memory
    cells = [cell for row in board.grid for cell in row]

    # All 9 cells start in the hidden state
    assert all(cell.state == "hidden" for cell in cells)

    # Exactly 2 mines, accessible by position through the grid
    assert sum(cell.is_mine for cell in cells) == 2

    # All safe cells have an integer adjacent mine count
    safe_cells = [c for c in cells if not c.is_mine]
    assert all(isinstance(c.adjacent_mine_count, int) for c in safe_cells)


def test_board_be_001_2_s4_mine_cell_distinguishable_from_zero_count_safe_cell(
    monkeypatch,
):
    # GIVEN
    # 3×3 board with a single mine at (0,0). Safe cell at (2,2) has count 0.
    def fixed_sample(population, k):
        return [list(population)[0]]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)

    # WHEN
    board = Board(3, 3, 1)

    # THEN
    mine_cell = board.grid[0][0]
    safe_cell = board.grid[2][2]

    assert mine_cell.is_mine is True
    assert safe_cell.is_mine is False
    assert mine_cell.adjacent_mine_count is None
    assert safe_cell.adjacent_mine_count == 0
    assert mine_cell.adjacent_mine_count != safe_cell.adjacent_mine_count


def test_board_be_001_2_s3_corner_and_edge_cells_report_correct_adjacent_counts(
    monkeypatch,
):
    # GIVEN
    # 3×3 board with a single mine at (0,0).
    def fixed_sample(population, k):
        grid_flat = list(population)
        return [grid_flat[0]]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)

    # WHEN
    board = Board(3, 3, 1)

    # THEN
    assert board.grid[0][1].adjacent_mine_count == 1  # edge
    assert board.grid[1][0].adjacent_mine_count == 1  # edge
    assert board.grid[1][1].adjacent_mine_count == 1  # inner
    assert board.grid[2][2].adjacent_mine_count == 0  # far corner


def test_board_be_001_2_s2_isolated_safe_cell_reports_zero_adjacent_count(
    monkeypatch,
):
    # GIVEN
    # 5×5 board with mines at (3,3), (3,4), (4,3), (4,4).
    # The safe cell at (0,0) has no mine neighbours.
    def fixed_sample(population, k):
        grid_flat = list(population)
        return [
            grid_flat[3 * 5 + 3],
            grid_flat[3 * 5 + 4],
            grid_flat[4 * 5 + 3],
            grid_flat[4 * 5 + 4],
        ]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)

    # WHEN
    board = Board(5, 5, 4)

    # THEN
    expected_counts = {
        (0, 0): 0,
        (2, 2): 1,
        (2, 3): 2,
        (2, 4): 2,
        (3, 2): 2,
    }

    for (row, col), expected in expected_counts.items():
        assert board.grid[row][col].adjacent_mine_count == expected

    mine_positions = [(3, 3), (3, 4), (4, 3), (4, 4)]

    for row, col in mine_positions:
        assert board.grid[row][col].adjacent_mine_count is None


def test_board_be_001_2_s1_fully_enclosed_safe_cell_reports_correct_adjacent_count(
    monkeypatch,
):
    # GIVEN
    # A 3×3 board with mines fixed at (0,0), (0,2) and (2,1).
    # random.sample is patched to place mines at those exact positions.
    # The safe cell at (1,1) is adjacent to all three mines.
    def fixed_sample(population, k):
        grid_flat = list(population)
        # grid_flat index = row * columns + col, columns = 3
        return [grid_flat[0 * 3 + 0], grid_flat[0 * 3 + 2], grid_flat[2 * 3 + 1]]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)

    # WHEN
    board = Board(3, 3, 3)

    # THEN
    expected_counts = {
        (0, 1): 2,
        (1, 0): 2,
        (1, 1): 3,
        (1, 2): 2,
        (2, 0): 1,
        (2, 2): 1,
    }

    for (row, col), expected in expected_counts.items():
        assert board.grid[row][col].adjacent_mine_count == expected

    mine_positions = [(0, 0), (0, 2), (2, 1)]

    for row, col in mine_positions:
        assert board.grid[row][col].adjacent_mine_count is None


def test_board_be_001_1_s1_board_created_with_correct_dimensions_and_mine_count():
    # GIVEN
    rows = 3
    columns = 4
    mine_count = 2

    # WHEN
    board = Board(rows, columns, mine_count)

    # THEN
    assert len(board.grid) == rows
    assert all(len(row) == columns for row in board.grid)

    cells = [cell for row in board.grid for cell in row]

    assert sum(cell.is_mine for cell in cells) == mine_count
    assert sum(not cell.is_mine for cell in cells) == rows * columns - mine_count
    assert all(cell.state == "hidden" for cell in cells)

    # BOARD-BE-001.1-S2: Distinctness is structurally guaranteed — random.sample
    # selects without replacement from a flat list of unique Cell objects, each
    # occupying exactly one (row, col) position in the grid. The mine count
    # assertion above also satisfies S2's exact-count requirement. No separate
    # test is added because no meaningful RED state can be constructed without
    # violating Python's list semantics.


def test_board_infra_001_3_s1_successful_board_creation_prints_diagnostic(
    capsys,
):
    # GIVEN
    # A board is created successfully.

    # WHEN
    board = Board(3, 3, 2)

    # THEN
    captured = capsys.readouterr()

    assert "Board created successfully" in captured.out
    assert board is not None


def test_board_infra_001_3_s2_internal_error_propagates_to_caller(
    monkeypatch,
):
    # GIVEN
    # An internal programming error is introduced in Board Management.
    def raise_internal_error(self):
        raise RuntimeError("Simulated internal programming error")

    monkeypatch.setattr(
        Board,
        "calculate_adjacent_counts",
        raise_internal_error,
    )

    # WHEN / THEN
    # The exception must propagate to the caller without being suppressed.
    with pytest.raises(
        RuntimeError,
        match="Simulated internal programming error",
    ):
        Board(3, 3, 2)


def test_board_be_002_1_s4_all_cells_on_new_board_are_hidden():
    # GIVEN
    board = Board(3, 3, 1)

    # WHEN
    states = [board.get_cell(row, col).state for row in range(3) for col in range(3)]

    # THEN
    assert states == ["hidden"] * 9


def test_board_be_002_1_s1_mark_revealed_changes_only_the_target_cell():
    # GIVEN
    board = Board(3, 3, 1)
    before = {
        (row, col): board.get_cell(row, col).state
        for row in range(3)
        for col in range(3)
    }
    assert before[(0, 0)] == "hidden"

    # WHEN
    board.mark_revealed(0, 0)

    # THEN
    assert board.get_cell(0, 0).state == "revealed"
    for (row, col), state in before.items():
        if (row, col) != (0, 0):
            assert board.get_cell(row, col).state == state


def test_board_be_002_1_s2_mark_flagged_changes_only_the_target_cell():
    # GIVEN
    board = Board(3, 3, 1)
    before = {
        (row, col): board.get_cell(row, col).state
        for row in range(3)
        for col in range(3)
    }
    assert before[(1, 2)] == "hidden"

    # WHEN
    board.mark_flagged(1, 2)

    # THEN
    assert board.get_cell(1, 2).state == "flagged"
    for (row, col), state in before.items():
        if (row, col) != (1, 2):
            assert board.get_cell(row, col).state == state


def test_board_be_002_1_s3_clear_flag_changes_only_the_target_cell():
    # GIVEN
    board = Board(3, 3, 1)
    board.mark_flagged(1, 2)
    board.mark_flagged(0, 1)
    board.mark_revealed(2, 0)
    before = {
        (row, col): board.get_cell(row, col).state
        for row in range(3)
        for col in range(3)
    }
    assert before[(1, 2)] == "flagged"

    # WHEN
    board.clear_flag(1, 2)

    # THEN
    assert board.get_cell(1, 2).state == "hidden"
    for (row, col), state in before.items():
        if (row, col) != (1, 2):
            assert board.get_cell(row, col).state == state


def test_board_be_002_1_s5_cell_states_are_mutually_exclusive():
    # GIVEN
    board = Board(3, 3, 1)
    board.mark_revealed(0, 0)
    board.mark_flagged(0, 1)

    # WHEN
    revealed, flagged, hidden = (board.get_cell(0, col).state for col in range(3))

    # THEN
    assert (revealed, flagged, hidden) == ("revealed", "flagged", "hidden")


def test_board_be_003_1_s1_valid_boundary_coordinates_work(monkeypatch):
    # GIVEN
    monkeypatch.setattr(
        "src.board.random.sample",
        lambda cells, _count: [cells[0], cells[8], cells[14]],
    )
    expected_counts = (
        (None, 1, 1, 1, 1),
        (1, 1, 1, None, 2),
        (0, 0, 1, 2, None),
    )

    coordinates = [
        (0, 0),
        (0, 4),
        (2, 0),
        (2, 4),
        (0, 2),
        (2, 2),
        (1, 0),
        (1, 4),
        (1, 3),
    ]

    updates = [
        ("mark_revealed", "hidden", "revealed"),
        ("mark_flagged", "hidden", "flagged"),
        ("clear_flag", "flagged", "hidden"),
    ]

    def snapshot(board):
        return {
            (row, col): (cell.is_mine, cell.adjacent_mine_count, cell.state)
            for row, cells in enumerate(board.grid)
            for col, cell in enumerate(cells)
        }

    for row, col in coordinates:
        for operation, initial_state, requested_state in updates:
            # GIVEN
            board = Board(3, 5, 3)
            board.grid[row][col].state = initial_state
            before = snapshot(board)
            count = expected_counts[row][col]

            # WHEN
            cell = board.get_cell(row, col)
            read = (cell.is_mine, cell.adjacent_mine_count, cell.state)
            getattr(board, operation)(row, col)

            # THEN
            assert cell is board.grid[row][col], (row, col, operation)
            assert read == (count is None, count, initial_state), (row, col, operation)
            expected = {**before, (row, col): (count is None, count, requested_state)}
            assert snapshot(board) == expected, (row, col, operation)


def test_board_be_003_1_s2_invalid_reads_raise_exception():
    # GIVEN
    board = Board(3, 5, 1)

    invalid_coordinates = [
        (-1, 2),
        (1, -1),
        (3, 2),
        (1, 5),
        (4, 2),
        (1, 6),
        (-1, 5),
    ]

    # WHEN / THEN
    for row, col in invalid_coordinates:
        with pytest.raises(IndexError):
            board.get_cell(row, col)


def test_board_be_003_1_s3_invalid_updates_leave_board_unchanged():
    # GIVEN
    board = Board(3, 5, 2)

    board.mark_revealed(0, 0)
    board.mark_flagged(1, 1)

    invalid_coordinates = [
        (-1, 2),
        (1, -1),
        (3, 2),
        (1, 5),
        (4, 2),
        (1, 6),
        (-1, 5),
    ]

    def snapshot():
        return (
            board.rows,
            board.columns,
            [
                [
                    (
                        cell.is_mine,
                        cell.adjacent_mine_count,
                        cell.state,
                    )
                    for cell in row
                ]
                for row in board.grid
            ],
        )

    # WHEN / THEN
    for row, col in invalid_coordinates:
        before = snapshot()

        for operation in (
            board.mark_revealed,
            board.mark_flagged,
            board.clear_flag,
        ):
            with pytest.raises(IndexError):
                operation(row, col)

            assert snapshot() == before


def test_board_infra_001_2_s2_board_state_not_restored_after_process_exit():
    # GIVEN
    # The first application session creates a board.
    # The application process then terminates.

    import json
    import subprocess  # nosec B404 - Used to verify process isolation in tests.
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]

    script = """
import contextlib
import io
import json
import sys

import src.board as board_module
from src.board import Board

mine_index = int(sys.argv[1])

board_module.random.sample = (
    lambda population, k: [population[mine_index]]
)

with contextlib.redirect_stdout(io.StringIO()):
    board = Board(3, 3, 1)

mine_positions = [
    (row, col)
    for row in range(board.rows)
    for col in range(board.columns)
    if board.grid[row][col].is_mine
]

print(json.dumps({
    "mine_positions": mine_positions,
    "all_hidden": all(
        cell.state == "hidden"
        for row in board.grid
        for cell in row
    )
}))
"""

    # WHEN
    # First process creates a board and terminates.
    first_session = (
        subprocess.run(  # nosec B603 - Fixed test script and arguments; no shell.
            [sys.executable, "-c", script, "0"],
            capture_output=True,
            text=True,
            check=True,
            cwd=project_root,
        )
    )

    # Second process starts a completely new session.
    second_session = (
        subprocess.run(  # nosec B603 - Fixed test script and arguments; no shell.
            [sys.executable, "-c", script, "8"],
            capture_output=True,
            text=True,
            check=True,
            cwd=project_root,
        )
    )

    first_board = json.loads(first_session.stdout)
    second_board = json.loads(second_session.stdout)

    # THEN
    # The second session starts with a newly initialized board.
    assert first_board["mine_positions"] == [[0, 0]]
    assert second_board["mine_positions"] == [[2, 2]]

    # All cells start hidden in the new session.
    assert first_board["all_hidden"] is True
    assert second_board["all_hidden"] is True

    # No previous board state is restored.
    assert first_board["mine_positions"] != second_board["mine_positions"]


def test_board_infra_003_1_s2_uncaught_bounds_error_produces_traceback():
    import subprocess  # nosec B404
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            ("from src.board import Board; " "Board(3, 5, 1).get_cell(3, 2)"),
        ],
        capture_output=True,
        text=True,
        cwd=project_root,
    )  # nosec B603

    assert result.returncode != 0
    assert "Traceback (most recent call last):" in result.stderr
    assert "IndexError: Cell coordinates out of bounds" in result.stderr
