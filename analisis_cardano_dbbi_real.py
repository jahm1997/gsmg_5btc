import json
from collections import Counter

# M91 exacto y oficial
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

assert len(M91_real) == 91
assert len(DBBI) == 91

# Sustraccion mod 26: (DBBI - M91_real) % 26
diff = [(ord(DBBI[i]) - ord('a') - (ord(M91_real[i].lower()) - ord('a'))) % 26 for i in range(91)]
s0 = "".join([chr(ord('a') + x) for x in diff])

print("="*70)
print("ANALISIS EXACTO: REJILLA DE CARDANO SOBRE DBBI Y M91_REAL")
print("="*70)
print(f"s0 completa (91 chars):\n{s0}\n")

# Deteccion de palabras completas en s0 nativo
print(f"pos  0.. 2: {s0[0:3]}   (v o z)")
print(f"pos 21..27: {s0[21:27]} (y o u w o n)")
print(f"pos 71..75: {s0[71:75]} (d e s k)")

# Ver que caracteres caen nativamente en 0..8 (a..i)
native_mask = [1 if x < 9 else 0 for x in diff]
print(f"\nTotal posiciones nativas en 0..8 (a..i): {sum(native_mask)} / 91")
native_pos = [i for i, m in enumerate(native_mask) if m == 1]
print(f"Posiciones nativas: {native_pos}")
print(f"Letras nativas: {''.join([s0[i] for i in native_pos])}")

# Matriz 7x13 y 13x7 sobre s0
print("\n" + "-"*40)
print("MATRIZ 7 x 13 DE s0 (Rejilla de Cardano):")
print("-"*40)
for r in range(7):
    row_chars = s0[r*13:(r+1)*13]
    print(f"Fila {r:2d} (pos {r*13:2d}..{(r+1)*13-1:2d}): {row_chars}")

print("\n" + "-"*40)
print("MATRIZ 13 x 7 DE s0 (Rejilla de Cardano):")
print("-"*40)
for r in range(13):
    row_chars = s0[r*7:(r+1)*7]
    print(f"Fila {r:2d} (pos {r*7:2d}..{(r+1)*7-1:2d}): {row_chars}")

# Buscar patrones en diagonales y columnas
print("\n" + "-"*40)
print("COLUMNAS DE MATRIZ 7 x 13:")
print("-"*40)
cols_13 = []
for c in range(13):
    col_str = "".join([s0[r*13 + c] for r in range(7)])
    cols_13.append(col_str)
    print(f"Col {c:2d}: {col_str}")

print("\n" + "-"*40)
print("COLUMNAS DE MATRIZ 13 x 7:")
print("-"*40)
cols_7 = []
for c in range(7):
    col_str = "".join([s0[r*7 + c] for r in range(13)])
    cols_7.append(col_str)
    print(f"Col {c:2d}: {col_str}")

