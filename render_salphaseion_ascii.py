from PIL import Image
import numpy as np

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png').convert('L')
W, H = im.size
TW = 100
step = W // TW
small = im.resize((TW, int(H * TW / W / 2)))
arr = np.array(small)

chars = " .:-=+*#%@"
for row in arr:
    print("".join(chars[min(len(chars)-1, int(v/256*len(chars)))] for v in row))

