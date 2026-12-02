from src.board import Board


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
