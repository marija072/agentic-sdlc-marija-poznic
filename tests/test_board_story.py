from src.board import Board


def _fix_mine_positions(monkeypatch, columns, mine_positions):
    def fixed_sample(cells, _count):
        return [cells[row * columns + col] for row, col in sorted(mine_positions)]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)


def _assert_cell_layout(board, mine_positions, expected_counts):
    for row, expected_row in enumerate(expected_counts):
        for col, expected_count in enumerate(expected_row):
            cell = board.get_cell(row, col)
            assert cell.is_mine == ((row, col) in mine_positions)
            assert cell.adjacent_mine_count == expected_count


def test_board_story_001_s1_board_reports_exact_counts_for_all_safe_cells(monkeypatch):
    # GIVEN
    rows = columns = 3
    mine_positions = {(0, 0), (0, 2), (2, 1)}
    expected_counts = (
        (None, 2, None),
        (2, 3, 2),
        (1, None, 1),
    )

    _fix_mine_positions(monkeypatch, columns, mine_positions)

    # WHEN
    board = Board(rows, columns, len(mine_positions))

    # THEN
    _assert_cell_layout(board, mine_positions, expected_counts)


def test_board_story_001_s2_board_reports_zero_away_from_clustered_mines(monkeypatch):
    # GIVEN
    rows = columns = 5
    mine_positions = {(3, 3), (3, 4), (4, 3), (4, 4)}
    expected_counts = (
        (0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0),
        (0, 0, 1, 2, 2),
        (0, 0, 2, None, None),
        (0, 0, 2, None, None),
    )

    _fix_mine_positions(monkeypatch, columns, mine_positions)

    # WHEN
    board = Board(rows, columns, len(mine_positions))

    # THEN
    _assert_cell_layout(board, mine_positions, expected_counts)


def test_board_story_001_s3_board_counts_edges_and_corners_without_wraparound(
    monkeypatch,
):
    # GIVEN
    rows = columns = 3
    mine_positions = {(0, 0)}
    expected_counts = (
        (None, 1, 0),
        (1, 1, 0),
        (0, 0, 0),
    )
    _fix_mine_positions(monkeypatch, columns, mine_positions)

    # WHEN
    board = Board(rows, columns, len(mine_positions))

    # THEN
    _assert_cell_layout(board, mine_positions, expected_counts)
