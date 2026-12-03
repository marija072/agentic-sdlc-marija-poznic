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
