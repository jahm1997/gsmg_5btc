# experimento_412_faed_camino_tablero_14x14.py
import sys

# Texto de P_98:
# R L R U R O R D R H U C O R F O O C O R F O C Z U H R B B H O D F O R U F O U R D R N O R O O B D O R B C O R O D O R H U B D R O R D R R R D B U O F D O O U B D D B O U O I R H

# Observemos las letras presentes en el texto:
# R: 21 veces
# O: 22 veces
# D: 11 veces
# U: 9 veces
# B: 8 veces
# H: 5 veces
# F: 5 veces
# C: 4 veces
# L: 1 veces
# N: 1 veces
# I: 1 veces
# Z: 1 veces

txt = "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
print(f"Texto decodificado (len {len(txt)}):")
print(txt)

# Si R=Right, L=Left, U=Up, D=Down, ¿que son O, B, F, C, H?
# En ajedrez:
# B = Bishop (Alfil)
# N = Knight (Caballo)
# R = Rook (Torre)
# K = King (Rey)
# Q = Queen (Reina)
# P = Pawn (Peon)

# O si son coordenadas / casillas / celdas del tablero 14x14:
# Un tablero 14x14 tiene 196 casillas.
# La celda Yin-Yang:
# En el tablero Genesis de 14x14, hay casillas negras, blancas, amarillas, azules, rojas, verdes.
# Probemos rastrear el camino en una cuadricula 14x14 empezando en una posicion inicial (ej. (0,0) o el centro (7,7))
# aplicando los movimientos de R, L, U, D:

moves = {'R': (0, 1), 'L': (0, -1), 'U': (-1, 0), 'D': (1, 0)}

pos = [7, 7] # centro
path = [tuple(pos)]
valid_moves = 0

for ch in txt:
    if ch in moves:
        dr, dc = moves[ch]
        pos[0] = (pos[0] + dr) % 14
        pos[1] = (pos[1] + dc) % 14
        path.append(tuple(pos))
        valid_moves += 1

print(f"\nMovimientos ejecutados (R, L, U, D): {valid_moves}")
print(f"Posicion final en grid 14x14: fila {pos[0]}, col {pos[1]}")
print(f"Casillas unicas visitadas: {len(set(path))}")

# Ahora veamos que casillas visita en el tablero Genesis de 14x14:
# Leamos el tablero Genesis de 14x14 desde los archivos del puzzle:
import os
base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
# Buscar el archivo de la matriz 14x14
files = [f for f in os.listdir(base) if "14" in f or "matriz" in f.lower() or "grid" in f.lower()]
print("\nArchivos relacionados con matriz 14x14:")
for f in files:
    print(f"  {f}")

