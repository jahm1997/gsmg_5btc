# Columns of Beaufort grid
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
diag = "FUBCDORA.LETHI"

M = [["." for _ in range(14)] for _ in range(14)]
for i in range(14): M[i][i] = diag[i]
idx_m = 0
for r in range(14):
    for c in range(r + 1, 14):
        M[r][c] = m91[idx_m]
        idx_m += 1
idx_d = 0
for c in range(13):
    for r in range(c + 1, 14):
        M[r][c] = dbbi[idx_d]
        idx_d += 1

B = [["." for _ in range(14)] for _ in range(14)]
for i in range(14): B[i][i] = diag[i]
for r in range(14):
    for c in range(r + 1, 14):
        u_val = ord(M[r][c].upper()) - ord('A')
        l_val = ord(M[c][r].lower()) - ord('a')
        ch = chr(ord('A') + ((l_val - u_val) % 26))
        B[r][c] = ch

print("--- Lectura por Columnas del Triángulo de Beaufort (c=1..13) ---")
cols_beau = []
for c in range(1, 14):
    col_str = "".join(B[r][c] for r in range(c))
    cols_beau.append(col_str)
    print(f"Col {c:02d} (len {len(col_str)}): {col_str}")

full_col_str = "".join(cols_beau)
print("\nFull Column Reading (len 91):")
print(full_col_str)
