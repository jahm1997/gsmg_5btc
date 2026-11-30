row1 = "FUBCDORALETHI" # strip '.' -> 13 letters or keep '.' -> 14
row2 = "NGKYMVPSJQZXW"

# With 14 chars (with '.' at index 8):
r1_14 = "FUBCDORA.LETHI"
r2_14 = "NGKYMVPS.JQZXW"

# Diff for the 8 chess columns (0..7):
diff_chess_1 = "".join(chr(ord('a') + (ord(r1_14[i]) - ord(r2_14[i])) % 26) for i in range(8))
diff_chess_2 = "".join(chr(ord('a') + (ord(r2_14[i]) - ord(r1_14[i])) % 26) for i in range(8))
sum_chess = "".join(chr(ord('a') + (ord(r1_14[i]) - ord('A') + ord(r2_14[i]) - ord('A')) % 26) for i in range(8))

print("Chess columns (0..7):")
print(f"  Row 1 (a..h): {r1_14[:8]}")
print(f"  Row 2 (a..h): {r2_14[:8]}")
print(f"  Diff (R1 - R2): {diff_chess_1}")
print(f"  Diff (R2 - R1): {diff_chess_2}")
print(f"  Sum  (R1 + R2): {sum_chess}")

# Right columns (9..13):
diff_right_1 = "".join(chr(ord('a') + (ord(r1_14[i]) - ord(r2_14[i])) % 26) for i in range(9, 14))
diff_right_2 = "".join(chr(ord('a') + (ord(r2_14[i]) - ord(r1_14[i])) % 26) for i in range(9, 14))
sum_right = "".join(chr(ord('a') + (ord(r1_14[i]) - ord('A') + ord(r2_14[i]) - ord('A')) % 26) for i in range(9, 14))

print("\nRight columns (9..13):")
print(f"  Row 1: {r1_14[9:]}")
print(f"  Row 2: {r2_14[9:]}")
print(f"  Diff (R1 - R2): {diff_right_1}")
print(f"  Diff (R2 - R1): {diff_right_2}")
print(f"  Sum  (R1 + R2): {sum_right}")

# Full 13-letter diff (without '.'):
diff_full_1 = "".join(chr(ord('a') + (ord(c1) - ord(c2)) % 26) for c1, c2 in zip(row1, row2))
diff_full_2 = "".join(chr(ord('a') + (ord(c2) - ord(c1)) % 26) for c1, c2 in zip(row1, row2))
sum_full = "".join(chr(ord('a') + (ord(c1) - ord('A') + ord(c2) - ord('A')) % 26) for c1, c2 in zip(row1, row2))

print("\nFull 13-letter (without '.'):")
print(f"  Diff (R1 - R2): {diff_full_1}")
print(f"  Diff (R2 - R1): {diff_full_2}")
print(f"  Sum  (R1 + R2): {sum_full}")
