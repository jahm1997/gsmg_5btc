import hashlib, base64
from Crypto.Cipher import AES

dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print(f"dbbi length: {len(dbbi_str)}")

# Coordinates of the 12 colored cells in Upper Triangle:
upper_coords = [
    (0, 5),   # URL[ 0] = 'g' (Blue)
    (0, 13),  # URL[ 1] = 's' (Yellow)
    (1, 2),   # URL[ 2] = 'm' (Blue)
    (1, 10),  # URL[ 3] = 'g' (Blue)
    (2, 7),   # URL[ 4] = '.' (Blue)
    (3, 4),   # URL[ 5] = 'i' (Blue)
    (4, 9),   # URL[ 7] = '/' (Yellow)
    (5, 6),   # URL[ 8] = 't' (Yellow)
    (5, 10),  # URL[ 9] = 'h' (Yellow)
    (6, 11),  # URL[11] = 's' (Yellow)
    (7, 12),  # URL[13] = 'e' (Yellow)
    (8, 13),  # URL[15] = 'i' (Blue)
]

# Coordinates of the 12 colored cells in Lower Triangle:
lower_coords = [
    (4, 1),   # URL[ 6] = 'o' (Blue)
    (6, 3),   # URL[10] = 'e' (Blue)
    (7, 0),   # URL[12] = 'e' (Blue)
    (8, 5),   # URL[14] = 'd' (Blue)
    (9, 2),   # URL[16] = 's' (Blue)
    (9, 6),   # URL[17] = 'p' (Yellow)
    (10, 7),  # URL[18] = 'l' (Yellow)
    (11, 8),  # URL[19] = 'a' (Blue)
    (12, 1),  # URL[20] = 'n' (Blue)
    (12, 9),  # URL[21] = 't' (Yellow)
    (13, 2),  # URL[22] = 'e' (Blue)
    (13, 10), # URL[23] = 'd' (Blue)
]

# 1. Fill Upper Triangle ROW BY ROW (r=0..12, c=r+1..13)
grid_upper_row = {}
idx = 0
for r in range(14):
    for c in range(r + 1, 14):
        grid_upper_row[(r, c)] = dbbi_str[idx]
        idx += 1

chars_upper_row = "".join(grid_upper_row[coord] for coord in upper_coords)
print(f"\n1. dbbi row-by-row extracted at 12 upper coords: '{chars_upper_row}'")

# 2. Fill Upper Triangle COL BY COL (c=1..13, r=0..c-1)
grid_upper_col = {}
idx = 0
for c in range(1, 14):
    for r in range(0, c):
        grid_upper_col[(r, c)] = dbbi_str[idx]
        idx += 1

chars_upper_col = "".join(grid_upper_col[coord] for coord in upper_coords)
print(f"2. dbbi col-by-col extracted at 12 upper coords: '{chars_upper_col}'")

# Now Lower Triangle using lower_digits (agda + cfob):
agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
lower_str = (agda_str + cfob_str)[:91]

# Fill Lower Triangle ROW BY ROW (r=1..13, c=0..r-1)
grid_lower_row = {}
idx = 0
for r in range(1, 14):
    for c in range(0, r):
        grid_lower_row[(r, c)] = lower_str[idx]
        idx += 1

chars_lower_row = "".join(grid_lower_row[coord] for coord in lower_coords)
print(f"3. lower row-by-row extracted at 12 lower coords: '{chars_lower_row}'")

# Fill Lower Triangle COL BY COL (c=0..12, r=c+1..13)
grid_lower_col = {}
idx = 0
for c in range(0, 13):
    for r in range(c + 1, 14):
        grid_lower_col[(r, c)] = lower_str[idx]
        idx += 1

chars_lower_col = "".join(grid_lower_col[coord] for coord in lower_coords)
print(f"4. lower col-by-col extracted at 12 lower coords: '{chars_lower_col}'")

# Convert extracted letters to digits (a=1..i=9, o=0)
mapping = {chr(ord('a')+i): str(i+1) for i in range(9)}
mapping['o'] = '0'

for name, s in [
    ("upper_row", chars_upper_row),
    ("upper_col", chars_upper_col),
    ("lower_row", chars_lower_row),
    ("lower_col", chars_lower_col),
]:
    digits = "".join(mapping[c] for c in s)
    try:
        n = int(digits)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = "0" + h
        ascii_txt = bytes.fromhex(h).decode('latin1', 'replace')
        print(f"  {name}: digits={digits} -> hex={h} -> ascii='{ascii_txt}'")
    except Exception as e:
        print(f"  {name}: digits={digits} -> error {e}")

