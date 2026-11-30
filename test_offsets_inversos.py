import numpy as np

# Let's inspect str_rev with all 8 bit offsets
matrix = np.array([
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
])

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
str_rev = str_ccw[::-1]

def to_ascii_bytes(bstr):
    res = bytearray()
    for i in range(0, len(bstr) - 7, 8):
        byte = bstr[i:i+8]
        res.append(int(byte, 2))
    return bytes(res)

print("=== Offsets de str_rev (desplazamientos de 0 a 7 bits) ===")
for offset in range(8):
    raw_b = to_ascii_bytes(str_rev[offset:])
    readable = "".join(chr(b) if 32 <= b <= 126 else f"\\x{b:02x}" for b in raw_b)
    printable_cnt = sum(1 for b in raw_b if 32 <= b <= 126)
    print(f"Offset {offset} ({printable_cnt}/{len(raw_b)} printable): {readable}")

print("\n=== Qué pasa si invertimos cada uno de los 24 bytes originales? ===")
# Los 24 caracteres de "gsmg.io/theseedisplanted" en bytes
# Invertir el orden de los caracteres:
print("URL invertida:", "gsmg.io/theseedisplanted"[::-1])

# Invertir los bits dentro de cada carácter de la URL:
rev_bits_per_char = "".join(chr(int(f"{ord(c):08b}"[::-1], 2)) for c in "gsmg.io/theseedisplanted")
print("Bits invertidos en cada char:", repr(rev_bits_per_char))

# Invertir ambos (regla H8):
h8_url = "".join(chr(int(f"{ord(c):08b}"[::-1], 2)) for c in "gsmg.io/theseedisplanted"[::-1])
print("Regla H8 sobre la URL:", repr(h8_url))

