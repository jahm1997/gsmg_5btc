from PIL import Image
import numpy as np

for name in ['graphic_salphaseion.png', 'graphic_cosmicduality.png']:
    im = Image.open(f'puzzles/gsmg_5btc/{name}').convert('L')
    arr = np.array(im)
    sh, sw = arr.shape
    print(f"\n=== {name} ({sw}x{sh}) ===")
    step_y = max(1, sh // 35)
    step_x = max(1, sw // 80)
    for y in range(0, sh, step_y):
        row = ['#' if arr[y, x] < 200 else ' ' for x in range(0, sw, step_x)]
        print(''.join(row))

