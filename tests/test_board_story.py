from src.board import Board


def test_board_story_001_s1_board_reports_exact_counts_for_all_safe_cells(monkeypatch):
    # GIVEN
    rows = columns = 3
    mine_positions = {(0, 0), (0, 2), (2, 1)}
    expected_counts = (
        (None, 2, None),
        (2, 3, 2),
        (1, None, 1),
    )

    def fixed_sample(cells, _count):
        return [cells[row * columns + col] for row, col in sorted(mine_positions)]

    monkeypatch.setattr("src.board.random.sample", fixed_sample)

    # WHEN
    board = Board(rows, columns, len(mine_positions))

    # THEN
    for row in range(rows):
        for col in range(columns):
            cell = board.get_cell(row, col)
            assert cell.is_mine == ((row, col) in mine_positions)
            assert cell.adjacent_mine_count == expected_counts[row][col]
