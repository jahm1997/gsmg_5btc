# Explorador matematico para Via A y Via B
import numpy as np

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
matrixsumlist = [23, 19, 21, 23, 22, 21, 20, 21, 22, 23, 21, 19, 23]

print("=== VIA A: ANALISIS ESTRUCTURAL 7x13 DE DBBI ===")
# 7 filas x 13 columnas
grid_7x13 = [dbbi[r*13 : (r+1)*13] for r in range(7)]
for r, row in enumerate(grid_7x13):
    print(f"R{r}: {row}")

print("\n--- Columnas de la Matriz 7x13 ---")
cols_7x13 = ["".join(grid_7x13[r][c] for r in range(7)) for c in range(13)]
for c, col in enumerate(cols_7x13):
    b_count = col.count('b')
    e_count = col.count('e')
    print(f"C{c:02d} (sum={matrixsumlist[c]}): {col} | b={b_count}, e={e_count}")

print("\n--- Analisis de Digrafos 'be' (10 ocurrencias) ---")
idx = 0
be_indices = []
while True:
    pos = dbbi.find("be", idx)
    if pos == -1:
        break
    be_indices.append(pos)
    idx = pos + 1
print(f"Indices de 'be': {be_indices} (total={len(be_indices)})")
for pos in be_indices:
    r_7 = pos // 13
    c_7 = pos % 13
    print(f"  Pos {pos:02d}: R{r_7} C{c_7:02d} | contexto: {dbbi[max(0, pos-2):min(len(dbbi), pos+4)]}")

# Segmentacion por 'be'
segments_by_be = dbbi.split("be")
print(f"\nSegmentos divididos por 'be' ({len(segments_by_be)} segmentos):")
for s_idx, seg in enumerate(segments_by_be):
    print(f"  Seg {s_idx:02d} (len {len(seg)}): {seg}")

print("\n--- Tail de 64 Caracteres (dbbi[27:91]) ---")
head_27 = dbbi[:27]
tail_64 = dbbi[27:]
print(f"Head 27: {head_27}")
print(f"Tail 64: {tail_64}")
print(f"M91 Head 27: {m91[:27]}")
print(f"M91 Tail 64: {m91[27:]}")

# Matriz 8x8 de tail_64
grid_8x8 = [tail_64[r*8 : (r+1)*8] for r in range(8)]
print("\nTail 64 en matriz 8x8:")
for r, row in enumerate(grid_8x8):
    print(f"  R{r}: {row}")

print("\n=== VIA B: ACOPLAMIENTO CON MATRIXSUMLIST ===")
# Aplicar matrixsumlist a cada columna de la matriz 7x13
# Let's test a->0..i->8
def char_to_val(c):
    return ord(c) - ord('a')

def val_to_char(v, mod=9):
    return chr(ord('a') + (v % mod))

print("\n--- Modulacion (C + matrixsumlist[c]) mod 9 ---")
shifted_add_mod9 = []
for r in range(7):
    row_chars = []
    for c in range(13):
        v = char_to_val(grid_7x13[r][c])
        s = matrixsumlist[c]
        row_chars.append(val_to_char(v + s, 9))
    shifted_add_mod9.append("".join(row_chars))

for r, row in enumerate(shifted_add_mod9):
    print(f"R{r} (+S mod 9): {row}")

print("\n--- Modulacion (C - matrixsumlist[c]) mod 9 ---")
shifted_sub_mod9 = []
for r in range(7):
    row_chars = []
    for c in range(13):
        v = char_to_val(grid_7x13[r][c])
        s = matrixsumlist[c]
        row_chars.append(val_to_char(v - s, 9))
    shifted_sub_mod9.append("".join(row_chars))

for r, row in enumerate(shifted_sub_mod9):
    print(f"R{r} (-S mod 9): {row}")

print("\n--- Modulacion con base 10 (0..9) ---")
shifted_add_mod10 = []
for r in range(7):
    row_chars = []
    for c in range(13):
        v = char_to_val(grid_7x13[r][c])
        s = matrixsumlist[c]
        row_chars.append(str((v + s) % 10))
    shifted_add_mod10.append("".join(row_chars))

for r, row in enumerate(shifted_add_mod10):
    print(f"R{r} (+S mod 10): {row}")
