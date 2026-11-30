from PIL import Image
import numpy as np

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png')
print("Image format, mode, size:", im.format, im.mode, im.size)

# Let's save slices or check what text is in there
# Is there an OCR or can we inspect the pixel bands?
arr = np.array(im)
# Find dark horizontal bands
gray = arr.mean(axis=2)
dark = gray < 100
row_counts = dark.sum(axis=1)

print("Rows with dark pixels (>20):")
in_band = False
start_y = 0
for y, c in enumerate(row_counts):
    if c > 20 and not in_band:
        in_band = True
        start_y = y
    elif c <= 20 and in_band:
        in_band = False
        print(f"Band: y={start_y}..{y} (height {y-start_y})")

