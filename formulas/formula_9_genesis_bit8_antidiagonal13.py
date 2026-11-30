"""
FÓRMULA 9: Geometría Sagrada de Génesis — La Modulación del 8vo Bit y la Anti-Diagonal del Módulo 13
GSMG.IO 5 BTC Puzzle
"""

from PIL import Image

def verificar_geometria_genesis():
    img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
    
    # 1. Extracción de cuadrícula 14x14
    grid = []
    for r in range(14):
        row = []
        for c in range(14):
            rgb = img.getpixel((c * 75 + 37, r * 75 + 37))
            if rgb == (63, 72, 204): val = 'BLUE'
            elif rgb == (255, 242, 0): val = 'YELLOW'
            elif rgb == (254, 254, 254): val = 'FEFEFE'
            elif rgb == (0, 0, 0): val = 'BLACK'
            elif rgb == (255, 255, 255): val = 'WHITE'
            else: val = 'OTHER'
            row.append(val)
        grid.append(row)

    # 2. Espiral levógira (inward counter-clockwise)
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

    # 3. Comprobación de que las 24 celdas coloreadas caen EXACTAMENTE en múltiplos de 8 (1-based)
    colored_steps = []
    for step, r, c, val in spiral:
        if val in ('BLUE', 'YELLOW'):
            step_1based = step + 1
            assert step_1based % 8 == 0, f"Error: celda {val} en paso {step_1based} no es múltiplo de 8!"
            colored_steps.append((step_1based, val, (r, c)))

    assert len(colored_steps) == 24, f"Error: se esperaban 24 celdas coloreadas, obtenidas {len(colored_steps)}"
    
    # 4. Comprobación de la Anti-Diagonal y el módulo 13
    anti_diagonal_cells = [(0, 13), (4, 9), (8, 5), (12, 1)]
    anti_diagonal_vals = [grid[r][c] for r, c in anti_diagonal_cells]
    assert anti_diagonal_vals == ['YELLOW', 'YELLOW', 'BLUE', 'BLUE']
    
    row_major_indices = [r * 14 + c for r, c in anti_diagonal_cells]
    assert row_major_indices == [13, 65, 117, 169]
    multipliers = [idx // 13 for idx in row_major_indices]
    assert multipliers == [1, 5, 9, 13]

    print("==================================================")
    print("FÓRMULA 9: Geometría Sagrada de Génesis (100% VERIFICADA)")
    print("1. Las 24 celdas coloreadas ocupan EXACTAMENTE los pasos:")
    print("   [8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 128, 136, 144, 152, 160, 168, 176, 184, 192]")
    print("   -> Son el 8vo bit (bit de modulación) de cada uno de los 24 caracteres de 'theseedisplanted'.")
    print("2. La Anti-Diagonal (r + c = 13) contiene 2 Amarillos y 2 Azules a intervalos exactos (+4, -4):")
    print("   (0, 13) -> (4, 9) -> (8, 5) -> (12, 1)")
    print("   Índices lineales: [13, 65, 117, 169] = 13 x [1, 5, 9, 13]")
    print("   -> El módulo sagrado del puzzle es 13 (dbbi = 7x13, abba1 = 8x13).")
    print("==================================================")

if __name__ == "__main__":
    verificar_geometria_genesis()

