from PIL import Image

img = Image.open("puzzles/gsmg_5btc/gsmg_repo/puzzle.png").convert("RGBA")
W, H = img.size

fefefe_pixels = []
for y in range(H):
    for x in range(W):
        r, g, b, a = img.getpixel((x, y))
        if (r, g, b) == (254, 254, 254):
            fefefe_pixels.append((x, y))

print(f"Total #FEFEFE pixels in whole image: {len(fefefe_pixels)}")
if fefefe_pixels:
    xs = [p[0] for p in fefefe_pixels]
    ys = [p[1] for p in fefefe_pixels]
    print(f"X range: {min(xs)} .. {max(xs)} (span {max(xs)-min(xs)+1})")
    print(f"Y range: {min(ys)} .. {max(ys)} (span {max(ys)-min(ys)+1})")
    
    # In terms of 14x14 grid cells:
    cell_w = 1047 / 14
    cell_h = 1047 / 14
    print(f"Grid cell X: {min(xs) / cell_w:.2f} .. {max(xs) / cell_w:.2f}")
    print(f"Grid cell Y: {min(ys) / cell_h:.2f} .. {max(ys) / cell_h:.2f}")

