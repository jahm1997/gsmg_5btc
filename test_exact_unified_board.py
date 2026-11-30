dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diag = "FUBCDORA.LETHI"

# Construct 14x14 matrix
# Diagonal is at (i, i)
# Upper triangle (r < c): filled ROW-BY-ROW with M91!
# Lower triangle (r > c): filled COLUMN-BY-COLUMN with dbbi!

M = [["" for _ in range(14)] for _ in range(14)]

for i in range(14):
    M[i][i] = diag[i]

# Fill upper row-by-row with M91
idx_m = 0
for r in range(14):
    for c in range(r + 1, 14):
        M[r][c] = m91[idx_m]
        idx_m += 1

# Fill lower column-by-column with dbbi
idx_d = 0
for c in range(13):
    for r in range(c + 1, 14):
        M[r][c] = dbbi[idx_d]
        idx_d += 1

print(f"Filled M91: {idx_m}/91, Filled dbbi: {idx_d}/91")

# Print the matrix row by row
latex_lines = []
for r in range(14):
    row_str = " ".join([f"\\mathbf{{{M[r][c]}}}" if r == c else M[r][c] for c in range(14)])
    latex_lines.append(row_str)
    print(f"R{r:02d}: " + "".join(M[r]))

print("\n--- LATEX MATRIX ---")
print("\\begin{pmatrix}")
print(" \\\\\n".join(latex_lines))
print("\\end{pmatrix}")
