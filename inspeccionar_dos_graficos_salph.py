from PIL import Image
import numpy as np

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png')
w, h = im.size
print(f"SalPhaselonCosmicDuality.png dimensions: {w}x{h}")

# Crop graphic 1 (under SalPhaseIon): y=113..318
g1 = im.crop((0, 110, w, 320))
g1.save('puzzles/gsmg_5btc/graphic_salphaseion.png')
print("Saved graphic_salphaseion.png")

# Crop graphic 2 (under CosmicDuality): y=403..608
g2 = im.crop((0, 400, w, 610))
g2.save('puzzles/gsmg_5btc/graphic_cosmicduality.png')
print("Saved graphic_cosmicduality.png")

# Let's inspect unique colors and structure of both graphics
for name, crop in [('graphic1', g1), ('graphic2', g2)]:
    arr = np.array(crop)
    colors, counts = np.unique(arr.reshape(-1, arr.shape[-1]), axis=0, return_counts=True)
    print(f"\n{name} unique colors count: {len(colors)}")
    for c, cnt in sorted(zip(colors, counts), key=lambda x: -x[1])[:10]:
        print(f"  Color {c}: {cnt} pixels ({cnt/len(arr.reshape(-1, arr.shape[-1]))*100:.1f}%)")

