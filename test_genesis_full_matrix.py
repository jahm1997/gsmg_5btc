dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diag1 = "FUBCDORA.LETHI"
row2_sad = "NGKYMVPS.JQZXW"

lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]
diag_coords = [(r, c) for r in range(14) for c in range(14) if r == c]

grid = {}
for i, coord in enumerate(lower_coords):
    grid[coord] = dbbi[i]

for i, coord in enumerate(diag_coords):
    grid[coord] = diag1[i]

for i, coord in enumerate(upper_coords):
    grid[coord] = M91[i]

# Print the full 14x14 grid
print("Full 14x14 Matrix:")
for r in range(14):
    row_chars = "".join(grid[(r, c)] for c in range(14))
    print(f"Row {r:02d}: {row_chars}")

# Anti-diagonal (r + c = 13)
anti_diag = "".join(grid[(i, 13 - i)] for i in range(14))
print(f"\nAnti-diagonal (r + c = 13): {anti_diag}")

# What if anti-diagonal is row2_sad?
print(f"Row 2 Sad Board:           {row2_sad}")

# Check intersections between main diagonal (r=c) and anti-diagonal (r+c=13):
# In 14x14, r=c and r+c=13 => 2r=13 (no integer solution!)
# Center is between r=6 and r=7: (6, 6), (6, 7), (7, 6), (7, 7)!
center_2x2 = [
    grid[(6, 6)], grid[(6, 7)],
    grid[(7, 6)], grid[(7, 7)]
]
print(f"Center 2x2: (6,6)='{center_2x2[0]}', (6,7)='{center_2x2[1]}', (7,6)='{center_2x2[2]}', (7,7)='{center_2x2[3]}'")
