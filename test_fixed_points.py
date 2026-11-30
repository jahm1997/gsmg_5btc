# Fixed points where M91[r, c].lower() == dbbi[c, r].lower()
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

fixed_points = []
for r in range(14):
    for c in range(r + 1, 14):
        u = M[r][c].upper()
        l = M[c][r].lower()
        if ord(u) - ord('A') == ord(l) - ord('a'):
            fixed_points.append((r, c, u, l))

print(f"Total Fixed Points (where difference is 0 / 'A'): {len(fixed_points)}")
for r, c, u, l in fixed_points:
    print(f"  ({r:02d}, {c:02d}) -> M91='{u}' == dbbi='{l}'")
