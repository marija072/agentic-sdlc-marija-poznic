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

    @property
    def flag_count(self) -> int:
        rows, columns = self.dimensions
        return sum(
            self.is_flag_visible(row, column)
            for row in range(rows)
            for column in range(columns)
        )

    @property
    def remaining_safe_cells(self) -> int:
        rows, columns = self.dimensions
        cells = (
            self.board.get_cell(row, column)
            for row in range(rows)
            for column in range(columns)
        )
        return sum(not cell.is_mine and cell.state != "revealed" for cell in cells)

    def visible_adjacent_mine_count(self, row: int, column: int) -> int | None:
        cell = self.board.get_cell(row, column)
        return cell.adjacent_mine_count if cell.state == "revealed" else None

    def is_mine_visible(self, row: int, column: int) -> bool:
        if self.status != "LOST":
            return False
        cell = self.board.get_cell(row, column)
        return cell.is_mine and cell.state == "revealed"

    def is_flag_visible(self, row: int, column: int) -> bool:
        return self.board.get_cell(row, column).state == "flagged"

    def is_cell_revealed(self, row: int, column: int) -> bool:
        return self.board.get_cell(row, column).state == "revealed"


def new_game(rows: int, columns: int, mine_count: int) -> GameState:
    board = Board(rows, columns, mine_count)
    logger.info(
        "Game initialised: %d rows, %d columns, %d mines", rows, columns, mine_count
    )
    return GameState(board=board, status="IN_PROGRESS")


def reveal_cell(state: GameState, row: int, column: int) -> GameState:
    if state.status != "IN_PROGRESS":
        return state

    board = state.board
    rows, columns = state.dimensions
    target = board.get_cell(row, column)
    if target.state != "hidden":
        return state

    if target.is_mine:
        for mine_row in range(rows):
            for mine_column in range(columns):
                if board.get_cell(mine_row, mine_column).is_mine:
                    board.mark_revealed(mine_row, mine_column)
        state.status = "LOST"
        return state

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

    cells = (board.get_cell(r, c) for r in range(rows) for c in range(columns))
    if all(cell.is_mine or cell.state == "revealed" for cell in cells):
        state.status = "WON"

    return state


def toggle_flag(state: GameState, row: int, column: int) -> GameState:
    if state.status != "IN_PROGRESS":
        return state

    board = state.board
    cell_state = board.get_cell(row, column).state
    if cell_state == "hidden":
        board.mark_flagged(row, column)
    elif cell_state == "flagged":
        board.clear_flag(row, column)
    return state
