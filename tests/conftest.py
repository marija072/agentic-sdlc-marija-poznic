import pytest

from src.game import new_game, reveal_cell, toggle_flag


@pytest.fixture
def game_with_two_mines(monkeypatch):
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[4], cells[8]]
    )
    return new_game(3, 3, 2)


@pytest.fixture
def completed_game(game_with_two_mines, outcome):
    state = game_with_two_mines
    board = state.board
    if outcome == "WON":
        targets = {"revealed": (0, 0), "hidden": (1, 1), "flagged": (2, 2)}
        board.mark_flagged(*targets["flagged"])
        for row in range(3):
            for column in range(3):
                if (row, column) not in {(1, 1), (2, 2), (2, 1)}:
                    board.mark_revealed(row, column)
        state = reveal_cell(state, 2, 1)
    else:
        targets = {"revealed": (0, 0), "hidden": (0, 1), "flagged": (0, 2)}
        board.mark_revealed(*targets["revealed"])
        board.mark_flagged(*targets["flagged"])
        state = reveal_cell(state, 1, 1)
    return state, targets


@pytest.fixture
def hidden_visual_game(monkeypatch):
    monkeypatch.setattr(
        "src.board.random.sample", lambda cells, _count: [cells[0], cells[2]]
    )
    return new_game(4, 5, 2)


@pytest.fixture
def mixed_visual_game(hidden_visual_game):
    state = reveal_cell(hidden_visual_game, 1, 0)
    state = reveal_cell(state, 1, 1)
    state = toggle_flag(state, 0, 2)
    return toggle_flag(state, 1, 2)
