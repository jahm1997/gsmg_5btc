#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculo exacto de las celdas amarillas y azules en Phase 0 (14x14 grid)
segun la espiral anti-horaria hacia adentro (CCW inward spiral) de matrix.js
"""
import os, base64, hashlib
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Coordenadas exactas de matrix.js (Phase 0):
# 14x14 grid, 196 celdas
# Leidas en espiral counter-clockwise hacia adentro empezando en (0,0) yendo hacia abajo:
# (0,0)->(1,0)->...->(13,0)->(13,1)->...->(13,13)->(12,13)->...->(0,13)->(0,12)...
def generate_ccw_spiral(N=14):
    grid = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0 # abajo
    spiral = []
    for step in range(N*N):
        spiral.append((r, c))
        grid[r][c] = step
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1):
            # Girar anti-horario:
            # abajo (1,0) -> derecha (0,1)
            # derecha (0,1) -> arriba (-1,0)
            # arriba (-1,0) -> izquierda (0,-1)
            # izquierda (0,-1) -> abajo (1,0)
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return spiral

spiral_14 = generate_ccw_spiral(14)
print(f"Espiral generada: {len(spiral_14)} pasos. Primeros 5: {spiral_14[:5]}, Ultimos 5: {spiral_14[-5:]}")

