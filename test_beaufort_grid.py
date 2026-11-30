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

# Create Beaufort Grid
B = [["." for _ in range(14)] for _ in range(14)]
for i in range(14): B[i][i] = diag[i]

for r in range(14):
    for c in range(r + 1, 14):
        u_val = ord(M[r][c].upper()) - ord('A')
        l_val = ord(M[c][r].lower()) - ord('a')
        ch = chr(ord('A') + ((l_val - u_val) % 26))
        B[r][c] = ch

print("=== TABLERO DE BEAUFORT (M91 ^ dbbi en el Triángulo Superior) ===")
for r in range(14):
    row_str = " ".join(B[r])
    print(f"R{r:02d}: {row_str}")

print("\n--- Lectura de cada fila del Triángulo Superior ---")
for r in range(13):
    row_letters = "".join(B[r][c] for c in range(r + 1, 14))
    print(f"Fila {r:02d} (len {len(row_letters)}): {row_letters}")
