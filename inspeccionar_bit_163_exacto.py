from PIL import Image

# 1. Reconstruir la espiral Génesis 14x14
img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
visited = [[False]*14 for _ in range(14)]
r, c = 0, 0
dr, dc = 1, 0
spiral = []
for step in range(196):
    px = img.getpixel((c * 75 + 37, r * 75 + 37))
    spiral.append((step, r, c, px))
    visited[r][c] = True
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
        if dr == 1 and dc == 0: dr, dc = 0, 1
        elif dr == 0 and dc == 1: dr, dc = -1, 0
        elif dr == -1 and dc == 0: dr, dc = 0, -1
        elif dr == 0 and dc == -1: dr, dc = 1, 0
        nr, nc = r + dr, c + dc
    r, c = nr, nc

# Extraer los bits normales: negro/azul = 1, blanco/amarillo/fefefe = 0
bits_normal = []
for step, r, c, px in spiral:
    # Si es negro o azul -> 1, de lo contrario 0
    if px == (0, 0, 0) or px == (63, 72, 204):
        bits_normal.append('1')
    else:
        bits_normal.append('0')

# Agrupar en bytes (24 bytes = 192 bits)
bytes_normal = []
for i in range(24):
    chunk = "".join(bits_normal[i*8:(i+1)*8])
    bytes_normal.append(int(chunk, 2))

text_normal = "".join(chr(b) for b in bytes_normal)
print(f"Texto normal extraído de Génesis: '{text_normal}'")

# Ahora ver el paso 163:
# Paso 163 (0-indexed) cae en el byte: 163 // 8 = 20 (el 21vo caracter)
# El bit dentro del byte es: 163 % 8 = 3 (el 4to bit del byte)
char_idx = 163 // 8
bit_idx = 163 % 8
print(f"Paso 163 cae en caracter index {char_idx} ('{text_normal[char_idx]}'), bit #{bit_idx}")
px_163 = spiral[163][3]
print(f"Pixel en paso 163: RGB {px_163} (#{px_163[0]:02x}{px_163[1]:02x}{px_163[2]:02x})")

# Si invertimos ese bit (de 0 a 1):
bits_inverted = list(bits_normal)
bits_inverted[163] = '1'

bytes_inverted = []
for i in range(24):
    chunk = "".join(bits_inverted[i*8:(i+1)*8])
    bytes_inverted.append(int(chunk, 2))

text_inverted = "".join(chr(b) for b in bytes_inverted)
print(f"Texto con bit 163 invertido (0->1): '{text_inverted}'")
print(f"El caracter modificado pasa de '{text_normal[char_idx]}' a '{text_inverted[char_idx]}' (ASCII {bytes_normal[char_idx]} -> {bytes_inverted[char_idx]})")

