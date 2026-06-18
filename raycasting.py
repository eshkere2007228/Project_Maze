import pygame

import pygame.surfarray

import math

import cfg

import numpy as np

class Reycasting():
    def __init__(self, map, player, fov, max_dist, screen):
        self.exit_tex_pixels = None
        self.tw_exit = 0
        self.th_exit = 0
        self.row = 0
        self.scale = cfg.floor_uv_scale
        self.col = 0
        self.facing = player.facing
        self.max_dist = cfg.max_dist
        self.collect_dist = []
        self.fov = fov
        self.num_rays = cfg.num_rays
        self.screen = screen
        self.coeff = cfg.wall_coeff
        self.walk_frame = player.walk_frame
        self.raydir_x_list = [
            [],
            [],
            [],
            [],
        ]
        self.raydir_y_list = [
            [],
            [],
            [],
            [],
        ]
        self.fisheyefix_list = [
            [],
            [],
            [],
            [],
        ]
        # floor zone
        self.draw_floor_const_precount_list = []
        self.floor_tex_pixels = None
        self.tw_floor = 0
        self.th_floor = 0
        self.raydir_x_np = [
            [],
            [],
            [],
            [],
        ]
        self.raydir_y_np = [
            [],
            [],
            [],
            [],
        ]
        self.row_dist_np_floor = None
        self.floor_ys_floor = None
        self.strip_ws_floor = None
        #ceiling zone
        self.draw_ceiling_precount_list = []
        self.raydir_x_np_ceiling = None
        self.raydir_y_np_ceiling = None
        self.row_dist_np_ceiling = None
        self.ceiling_ys = None
        self.strip_ws_ceiling = None
        self.ceiling_tex_pixels = None
        self.floor_tex_pixels_ceiling = None
        self.tw_ceiling = None
        self.th_ceiling = None
        self.fisheyefix_np= None
        # wall zone
        self.wall_tex_pixels = None
        self.th_wall = None
        self.tw_wall = None
        self.wall_hits = []
        self.y_cache = np.arange(self.screen.get_height())
        #---
        self.rays_np = np.arange(self.num_rays)
        self.expand_floor = None

    # кэширование текстур
    def cache_floor_texture(self,tex):
        tex = tex.convert()
        self.floor_tex_pixels = pygame.surfarray.array3d(tex)
        self.tw_floor = tex.get_width()
        self.th_floor = tex.get_height()
    def cache_ceiling_texture(self,tex):
        tex = tex.convert()
        self.ceiling_tex_pixels = pygame.surfarray.array3d(tex)
        self.tw_ceiling = tex.get_width()
        self.th_ceiling = tex.get_height()
    def cache_wall_texture(self,tex):
        tex = tex.convert()
        self.wall_tex_pixels = pygame.surfarray.array3d(tex)
        self.tw_wall = tex.get_width()
        self.th_wall = tex.get_height()
    def cache_exit_texture(self,tex):
        tex = tex.convert()
        self.exit_tex_pixels = pygame.surfarray.array3d(tex)
        self.tw_exit = tex.get_width()
        self.th_exit = tex.get_height()

    #счёт позиции игрока
    def sync_player(self, player):
        self.row = player.row + 0.5
        self.col = player.col + 0.5
        self.facing = player.facing
        self.walk_frame = player.walk_frame

    # 4 стороны света в углы
    def facing_to_angle(self):  # перевод направлений в радианы
        if self.facing == 0:  # W, row-1
            return 3 * math.pi / 2
        if self.facing == 1:  # D, col+1
            return 0.0
        if self.facing == 2:  # S, row+1
            return math.pi / 2
        return math.pi  # A, col-1

    # подсчёт констант для отрисовки
    def preangle(self):
        for i in range(4):
            self.facing=i
            base_angel = self.facing_to_angle()
            start_angle = base_angel-self.fov/2
            end_angle = base_angel+self.fov/2
            angle_step = (end_angle - start_angle) / (self.num_rays - 1)  # шаг по углу для одного луча
            for j in range(self.num_rays):
                angle = start_angle + j * angle_step
                raydir_x = math.cos(angle)
                self.raydir_x_list[i].append(raydir_x)
                raydir_y = math.sin(angle)
                self.raydir_y_list[i].append(raydir_y)
                fisheyefix = math.cos(angle-base_angel)
                self.fisheyefix_list[i].append(fisheyefix)
            self.facing = 1
        self.raydir_x_np = [np.array(lst, dtype=np.float32) for lst in self.raydir_x_list]
        self.raydir_y_np = [np.array(lst, dtype=np.float32) for lst in self.raydir_y_list]
        self.fisheyefix_np = [np.array(lst, dtype=np.float32)for lst in self.fisheyefix_list]
    def draw_ceiling_precount(self):
        sh = self.screen.get_height()
        sw = self.screen.get_width()
        horizon = sh//2
        for y in range(0, horizon):
            p = horizon-y
            row_dist = (cfg.camera_height * horizon) / p
            self.draw_ceiling_precount_list.append(row_dist)
        self.row_dist_np_ceiling = np.array(self.draw_ceiling_precount_list, dtype=np.float32)# массив дистанций
        self.ceiling_ys = np.arange(0, horizon, dtype=np.int32)#массив номеров строк
        rays = np.arange(self.num_rays, dtype=np.int32)
        x = rays * sw // self.num_rays
        x_next = (rays + 1) * sw // self.num_rays
        self.strip_ws_ceiling = np.maximum(1, x_next-x)
        self.expend_ceiling = np.repeat(self.rays_np,self.strip_ws_ceiling,axis=0)
    def draw_floor_const_precount(self):
        sh = self.screen.get_height()
        sw = self.screen.get_width()
        horizon = sh//2
        for y in range(horizon + 1, sh):
            p = y - sh / 2
            row_dist = (cfg.camera_height * horizon) / p
            self.draw_floor_const_precount_list.append(row_dist)
        self.row_dist_np_floor = np.array(self.draw_floor_const_precount_list, dtype=np.float32)
        self.floor_ys_floor = np.arange(horizon + 1, sh, dtype=np.int32)
        rays = np.arange(self.num_rays, dtype=np.int32)
        x = rays * sw // self.num_rays
        x_next = (rays + 1) * sw // self.num_rays
        self.strip_ws_floor = np.maximum(1, x_next - x)
        self.expand_floor = np.repeat(self.rays_np,self.strip_ws_floor,axis=0)

    # подсчёт дистанций
    def dist(self, map):  # подсчёт расстояния до стены
        self.collect_dist = []
        self.wall_hits = []
        for i in range(self.num_rays):
            hit_wall = False  # касание стены
            hit_exit = False
            raydir_x = self.raydir_x_list[self.facing][i]  # компонента по x единичного луча
            raydir_y = self.raydir_y_list[self.facing][i]  # компонента по y единичного луча
            map_x = int(self.col)  # точка в которой находится луч
            map_y = int(self.row)  #
            delta_dist_x = max(0.00001,abs(1 / raydir_x))
            delta_dist_y = max(0.00001,abs(1 / raydir_y))
            # side_dist это растояние до вертикальной/горизонтальной стенки
            if raydir_x > 0:
                step_x = 1
                side_dist_x = (map_x + 1.0 - self.col) * delta_dist_x
            elif raydir_x == 0:
                step_x = 0
                side_dist_x = 100000
            else:
                side_dist_x = (self.col - map_x) * delta_dist_x  # расстояние до первой стенки
                step_x = -1
            if raydir_y < 0:
                step_y = -1
                side_dist_y = (self.row - map_y) * delta_dist_y  # расстояние до первой стенки
            elif raydir_y == 0:
                step_y = 0
                side_dist_y = 100000
            else:
                step_y = 1
                side_dist_y = (map_y + 1.0 - self.row) * delta_dist_y
            flag = False
            while flag == False:
                if side_dist_x < side_dist_y:
                    side_dist_x += delta_dist_x
                    map_x += step_x
                    side = 0
                else:
                    side_dist_y += delta_dist_y
                    map_y += step_y
                    side = 1
                if (map_y < 0 or map_y >= len(map.map)) or (
                        map_x < 0 or map_x >= len(map.map[map_y])):  # если мы вышли за границу карты
                    flag = True
                elif map.map[map_y][map_x] == 1:# условие каксания стены
                    flag = True
                    hit_wall = True
                elif map.map[map_y][map_x] == 2:
                    flag = True
                    hit_exit = True
            if hit_wall == False and hit_exit == False:
                dist = self.max_dist
            # side = 0 - касание вертикальной стены, side = 1 - касание горизонтальной стены
            elif side == 0 and raydir_x != 0:  # мы смотрим какую стену мы каснулись и уже в зависимости от этого считаем dist по x или по y
                dist = (map_x - self.col + (1 - step_x) / 2) / raydir_x
            elif side == 1 and raydir_y != 0:
                dist = (map_y - self.row + (1 - step_y) / 2) / raydir_y
            if dist > self.max_dist:
                dist = self.max_dist
            fisheyefix = self.fisheyefix_list[self.facing][i]
            corrected_dist = abs(dist * fisheyefix)  # fisheye fix
            self.wall_hits.append({
                "dist": corrected_dist,
                "raw_dist": dist,
                "side": side if hit_wall or hit_exit else 0,
                "raydir_x": raydir_x,
                "raydir_y": raydir_y,
                "tile": 2 if hit_exit else 1 if hit_wall else 0,
            })
            self.collect_dist.append(corrected_dist)
            dist = 0

    # отрисовка
    def draw_wall(self):
        sw = self.screen.get_width()
        sh = self.screen.get_height()
        if not self.wall_hits:
            return
        pixels = pygame.surfarray.pixels3d(self.screen)
        for ray_index, hit in enumerate(self.wall_hits):
            dist = hit['dist']
            x = ray_index * sw // self.num_rays
            x_next = (ray_index + 1) * sw // self.num_rays
            strip_w = max(1, x_next - x)
            line_height = self.coeff / max(dist, 0.001)
            y_top = sh / 2  - line_height / 2
            y_bottom = sh / 2  + line_height / 2
            y0 = int(math.floor(y_top))
            y1 = int(math.ceil(y_bottom))
            draw_start = max(0, y0)
            draw_end = min(sh, y1)
            if draw_end <= draw_start:
                continue
            side = hit["side"]
            raydir_x = hit["raydir_x"]
            raydir_y = hit["raydir_y"]
            raw_dist = hit["raw_dist"]
            if hit["tile"] == 2 and self.exit_tex_pixels is not None:
                tex_pixels = self.exit_tex_pixels
                tex_width = self.tw_exit
                tex_height = self.th_exit
            else:
                tex_pixels = self.wall_tex_pixels
                tex_width = self.tw_wall
                tex_height = self.th_wall
            if side == 0:
                wall_x = self.row + raw_dist * raydir_y
            else:
                wall_x = self.col + raw_dist * raydir_x
            wall_x -= math.floor(wall_x)
            tex_x = int(wall_x * tex_width)
            tex_x = max(0, min(tex_width - 1, tex_x))
            if side == 0 and raydir_x > 0:
                tex_x = tex_width - tex_x - 1
            if side == 1 and raydir_y < 0:
                tex_x = tex_width - tex_x - 1
            ys = self.y_cache[draw_start:draw_end]
            tex_y = ((ys - y0) * tex_height / line_height).astype(np.int32)
            tex_y = np.clip(tex_y, 0, tex_height - 1)
            column_colors = tex_pixels[tex_x, tex_y]
            x_end = min(sw, x + strip_w)
            if x_end <= x:
                continue
            pixels[x:x_end, draw_start:draw_end, :] = column_colors[np.newaxis, :, :]
        del pixels
    def draw_floor(self, tex=None):
        if self.floor_tex_pixels is None or self.row_dist_np_floor is None:
            return
        rd = self.raydir_x_np[self.facing]
        ry = self.raydir_y_np[self.facing]
        fish = np.maximum(self.fisheyefix_np[self.facing], 0.01)
        row_dist = self.row_dist_np_floor[:, np.newaxis] / fish[np.newaxis, :]
        floor_col = self.col + row_dist * rd[np.newaxis, :]
        floor_row = self.row + row_dist * ry[np.newaxis, :]
        tex_x = (floor_col * self.scale).astype(np.int32) % self.tw_floor
        tex_y = (floor_row * self.scale).astype(np.int32) % self.th_floor
        colors = self.floor_tex_pixels[tex_x, tex_y]
        too_far = self.row_dist_np_floor > self.max_dist
        colors[too_far, :, :] = 0
        expanded = colors[:, self.expand_floor]
        block = np.transpose(expanded, (1, 0, 2))
        pixels = pygame.surfarray.pixels3d(self.screen)
        floor_ys = np.clip(self.floor_ys_floor , 0, self.screen.get_height() - 1)
        pixels[:, floor_ys, :] = block
        del pixels
    def draw_ceiling(self, tex = None):
        if self.ceiling_tex_pixels is None or self.row_dist_np_ceiling is None:
            return
        rd = self.raydir_x_np[self.facing]
        ry = self.raydir_y_np[self.facing]
        fish = np.maximum(self.fisheyefix_np[self.facing], 0.01)
        row_dist = self.row_dist_np_ceiling[:, np.newaxis] / fish[np.newaxis, :]
        ceiling_col = self.col + row_dist * rd[np.newaxis, :]
        ceiling_row = self.row + row_dist * ry[np.newaxis, :]
        tex_x = (ceiling_col * self.scale).astype(np.int32) % self.tw_ceiling
        tex_y = (ceiling_row * self.scale).astype(np.int32) % self.th_ceiling
        colors = self.ceiling_tex_pixels[tex_x, tex_y]
        too_far = self.row_dist_np_ceiling > self.max_dist
        colors[too_far, :, :] = 0
        expanded = colors[:, self.expand_floor]
        block = np.transpose(expanded, (1, 0, 2))
        pixels = pygame.surfarray.pixels3d(self.screen)
        ceiling_ys = np.clip(self.ceiling_ys, 0, self.screen.get_height() - 1)
        pixels[:, ceiling_ys, :] = block
        del pixels