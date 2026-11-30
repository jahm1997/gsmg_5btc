from PIL import Image
import numpy as np

# 1. Load puzzle.png and extract the 14x14 grid
img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')

grid = []
for r in range(14):
    row = []
    for c in range(14):
        x = c * 75 + 37
        y = r * 75 + 37
        rgb = img.getpixel((x, y))
        if rgb == (63, 72, 204):
            val = 'B' # Blue
        elif rgb == (255, 242, 0):
            val = 'Y' # Yellow
        elif rgb == (254, 254, 254):
            val = 'F' # FEFEFE
        elif rgb == (0, 0, 0):
            val = 'K' # Black (K)
        elif rgb == (255, 255, 255):
            val = 'W' # White
        else:
            val = '?'
        row.append(val)
    grid.append(row)

print("Matriz Génesis 14x14 extraída:")
for r in range(14):
    print(" ".join(grid[r]))

def bits_to_ascii(bit_list):
    # group by 8
    chars = []
    for i in range(0, len(bit_list) - 7, 8):
        byte_val = int("".join(str(b) for b in bit_list[i:i+8]), 2)
        if 32 <= byte_val <= 126:
            chars.append(chr(byte_val))
        else:
            chars.append(f"\\x{byte_val:02x}")
    return "".join(chars)

# Let's generate reading orders:
READING_ORDERS = {}

# 1. Row-major standard
READING_ORDERS['row_major'] = [(r, c) for r in range(14) for c in range(14)]
READING_ORDERS['row_major_snake'] = [(r, c if r % 2 == 0 else 13 - c) for r in range(14) for c in range(14)]
READING_ORDERS['col_major'] = [(r, c) for c in range(14) for r in range(14)]
READING_ORDERS['col_major_snake'] = [(r if c % 2 == 0 else 13 - r, c) for c in range(14) for r in range(14)]

# 2. Inward Spirals from 4 corners (both clockwise and counter-clockwise)
def get_spiral(start_r, start_c, initial_dr, initial_dc, turn_direction):
    # turn_direction: 'left' (counter-clockwise) or 'right' (clockwise)
    visited = [[False]*14 for _ in range(14)]
    r, c = start_r, start_c
    dr, dc = initial_dr, initial_dc
    path = []
    for _ in range(196):
        path.append((r, c))
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
            if turn_direction == 'left': # counter-clockwise
                if dr == 1 and dc == 0: dr, dc = 0, 1
                elif dr == 0 and dc == 1: dr, dc = -1, 0
                elif dr == -1 and dc == 0: dr, dc = 0, -1
                elif dr == 0 and dc == -1: dr, dc = 1, 0
            else: # clockwise
                if dr == 1 and dc == 0: dr, dc = 0, -1
                elif dr == 0 and dc == -1: dr, dc = -1, 0
                elif dr == -1 and dc == 0: dr, dc = 0, 1
                elif dr == 0 and dc == 1: dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return path

# Phase 0 known reading: Top-Left, Down first, turn Left (counter-clockwise)
READING_ORDERS['spiral_topleft_ccw_down'] = get_spiral(0, 0, 1, 0, 'left')
READING_ORDERS['spiral_topleft_cw_right'] = get_spiral(0, 0, 0, 1, 'right')
READING_ORDERS['spiral_topright_cw_down'] = get_spiral(0, 13, 1, 0, 'right')
READING_ORDERS['spiral_topright_ccw_left'] = get_spiral(0, 13, 0, -1, 'left')
READING_ORDERS['spiral_bottomright_ccw_up'] = get_spiral(13, 13, -1, 0, 'left')
READING_ORDERS['spiral_bottomleft_cw_up'] = get_spiral(13, 0, -1, 0, 'right')

# 3. Outward Spiral from rabbit's eye (4, 6) and from FEFEFE (7, 4)
def get_outward_spiral(start_r, start_c):
    # simple outward spiral
    path = [(start_r, start_c)]
    visited = {(start_r, start_c)}
    r, c = start_r, start_c
    step_size = 1
    dr, dc = 0, 1 # start right
    while len(path) < 196:
        for _ in range(2):
            for _ in range(step_size):
                r += dr
                c += dc
                if 0 <= r < 14 and 0 <= c < 14:
                    if (r, c) not in visited:
                        path.append((r, c))
                        visited.add((r, c))
            # turn right
            dr, dc = dc, -dr
        step_size += 1
    return path

READING_ORDERS['outward_rabbit_eye'] = get_outward_spiral(4, 6)
READING_ORDERS['outward_fefefe'] = get_outward_spiral(7, 4)
READING_ORDERS['outward_center'] = get_outward_spiral(6, 6)

# Test color interpretations:
COLOR_MODES = {
    'phase0_std': {'K': 1, 'B': 1, 'W': 0, 'Y': 0, 'F': 0},
    'phase0_inv': {'K': 0, 'B': 0, 'W': 1, 'Y': 1, 'F': 1},
    'chromatic_flip': {'K': 1, 'B': 0, 'W': 0, 'Y': 1, 'F': 0}, # Flip colored bits!
    'chromatic_inv': {'K': 0, 'B': 1, 'W': 1, 'Y': 0, 'F': 1},
    'only_colors_B1_Y0': {'B': 1, 'Y': 0}, # only the 24 colored
    'only_colors_B0_Y1': {'B': 0, 'Y': 1}
}

print("\n" + "="*80)
print("EVALUACIÓN DE TODAS LAS LECTURAS ALTERNATIVAS DE GÉNESIS")
print("="*80)

for order_name, coords in READING_ORDERS.items():
    for mode_name, cmap in COLOR_MODES.items():
        if 'only_colors' in mode_name:
            # extract only colored
            bits = [cmap[grid[r][c]] for r, c in coords if grid[r][c] in cmap]
        else:
            bits = [cmap.get(grid[r][c], 0) for r, c in coords]
        
        # Test normal and MSB/LSB
        ascii_text = bits_to_ascii(bits)
        
        # Check if printable
        printable_count = sum(1 for c in ascii_text if 32 <= ord(c) <= 126 and c not in '\\x')
        ratio = printable_count / max(1, len(ascii_text))
        
        # Look for English words or URLs
        if any(w in ascii_text.lower() for w in ['gsmg', 'http', 'the', 'rabbit', 'door', 'key', 'seed', 'flower', 'warning', 'yin', 'yang']):
            print(f"\n🌟 HIT DETECTADO! 🌟")
            print(f"  Orden: {order_name} | Modo: {mode_name}")
            print(f"  Longitud bits: {len(bits)} | Texto: {ascii_text}")
        elif ratio > 0.65:
            print(f"\n[Interesante] Ratio={ratio:.2f} | Orden: {order_name} | Modo: {mode_name}")
            print(f"  Texto: {ascii_text[:80]}")

