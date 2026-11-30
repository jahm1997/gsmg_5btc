from PIL import Image
import numpy as np

p = r'C:\Users\jahm1997/.gemini/antigravity/brain/357acab8-20e9-4477-80d1-fd5a000ec0fd/.user_uploaded/media_1794164079065_6adc3599.png'
im = Image.open(p).convert('RGB')
arr = np.array(im)
h, w, _ = arr.shape
print(f"Size: {w}x{h}")

# The grid is 14x14
cell_w = w / 14.0
cell_h = h / 14.0

grid_colors = []
for r in range(14):
    row = []
    for c in range(14):
        # sample center of cell
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        rgb = arr[cy, cx]
        # classify
        # yellow is high R, high G, low B (e.g. >200, >200, <100)
        # blue is low R, low G, high B (e.g. <100, <100, >150)
        # black is < 50
        # white is > 200
        R, G, B = int(rgb[0]), int(rgb[1]), int(rgb[2])
        if R > 180 and G > 180 and B < 120:
            char = 'Y' # Yellow
        elif B > 150 and R < 120 and G < 120:
            char = 'U' # Blue
        elif R < 60 and G < 60 and B < 60:
            char = '0' # Black
        elif R > 200 and G > 200 and B > 200:
            char = '1' # White
        else:
            char = '?'
        row.append(char)
    grid_colors.append(row)

print("Grid 14x14 classified:")
for r, row in enumerate(grid_colors):
    print(f"R{r:02d}: " + " ".join(row))

