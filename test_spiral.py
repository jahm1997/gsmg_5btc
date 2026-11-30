#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, hashlib, os
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Coordenadas espiral de Phase 0
# 14x14 grid, 196 celdas
# Leidas en espiral anti-horaria hacia adentro (CCW inward)
def get_spiral_coords():
    # 14x14
    grid = [[0]*14 for _ in range(14)]
    r, c = 0, 0
    dr, dc = 1, 0 # empieza yendo hacia abajo (o hacia la derecha?)
    # En Phase 0: la espiral comenzaba en (0,0) y se movia anti-horario:
    # abajo, derecha, arriba, izquierda...
    coords = []
    # Revisemos como matrix.js hacia la espiral exactamente
    return coords

# Inspeccionemos el script de la espiral original en el repo
fn_spiral = os.path.join(BASE_DIR, "reproducir_fase0.py")
if os.path.exists(fn_spiral):
    print("reproducir_fase0.py existe")

