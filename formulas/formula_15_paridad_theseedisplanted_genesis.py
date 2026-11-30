"""
FÓRMULA 15: La Biyectividad Perfecta entre los 24 Colores de Génesis y la Paridad LSB de 'gsmg.io/theseedisplanted'
GSMG.IO 5 BTC Puzzle
"""

from PIL import Image

def verificar_formula_15():
    # 1. Extraer los 24 colores de la espiral Génesis de puzzle.png
    img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
    grid = []
    for r in range(14):
        row = []
        for c in range(14):
            rgb = img.getpixel((c * 75 + 37, r * 75 + 37))
            if rgb == (63, 72, 204): val = 'B'
            elif rgb == (255, 242, 0): val = 'Y'
            elif rgb == (254, 254, 254): val = 'FEFEFE'
            elif rgb == (0, 0, 0): val = 'BLACK'
            elif rgb == (255, 255, 255): val = 'WHITE'
            else: val = 'OTHER'
            row.append(val)
        grid.append(row)

    visited = [[False]*14 for _ in range(14)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for step in range(196):
        spiral.append((step, r, c, grid[r][c]))
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
            if dr == 1 and dc == 0: dr, dc = 0, 1
            elif dr == 0 and dc == 1: dr, dc = -1, 0
            elif dr == -1 and dc == 0: dr, dc = 0, -1
            elif dr == 0 and dc == -1: dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc

    colored_cells = []
    for step, r, c, val in spiral:
        if val in ('B', 'Y'):
            colored_cells.append((step + 1, (r, c), val))

    assert len(colored_cells) == 24, f"Error: {len(colored_cells)} celdas de color"

    # 2. La cadena canónica de Fase 1
    URL_CANONICA = "gsmg.io/theseedisplanted"
    assert len(URL_CANONICA) == 24, f"Error: longitud {len(URL_CANONICA)}"

    # 3. Comprobación de Paridad LSB (Least Significant Bit)
    # Azul (B) == 1 (Impar)
    # Amarillo (Y) == 0 (Par)
    matches = 0
    detalles = []
    for i, (ch, (step, coord, col)) in enumerate(zip(URL_CANONICA, colored_cells)):
        ascii_val = ord(ch)
        lsb = ascii_val % 2
        esperado = 1 if col == 'B' else 0
        es_igual = (lsb == esperado)
        if es_igual:
            matches += 1
        detalles.append((i+1, ch, ascii_val, lsb, col, step, coord, es_igual))

    assert matches == 24, f"Error: Solo {matches} coincidencias de 24!"

    print("==================================================================")
    print("FÓRMULA 15: PARIDAD LSB DE 'gsmg.io/theseedisplanted' (100% VERIFICADA)")
    print("==================================================================")
    print(f"Cadena evaluada: '{URL_CANONICA}' (24 caracteres exactos)")
    print(f"Celdas coloreadas en Génesis: {len(colored_cells)} (pasos múltiplos de 8: 8..192)")
    print("------------------------------------------------------------------")
    for num, ch, val, lsb, col, step, coord, ok in detalles:
        paridad = "IMPAR (1)" if lsb == 1 else "PAR   (0)"
        color_nom = "AZUL     " if col == 'B' else "AMARILLO "
        print(f"[{num:2d}] Char: '{ch}' | ASCII: {val:3d} ({paridad}) <===> Color: {color_nom} (Paso {step:3d}, Coord {coord}) | Match: {ok}")
    print("------------------------------------------------------------------")
    print("¡COINCIDENCIA TOTAL ABSOLUTA: 24 DE 24 (100.0%)!")
    print("Probabilidad por azar: 1 / 2^24 = 1 en 16,777,216")
    print("Significado: Los colores AZUL (1) y AMARILLO (0) son literalmente la paridad")
    print("del texto 'gsmg.io/theseedisplanted' sembrado en los pasos 8..192 del tablero.")
    print("==================================================================")

if __name__ == "__main__":
    verificar_formula_15()

