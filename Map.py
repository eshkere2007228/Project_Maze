import pygame

import cfg

import map_generator as mg

from collections import deque

import random as rand

from cfg import spawmpoint


class Map():
    def __init__(self, spawnpoin, map_origin, screen):
        # основная карта
        self.map_type = [31,21,11]
        self.map = None
        self.row, self.col = None, None
        self.color_wall = (128, 128, 128)
        self.tile = cfg.tile_size  # размер одной клетки миникарты
        self.color_floor = (255, 255, 255)
        self.map_origin = map_origin
        self.screen = screen
        self.wall_color = "grey"
        self.exit = None
        self.floor_color = "white"
        self.polygon_color = "green"
        self.exit_color = "red"
        self.watch = False
        self.player_map = []
        self.admin_watch = False

    # стартует карту
    def start_map(self):
        self.row, self.col = spawmpoint
        map_size = rand.choice(self.map_type)
        self.map = mg.generate_map(map_size,map_size)
        self.set_exit_on_longest_path()

    def set_exit_on_longest_path(self):
        exit_cell = self.find_longest_path_end((self.row, self.col))
        if exit_cell is not None:
            row, col = exit_cell
            self.map[row][col] = 2
            self.exit = exit_cell

    def find_longest_path_end(self, start):
        start_row, start_col = start
        if self.map[start_row][start_col] == 1:
            return None
        queue = deque([(start_row, start_col, 0)])
        visited = {(start_row, start_col)}
        farthest_cell = (start_row, start_col)
        max_distance = 0
        while queue:
            row, col, distance = queue.popleft()
            if distance > max_distance:
                max_distance = distance
                farthest_cell = (row, col)
            for row_shift, col_shift in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                next_row = row + row_shift
                next_col = col + col_shift
                if (
                        0 <= next_row < len(self.map)
                        and 0 <= next_col < len(self.map[next_row])
                        and self.map[next_row][next_col] != 1
                        and (next_row, next_col) not in visited
                ):
                    visited.add((next_row, next_col))
                    queue.append((next_row, next_col, distance + 1))
        return farthest_cell
    #рисует карту для игрока
    def draw_map(self):
        if self.watch == True:
            ox, oy = self.map_origin
            for row in range(len(self.player_map)-1):
                for col in range(len(self.player_map[row])-1):
                    x = ox + col * self.tile
                    y = oy + row * self.tile
                    if self.player_map[row][col] == 1:
                        pygame.draw.rect(self.screen, self.wall_color, pygame.Rect(x, y, self.tile, self.tile))
                    elif self.player_map[row][col]== 0:
                        pygame.draw.rect(self.screen, self.floor_color, pygame.Rect(x, y, self.tile, self.tile))
                    else: pygame.draw.rect(self.screen, self.exit_color, pygame.Rect(x, y, self.tile, self.tile))

    # обновляет позицию и поворот теугольника на миникарте
    def update_position_player_on_minimap(self, player):
        if self.watch == True or self.admin_watch == True:
            player_cords = (player.x, player.y)
            if player.facing == 2:
                polygoncords = [
                    [player_cords[0], player_cords[1] + self.tile / 2 - cfg.polygon_const],
                    [player_cords[0] + self.tile / 2 - cfg.polygon_const,
                     player_cords[1] - self.tile / 2 + cfg.polygon_const],
                    [player_cords[0] - self.tile / 2 + cfg.polygon_const,
                     player_cords[1] - self.tile / 2 + cfg.polygon_const],
                ]
                pygame.draw.polygon(self.screen, self.polygon_color, (polygoncords[0], polygoncords[1], polygoncords[2]))
            elif player.facing == 0:
                polygoncords = [
                    [player_cords[0], player_cords[1] - self.tile / 2 + cfg.polygon_const],
                    [player_cords[0] + self.tile / 2 - cfg.polygon_const,
                     player_cords[1] + self.tile / 2 - cfg.polygon_const],
                    [player_cords[0] - self.tile / 2 + cfg.polygon_const,
                     player_cords[1] + self.tile / 2 - cfg.polygon_const],
                ]
                pygame.draw.polygon(self.screen, self.polygon_color, (polygoncords[0], polygoncords[1], polygoncords[2]))
            elif player.facing == 1:
                polygoncords = [
                    [player_cords[0] + self.tile / 2 - cfg.polygon_const, player_cords[1]],
                    [player_cords[0] - self.tile / 2 + cfg.polygon_const,
                     player_cords[1] + self.tile / 2 - cfg.polygon_const],
                    [player_cords[0] - self.tile / 2 + cfg.polygon_const,
                     player_cords[1] - self.tile / 2 + cfg.polygon_const],
                ]
                pygame.draw.polygon(self.screen, self.polygon_color, (polygoncords[0], polygoncords[1], polygoncords[2]))
            elif player.facing == 3:
                polygoncords = [
                    [player_cords[0] - self.tile / 2 + cfg.polygon_const, player_cords[1]],
                    [player_cords[0] + self.tile / 2 - cfg.polygon_const,
                     player_cords[1] + self.tile / 2 - cfg.polygon_const],
                    [player_cords[0] + self.tile / 2 - cfg.polygon_const,
                     player_cords[1] - self.tile / 2 + cfg.polygon_const],
                ]
                pygame.draw.polygon(self.screen, self.polygon_color, (polygoncords[0], polygoncords[1], polygoncords[2]))

    # обновляет карту для игрока
    def update_player_map(self, player):
        row = player.row
        col = player.col
        self.player_map[row][col] = 0

    # рисует начальную карту для игрока
    def start_player_map(self):
        for row in range(len(self.map)):
            self.player_map.append([])
            for col in range(len(self.map[row])):
                self.player_map[row].append(1)

    # test глобальная карта
    def draw_global_map(self):
        if self.admin_watch == True:
            ox, oy = self.map_origin
            for row in range(len(self.map)-1):
                for col in range(len(self.map[row])-1):
                    x = ox + col * self.tile
                    y = oy + row * self.tile
                    if self.map[row][col] == 1:
                        pygame.draw.rect(self.screen, self.wall_color, pygame.Rect(x, y, self.tile, self.tile))
                    elif self.map[row][col] == 0:
                        pygame.draw.rect(self.screen, self.floor_color, pygame.Rect(x, y, self.tile, self.tile))
                    else:
                        pygame.draw.rect(self.screen, self.exit_color, pygame.Rect(x, y, self.tile, self.tile))
