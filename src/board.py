import random


class Cell:
    def __init__(self):
        self.is_mine = False
        self.state = "hidden"
        self.adjacent_mine_count = None


class Board:
    def __init__(self, rows, columns, mine_count):
        self.rows = rows
        self.columns = columns
        self.grid = [[Cell() for _ in range(columns)] for _ in range(rows)]

        cells = [cell for row in self.grid for cell in row]

        for cell in random.sample(cells, mine_count):
            cell.is_mine = True

        self.calculate_adjacent_counts()
        print("Board created successfully")

    def calculate_adjacent_counts(self):
        for row in range(self.rows):
            for col in range(self.columns):
                cell = self.grid[row][col]
                if cell.is_mine:
                    continue
                count = 0
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        r, c = row + dr, col + dc
                        if (
                            0 <= r < self.rows
                            and 0 <= c < self.columns
                            and self.grid[r][c].is_mine
                        ):
                            count += 1
                cell.adjacent_mine_count = count
