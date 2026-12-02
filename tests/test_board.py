from src.board import Board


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
