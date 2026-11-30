from PIL import Image

im = Image.open('puzzle.png')
print("Image size:", im.size)
print("Image mode:", im.mode)

# Get colors
pixels = {}
w, h = im.size
grid = []
for y in range(h):
    row = []
    for x in range(w):
        c = im.getpixel((x, y))
        if len(c) == 4:
            c = c[:3]
        pixels[c] = pixels.get(c, 0) + 1
        row.append(c)
    grid.append(row)

print("Unique colors and counts:")
for c, cnt in sorted(pixels.items(), key=lambda x: -x[1]):
    print(f"  RGB {c}: #{c[0]:02x}{c[1]:02x}{c[2]:02x} -> count: {cnt}")

# Identify Yellow, Blue, White, Black, and #FEFEFE
yellows = []
blues = []
whites = []
blacks = []
special = []

for y in range(h):
    for x in range(w):
        c = grid[y][x]
        hex_c = f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"
        if c[0] > 200 and c[1] > 200 and c[2] < 50: # Yellow
            yellows.append((x, y, hex_c))
        elif c[2] > 200 and c[0] < 50 and c[1] < 150: # Blue
            blues.append((x, y, hex_c))
        elif c == (254, 254, 254): # Special #fefefe
            special.append((x, y, hex_c))
        elif c[0] > 200 and c[1] > 200 and c[2] > 200: # White
            whites.append((x, y, hex_c))
        elif c[0] < 50 and c[1] < 50 and c[2] < 50: # Black
            blacks.append((x, y, hex_c))

print(f"\nCounts: Yellow={len(yellows)}, Blue={len(blues)}, White={len(whites)}, Black={len(blacks)}, Special={len(special)}")
print("\nYellow pixels (x, y, hex):", yellows)
print("\nBlue pixels (x, y, hex):", blues)
if special:
    print("\nSpecial #FEFEFE pixel (x, y, hex):", special)
