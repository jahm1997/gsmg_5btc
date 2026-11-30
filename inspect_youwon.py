m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
diag = "FUBCDORA.LETHI"

M = [["" for _ in range(14)] for _ in range(14)]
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

pairs = []
for r in range(14):
    for c in range(r + 1, 14):
        u = M[r][c]
        l = M[c][r]
        pairs.append((r, c, u, l))

beau = []
for r, c, u, l in pairs:
    u_val = ord(u.upper()) - ord('A')
    l_val = ord(l.lower()) - ord('a')
    ch = chr(ord('A') + ((l_val - u_val) % 26))
    beau.append(ch)

beau_str = "".join(beau)
pos = beau_str.find("YOUWON")
print("Position of YOUWON:", pos)
for k in range(pos, pos + 6):
    r, c, u, l = pairs[k]
    print(f"Index {k}: ({r:02d}, {c:02d}) -> M91='{u}', dbbi='{l}', Beaufort='{beau[k]}'")

pos_desk = beau_str.find("DESK")
print("\nPosition of DESK:", pos_desk)
for k in range(pos_desk, pos_desk + 4):
    r, c, u, l = pairs[k]
    print(f"Index {k}: ({r:02d}, {c:02d}) -> M91='{u}', dbbi='{l}', Beaufort='{beau[k]}'")
