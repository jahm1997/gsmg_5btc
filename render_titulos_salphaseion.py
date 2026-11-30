from PIL import Image
import numpy as np

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png')
arr = np.array(im)

def print_band(y0, y1, width=120):
    sub = arr[y0:y1, :]
    gray = sub.mean(axis=2)
    dark = gray < 128
    cols = np.where(dark.sum(axis=0) > 0)[0]
    if len(cols) == 0: return
    x0, x1 = cols.min(), cols.max()
    sub_crop = dark[:, x0:x1+1]
    sh, sw = sub_crop.shape
    step = max(1, sw // width)
    print(f"\n=== Band y={y0}..{y1}, x={x0}..{x1} ===")
    for row in sub_crop:
        print("".join("#" if row[x] else " " for x in range(0, sw, step)))

print_band(55, 90)
print_band(340, 385)

