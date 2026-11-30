# Analisis de la matriz 14x14 enviada por el usuario
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diag = "FUBCDORA.LETHI"

matrix = [
    list("FINCASEYOUMANA"),
    list("dUGETOCRACKTHI"),
    list("bbBSTHEPRIVATE"),
    list("bigCKEYSBELONG"),
    list("ihghDTOHALFAND"),
    list("baehfOBETTERHA"),
    list("fbgedbRLFANDTH"),
    list("beebhbfAEYALSO"),
    list("hbbhbfbc.NEEDF"),
    list("ceehecebbLUNDS"),
    list("cibffceefgETOL"),
    list("bhbbfcgdbeTIV"),  # wait, row 11 in latex had: b h b b f c g d b i e T I V -> 11 lower + T I V = 14!
    list("ebgacggcfgeaHE"),
    list("geebdeifbebeI"),  # wait, row 13 in latex had: g e e b d b e i f b e b e I -> 13 lower + I = 14!
]

# Let's fix lengths from user's latex:
# Row 11: b h b b f c g d b i e (11) + T I V (3) = 14
# Row 12: e b g a c g g c f g e a (12) + H E (2) = 14
# Row 13: g e e b d b e i f b e b e (13) + I (1) = 14

matrix_fixed = [
    list("FINCASEYOUMANA"),
    list("dUGETOCRACKTHI"),
    list("bbBSTHEPRIVATE"),
    list("bigCKEYSBELONG"),
    list("ihghDTOHALFAND"),
    list("baehfOBETTERHA"),
    list("fbgedbRLFANDTH"),
    list("beebhbfAEYALSO"),
    list("hbbhbfbc.NEEDF"),
    list("ceehecebbLUNDS"),
    list("cibffceefgETOL"),
    list("bhbbfcgdbeiTIV"),
    list("ebgacggcfgeaHE"),
    list("geebdbeifbebeI")
]

for r_idx, r in enumerate(matrix_fixed):
    print(f"Row {r_idx:02d} (len {len(r)}): {''.join(r)}")

# Extract upper triangle (r < c)
upper = []
for r in range(14):
    for c in range(r + 1, 14):
        upper.append(matrix_fixed[r][c])
upper_str = "".join(upper)
print("\nUpper triangle:", upper_str)
print("Upper == M91?", upper_str == m91)

# Extract diagonal (r == c)
d_str = "".join([matrix_fixed[i][i] for i in range(14)])
print("Diagonal:", d_str)
print("Diagonal == diag?", d_str == diag)

# Extract lower triangle (r > c)
# Row by row:
lower_row = []
for r in range(1, 14):
    for c in range(r):
        lower_row.append(matrix_fixed[r][c])
lower_row_str = "".join(lower_row)
print("\nLower triangle (row-by-row):", lower_row_str)
print("Len lower_row:", len(lower_row_str))
print("Lower_row == dbbi?", lower_row_str == dbbi)

# Col by col:
lower_col = []
for c in range(13):
    for r in range(c + 1, 14):
        lower_col.append(matrix_fixed[r][c])
lower_col_str = "".join(lower_col)
print("\nLower triangle (col-by-col):", lower_col_str)
print("Len lower_col:", len(lower_col_str))
print("Lower_col == dbbi?", lower_col_str == dbbi)
