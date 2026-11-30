# Analisis de los pares (M91[r,c], dbbi[c,r]) celda a celda en el tablero 14x14

m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
diag = "FUBCDORA.LETHI"

# Build the 14x14 board
M = [["" for _ in range(14)] for _ in range(14)]
for i in range(14):
    M[i][i] = diag[i]

# Upper row-by-row
idx_m = 0
for r in range(14):
    for c in range(r + 1, 14):
        M[r][c] = m91[idx_m]
        idx_m += 1

# Lower col-by-col
idx_d = 0
for c in range(13):
    for r in range(c + 1, 14):
        M[r][c] = dbbi[idx_d]
        idx_d += 1

# Extract pairs: for each cell (r, c) with r < c:
# Upper is M[r][c], Lower transposed is M[c][r]
pairs = []
for r in range(14):
    for c in range(r + 1, 14):
        u = M[r][c]  # M91 character
        l = M[c][r]  # dbbi transposed character
        pairs.append((r, c, u, l))

print(f"Total pairs: {len(pairs)}")

# 1. Classical polyalphabetic decipherments:
# Vigenere: (Upper - Lower) mod 26
# Beaufort: (Lower - Upper) mod 26
# Variant Beaufort: (Upper + Lower) mod 26

vig = []
beau = []
vbeau = []
add_mod26 = []

for r, c, u, l in pairs:
    u_val = ord(u.upper()) - ord('A')
    # dbbi is a..i. How should dbbi be valued?
    # Option A: a=0..i=8
    l_val_0 = ord(l.lower()) - ord('a')
    # Option B: a=1..i=9
    l_val_1 = ord(l.lower()) - ord('a') + 1

    vig.append(chr(ord('A') + ((u_val - l_val_0) % 26)))
    beau.append(chr(ord('A') + ((l_val_0 - u_val) % 26)))
    add_mod26.append(chr(ord('A') + ((u_val + l_val_0) % 26)))

vig_str = "".join(vig)
beau_str = "".join(beau)
add_str = "".join(add_mod26)

print("\n--- Vigenere (M91 - dbbi mod 26, a=0..8) ---")
print(vig_str)
print("\n--- Beaufort (dbbi - M91 mod 26, a=0..8) ---")
print(beau_str)
print("\n--- Addition (M91 + dbbi mod 26, a=0..8) ---")
print(add_str)

# Also test with a=1..9
vig1 = []
for r, c, u, l in pairs:
    u_val = ord(u.upper()) - ord('A')
    l_val_1 = ord(l.lower()) - ord('a') + 1
    vig1.append(chr(ord('A') + ((u_val - l_val_1) % 26)))
print("\n--- Vigenere (M91 - dbbi mod 26, a=1..9) ---")
print("".join(vig1))
