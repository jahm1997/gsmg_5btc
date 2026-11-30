from PIL import Image
import numpy as np

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/puzzle.png').convert('RGB')
arr = np.array(im)
cell_w = 1048 / 14.0
cell_h = 1048 / 14.0

url = 'gsmg.io/theseedisplanted' # 24 chars

colored_cells = []
for r in range(14):
    for c in range(14):
        cy = int((r + 0.5) * cell_h)
        cx = int((c + 0.5) * cell_w)
        rgb = arr[cy, cx]
        if rgb[2] > 180 and rgb[0] < 100: # Blue
            colored_cells.append((r, c, 'Blue'))
        elif rgb[0] > 200 and rgb[1] > 200 and rgb[2] < 50: # Yellow
            colored_cells.append((r, c, 'Yellow'))

print(f'Total colored cells found: {len(colored_cells)}')

upper_colored = []
lower_colored = []
for idx, (r, c, col) in enumerate(colored_cells):
    char = url[idx]
    if r < c:
        upper_colored.append((idx, r, c, col, char))
    elif r > c:
        lower_colored.append((idx, r, c, col, char))

print('\n=== UPPER TRIANGLE (12 colored cells) ===')
for idx, r, c, col, char in upper_colored:
    print(f'  URL[{idx:2d}] = "{char}" ({col}) at (row {r:2d}, col {c:2d})')

print('\n=== LOWER TRIANGLE (12 colored cells) ===')
for idx, r, c, col, char in lower_colored:
    print(f'  URL[{idx:2d}] = "{char}" ({col}) at (row {r:2d}, col {c:2d})')

upper_word = ''.join(x[4] for x in upper_colored)
lower_word = ''.join(x[4] for x in lower_colored)
print(f'\nUpper word (12 chars): "{upper_word}"')
print(f'Lower word (12 chars): "{lower_word}"')

