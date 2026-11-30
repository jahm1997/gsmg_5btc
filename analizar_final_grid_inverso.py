import numpy as np

# 14x14 grid
grid = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

matrix = np.array(grid)

# 1. Espiral antihoraria normal desde (0,0) (da "gsmg.io/theseedisplanted")
top, bottom, left, right = 0, 13, 0, 13
bits_ccw = []
while top <= bottom and left <= right:
    for r in range(top, bottom + 1): bits_ccw.append(matrix[r, left])
    left += 1
    for c in range(left, right + 1): bits_ccw.append(matrix[bottom, c])
    bottom -= 1
    if left <= right:
        for r in range(bottom, top - 1, -1): bits_ccw.append(matrix[r, right])
        right -= 1
    if top <= bottom:
        for c in range(right, left - 1, -1): bits_ccw.append(matrix[top, c])
        top += 1

str_ccw = "".join(str(b) for b in bits_ccw)

def to_ascii(bstr):
    chars = []
    for i in range(0, len(bstr) - 7, 8):
        byte = bstr[i:i+8]
        val = int(byte, 2)
        chars.append(chr(val) if 32 <= val <= 126 else f"\\x{val:02x}")
    return "".join(chars)

print("--- 1. Lectura normal (CCW inward) ---")
print("Texto plano (192 bits):", to_ascii(str_ccw[:192]))

print("\n--- 2. Invirtiendo la cadena completa de bits (196 bits al revés) ---")
str_rev = str_ccw[::-1]
print("Texto plano bits al revés:", to_ascii(str_rev[:192]))

print("\n--- 3. Regla H8: invertir bits en cada byte, luego invertir el orden de los bytes ---")
bytes_list = [str_ccw[i:i+8] for i in range(0, 192, 8)]
h8_bytes = [b[::-1] for b in bytes_list][::-1]
h8_str = "".join(h8_bytes)
print("Texto plano bajo regla H8:", to_ascii(h8_str))

print("\n--- 4. Espiral centrífuga (desde el centro / nido hacia afuera) ---")
# El centro inverso es literalmente str_ccw[::-1]
# Pero qué tal empezando en (6,6) o (7,7) girando en sentido horario / antihorario hacia afuera?
print("Centro hacia afuera (196 bits):", to_ascii(str_ccw[::-1]))

print("\n--- 5. Espiral horaria (CW inward desde 0,0) ---")
# Across top row left-to-right, down right col, left along bottom, up left col
top, bottom, left, right = 0, 13, 0, 13
bits_cw = []
while top <= bottom and left <= right:
    for c in range(left, right + 1): bits_cw.append(matrix[top, c])
    top += 1
    for r in range(top, bottom + 1): bits_cw.append(matrix[r, right])
    right -= 1
    if top <= bottom:
        for c in range(right, left - 1, -1): bits_cw.append(matrix[bottom, c])
        bottom -= 1
    if left <= right:
        for r in range(bottom, top - 1, -1): bits_cw.append(matrix[r, left])
        left += 1

str_cw = "".join(str(b) for b in bits_cw)
print("CW inward (192 bits):", to_ascii(str_cw[:192]))
print("CW inward bits al revés:", to_ascii(str_cw[::-1][:192]))
bytes_cw = [str_cw[i:i+8] for i in range(0, 192, 8)]
h8_cw = "".join([b[::-1] for b in bytes_cw][::-1])
print("CW inward bajo regla H8:", to_ascii(h8_cw))

