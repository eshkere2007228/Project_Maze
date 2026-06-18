# создаёт случайнуб карту

import random

def generate_map(row,col):
    grid = []
    for i in range(row+1):
        grid.append([])
        for j in range(col+1):
            grid[i].append(1)
    def carve(r, c):
        grid[r][c] = 0
        dirs = [(0, 2), (2, 0), (0, -2), (-2, 0)]
        random.shuffle(dirs)
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 1 <= nr < row - 1 and 1 <= nc < col - 1 and grid[nr][nc] == 1:
                grid[r + dr // 2][c + dc // 2] = 0  # стена между клетками
                carve(nr, nc)
    carve(1, 1)
    return grid

