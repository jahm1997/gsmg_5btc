import json

with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

dbbi = soup_data['dbbi']
M91 = 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'
assert len(dbbi) == 91 and len(M91) == 91

def spiral_ccw_rect(rows, cols, s):
    assert len(s) == rows * cols
    grid = [[s[r*cols + c] for c in range(cols)] for r in range(rows)]
    matrix = [row[:] for row in grid]
    out = []
    while matrix and matrix[0]:
        # 1. Down left column
        for r in range(len(matrix)):
            out.append(matrix[r][0])
        matrix = [row[1:] for row in matrix]
        if not matrix or not matrix[0]: break
        # 2. Right bottom row
        for c in range(len(matrix[-1])):
            out.append(matrix[-1][c])
        matrix = matrix[:-1]
        if not matrix or not matrix[0]: break
        # 3. Up right column
        for r in range(len(matrix)-1, -1, -1):
            out.append(matrix[r][-1])
        matrix = [row[:-1] for row in matrix]
        if not matrix or not matrix[0]: break
        # 4. Left top row
        for c in range(len(matrix[0])-1, -1, -1):
            out.append(matrix[0][c])
        matrix = matrix[1:]
    return "".join(out)

# Try CCW spiral on dbbi as 7x13 and 13x7
dbbi_7x13_ccw = spiral_ccw_rect(7, 13, dbbi)
dbbi_13x7_ccw = spiral_ccw_rect(13, 7, dbbi)

print("=== DBBI SPIRAL CCW READINGS ===")
print("dbbi 7x13 CCW: ", dbbi_7x13_ccw)
print("dbbi 13x7 CCW: ", dbbi_13x7_ccw)

# What if M91 is subtracted from the spiral readings?
diff_7x13 = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi_7x13_ccw, M91))
diff_13x7 = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi_13x7_ccw, M91))

print("\n=== DIFF WITH M91 (dbbi_spiral - M91 mod 26) ===")
print("Diff 7x13: ", diff_7x13)
print("Diff 13x7: ", diff_13x7)

# Check for words in diffs
words = ["you", "won", "vic", "desk", "jrk", "smg", "yin", "yang", "half", "lucy", "key", "btc"]
for name, d in [("Diff 7x13", diff_7x13), ("Diff 13x7", diff_13x7)]:
    print(name, [w for w in words if w in d])
