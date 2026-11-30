from PIL import Image
import numpy as np

p = r'C:\Users\jahm1997/.gemini/antigravity/brain/357acab8-20e9-4477-80d1-fd5a000ec0fd/.user_uploaded/media_1794164079065_6adc3599.png'
im = Image.open(p).convert('RGB')
arr = np.array(im)
h, w, _ = arr.shape

# 14x14 grid
cw = w / 14.0
ch = h / 14.0

# Central 4x4 cells (rows 5..8, cols 5..8)
print("=== Central Area (Rows 4..9, Cols 4..9) ===")
for r in range(4, 10):
    for c in range(4, 10):
        y0, y1 = int(r * ch), int((r + 1) * ch)
        x0, x1 = int(c * cw), int((c + 1) * cw)
        cell = arr[y0:y1, x0:x1]
        mean_rgb = cell.mean(axis=(0,1))
        print(f"R{r}C{c}: mean RGB=({mean_rgb[0]:.1f}, {mean_rgb[1]:.1f}, {mean_rgb[2]:.1f})")

# Let's crop the rabbit bounding box (rows 5..8, cols 5..8)
y0, y1 = int(5 * ch), int(9 * ch)
x0, x1 = int(5 * cw), int(10 * cw)
rabbit_crop = arr[y0:y1, x0:x1]
im_crop = Image.fromarray(rabbit_crop)
im_crop.save('puzzles/gsmg_5btc/rabbit_crop.png')
print("Saved rabbit_crop.png")
