from dataclasses import dataclass

from src.board import Board


@dataclass
class GameState:
    board: Board
    status: str


def new_game(rows: int, columns: int, mine_count: int) -> GameState:
    board = Board(rows, columns, mine_count)
    return GameState(board=board, status="IN_PROGRESS")
