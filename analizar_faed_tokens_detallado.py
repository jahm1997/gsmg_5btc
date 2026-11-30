import os
import json

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    bloques = json.load(f)

faed = bloques['faed']
vowels = {'a', 'e', 'i'}

b1 = "".join('1' if ch in vowels else '0' for ch in faed)

# Grupos de 5 bits
chunks = [b1[i:i+5] for i in range(0, len(b1), 5)]
val_5bit = [int(c, 2) for c in chunks]

print("INDICES, 5-BITS, DECIMALES, BASE32 Y BACON EN FAED:")
bacon_24 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
base32_alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"

for i, (c, v) in enumerate(zip(chunks, val_5bit)):
    ch_b32 = base32_alpha[v]
    ch_bacon = bacon_24[v] if v < len(bacon_24) else f"?({v})"
    sub_faed = faed[i*5 : (i+1)*5]
    print(f"{i:03d}: bits={c} dec={v:2d} b32={ch_b32} bacon={ch_bacon:5s} faed={sub_faed}")

