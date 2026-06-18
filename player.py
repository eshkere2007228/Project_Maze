import pygame

import cfg

class Player():
    def __init__(self, screen, row, col, map):
        self.screen = screen
        # позиция на клетке карт
        self.row = row
        self.col = col
        # позиция на миникарте
        self.x = map.map_origin[0] + self.col * map.tile + map.tile // 2
        self.y = map.map_origin[1] + self.row * map.tile + map.tile // 2
        self.facing = 1  # стратовый угл обзора
        self.walk_frame = 0
        self.map = map
        self.finish_time = None

# все действия игрока
    def UpdatePosition(self, event, map):

        # test тепеорт к выходу
        if event.type == pygame.KEYDOWN and event.key == pygame.K_y:
            self.row, self.col = map.exit
            self.y = map.map_origin[1] + self.row * map.tile + map.tile // 2
            self.x = map.map_origin[0] + self.col * map.tile + map.tile // 2
            if map.map[self.row - 1][self.col] == 0:
                self.y -= map.tile
                self.row = self.row - 1
            elif map.map[self.row + 1][self.col] == 0:
                self.y += map.tile
                self.row = self.row + 1
            elif map.map[self.row][self.col - 1] == 0:
                self.x -= map.tile
                self.col = self.col - 1
            else:
                self.x += map.tile
                self.col = self.col + 1

        # движение
        if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
            map.admin_watch = True
        elif event.type == pygame.KEYUP and event.key == pygame.K_p:
            map.admin_watch = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            map.watch = True
        elif event.type == pygame.KEYUP and event.key == pygame.K_m:
            map.watch = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_s:
            if self.facing == 0:
                self.facing = 2
            elif self.facing == 1:
                self.facing = 3
            elif self.facing == 2:
                self.facing = 0
            else:
                self.facing = 1

        #поворот
        if event.type == pygame.KEYDOWN and event.key == pygame.K_a:  # поворот влево
            self.facing = (self.facing - 1) % 4
        if event.type == pygame.KEYDOWN and event.key == pygame.K_d:  # поворот вправо
            self.facing = (self.facing + 1) % 4
        if event.type == pygame.KEYDOWN and event.key == pygame.K_w:  # шаг вперёд
            if self.facing == 0 and self.row - 1 >= 0 and map.map[self.row - 1][self.col] != 1:
                self.row -= 1
                self.y -= map.tile
            if self.facing == 1 and len(map.map[self.row]) > self.col + 1 and map.map[self.row][self.col + 1] != 1:
                self.col += 1
                self.x += map.tile
            if self.facing == 2 and len(map.map) > self.row + 1 and map.map[self.row + 1][self.col] != 1:
                self.row += 1
                self.y += map.tile
            if self.facing == 3 and self.col - 1 >= 0 and map.map[self.row][self.col - 1] != 1:
                self.col -= 1
                self.x -= map.tile
            self.wolk_frame = 1 - self.walk_frame

# функция при победе
    def finish(self):
        if self.finish_time is not None:
            self.screen.fill("black")
            font_win = pygame.font.Font(None, 96)
            text_surface_win = font_win.render("YOU WIN !!!", True, 'green')
            text_rect_win = text_surface_win.get_rect(center=(cfg.widht // 2, cfg.heihgt // 2))
            self.screen.blit(text_surface_win, text_rect_win)
            font_load = pygame.font.Font(None, 36)
            text_surface_load = font_load.render("Loading the next map...", True, 'white')
            text_rect_load = text_surface_load.get_rect(center=(cfg.widht // 2, cfg.heihgt - 20))
            self.screen.blit(text_surface_load, text_rect_load)
            if pygame.time.get_ticks() - self.finish_time >= cfg.pause_duration:
                self.row, self.col = cfg.spawmpoint
                self.map.start_map()
                self.map.player_map = []
                self.map.start_player_map()
                self.x = self.map.map_origin[0] + self.col * self.map.tile + self.map.tile // 2
                self.y = self.map.map_origin[1] + self.row * self.map.tile + self.map.tile // 2
                self.finish_time = None
                return False
            return True
        if self.map.map[self.row][self.col] == 2:
            self.finish_time = pygame.time.get_ticks()
            self.screen.fill("black")
            return True
        return False
