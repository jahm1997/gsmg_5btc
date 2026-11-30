# Check how many cells in 14x14 grid have (r - c) % 4 == 3
total_mod4_cells = []
lower_mod4 = []
upper_mod4 = []
diag_mod4 = []

for r in range(14):
    for c in range(14):
        if (r - c) % 4 == 3:
            total_mod4_cells.append((r, c))
            if r > c:
                lower_mod4.append((r, c))
            elif r < c:
                upper_mod4.append((r, c))
            else:
                diag_mod4.append((r, c))

print(f"Total cells in 14x14 with (r - c) % 4 == 3: {len(total_mod4_cells)}")
print(f"  In Lower (Yin): {len(lower_mod4)}")
print(f"  In Upper (Yang): {len(upper_mod4)}")
print(f"  In Diag: {len(diag_mod4)}")
