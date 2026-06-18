import pygame

import player as pl

import Map as mp

import math

import raycasting as ray

import cfg

import textures

pygame.init()

screen = pygame.display.set_mode((cfg.widht, cfg.heihgt))

tex = textures.Textures()

pygame.display.set_caption('Maze')# name game
icon = pygame.image.load("assets/logo.png")
pygame.display.set_icon(icon)

clock = pygame.time.Clock()

running = True

level = mp.Map(cfg.spawmpoint, cfg.map_origin, screen)  # карта
player = pl.Player(screen, cfg.spawmpoint[0], cfg.spawmpoint[1], level)  # игрок
reys = ray.Reycasting(level, player, cfg.fov, cfg.max_dist, screen)

reys.cache_floor_texture(tex.tex_floor)
reys.cache_ceiling_texture(tex.tex_ceiling)
reys.preangle()
reys.draw_floor_const_precount()
reys.draw_ceiling_precount()
reys.cache_wall_texture(tex.tex_wall)
reys.cache_exit_texture(tex.tex_exit)

level.start_map()
level.start_player_map()

text_map = pygame.font.Font(None, 52)

finish_flag = False

while running:
    dt = clock.tick(200) / 60  # лок в 60 фпс
    finish_flag = player.finish()
    for event in pygame.event.get():
        # выход из игры
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
        if finish_flag == False:
            player.UpdatePosition(event, level)
    if finish_flag is False:
        map_text = text_map.render("Press 'M' to open the map", True, 'green')
        reys.sync_player(player)
        reys.dist(level)
        reys.draw_floor(tex.tex_floor)
        reys.draw_ceiling(tex.tex_ceiling)
        reys.draw_wall()
        screen.blit(map_text,(cfg.widht//4+25,cfg.heihgt-50))
        level.draw_map()
        level.draw_global_map()
        level.update_player_map(player)
        level.update_position_player_on_minimap(player)

        pygame.display.flip()
    else:
        pygame.display.flip()
        finish_flag = False

pygame.quit()
