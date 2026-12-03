import logging
from dataclasses import dataclass

from src.board import Board

logger = logging.getLogger(__name__)


@dataclass
class GameState:
    board: Board
    status: str

    @property
    def dimensions(self) -> tuple[int, int]:
        return self.board.rows, self.board.columns


def new_game(rows: int, columns: int, mine_count: int) -> GameState:
    board = Board(rows, columns, mine_count)
    logger.info(
        "Game initialised: %d rows, %d columns, %d mines", rows, columns, mine_count
    )
    return GameState(board=board, status="IN_PROGRESS")


def reveal_cell(state: GameState, row: int, column: int) -> GameState:
    board = state.board
    rows, columns = state.dimensions
    pending = [(row, column)]

    while pending:
        row, column = pending.pop()
        cell = board.get_cell(row, column)
        if cell.is_mine or cell.state != "hidden":
            continue

        board.mark_revealed(row, column)
        if cell.adjacent_mine_count == 0:
            pending.extend(
                (near_row, near_column)
                for near_row in range(max(0, row - 1), min(rows, row + 2))
                for near_column in range(max(0, column - 1), min(columns, column + 2))
                if (near_row, near_column) != (row, column)
            )

    return state
