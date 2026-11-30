from PIL import Image

prime_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"
grid = [prime_121[i*11:(i+1)*11] for i in range(11)]

# 1. Direct mapping: a=0..i=8 -> 0..255
img_direct = Image.new("L", (11, 11))
for r in range(11):
    for c in range(11):
        val = int((ord(grid[r][c]) - ord('a')) * (255 / 8))
        img_direct.putpixel((c, r), val)

# 2. Inverted mapping (Yin-Yang complement): a=8..i=0
img_inverted = Image.new("L", (11, 11))
for r in range(11):
    for c in range(11):
        val = int((ord('i') - ord(grid[r][c])) * (255 / 8))
        img_inverted.putpixel((c, r), val)

# 3. Only 'g' (the user's highlighted letter) as white (255), rest black (0)
img_g = Image.new("L", (11, 11))
for r in range(11):
    for c in range(11):
        img_g.putpixel((c, r), 255 if grid[r][c] == 'g' else 0)

# Upscale by 20x so it's clearly visible (220x220)
img_direct.resize((220, 220), Image.NEAREST).save(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\grid11_direct.png")
img_inverted.resize((220, 220), Image.NEAREST).save(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\grid11_inverted.png")
img_g.resize((220, 220), Image.NEAREST).save(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\grid11_g.png")

print("Imagenes guardadas exitosamente:")
print(" - grid11_direct.png")
print(" - grid11_inverted.png")
print(" - grid11_g.png")

