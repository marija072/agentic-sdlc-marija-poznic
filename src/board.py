import random


class Cell:
    def __init__(self):
        self.is_mine = False
        self.state = "hidden"


class Board:
    def __init__(self, rows, columns, mine_count):
        self.grid = [[Cell() for _ in range(columns)] for _ in range(rows)]

        cells = [cell for row in self.grid for cell in row]

        for cell in random.sample(cells, mine_count):
            cell.is_mine = True
