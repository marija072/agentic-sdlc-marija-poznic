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


def test_board_be_001_2_s2_isolated_safe_cell_reports_zero_adjacent_count(monkeypatch):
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
    assert board.grid[0][0].adjacent_mine_count == 0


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
    assert board.grid[1][1].adjacent_mine_count == 3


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


def test_board_be_002_1_s1_get_cell_returns_correct_cell():
    # GIVEN
    board = Board(3, 3, 1)

    # WHEN
    cell = board.get_cell(1, 2)

    # THEN
    assert cell is board.grid[1][2]


def test_board_be_002_1_s2_mark_cell_as_revealed():
    # GIVEN
    board = Board(3, 3, 1)

    # WHEN
    board.mark_revealed(1, 1)

    # THEN
    assert board.grid[1][1].state == "revealed"


def test_board_be_002_1_s3_mark_cell_as_flagged():
    # GIVEN
    board = Board(3, 3, 1)

    # WHEN
    board.mark_flagged(1, 1)

    # THEN
    assert board.grid[1][1].state == "flagged"


def test_board_be_002_1_s4_clear_flag_from_cell():
    # GIVEN
    board = Board(3, 3, 1)
    board.grid[1][1].state = "flagged"

    # WHEN
    board.clear_flag(1, 1)

    # THEN
    assert board.grid[1][1].state == "hidden"


def test_board_be_002_1_s5_cell_state_changes_are_independent():
    # GIVEN
    board = Board(3, 3, 1)

    # WHEN
    board.mark_revealed(0, 0)
    board.mark_flagged(1, 1)

    # THEN
    assert board.grid[0][0].state == "revealed"
    assert board.grid[1][1].state == "flagged"
    assert board.grid[2][2].state == "hidden"


def test_board_be_003_1_s1_valid_boundary_coordinates_work(monkeypatch):
    # GIVEN
    board = Board(3, 5, 1)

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

    # WHEN / THEN
    for row, col in coordinates:
        cell = board.get_cell(row, col)
        assert cell is board.grid[row][col]

        board.mark_revealed(row, col)
        assert cell.state == "revealed"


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
