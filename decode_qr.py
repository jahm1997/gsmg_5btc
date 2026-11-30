import numpy as np

grid = np.loadtxt('puzzles/gsmg_5btc/qr_matrix_33x33.txt', dtype=int)
N = 33

# Create mask of function patterns (finder, timing, alignment, format)
is_func = np.zeros((N, N), dtype=bool)

# Finders + separators (8x8 at corners)
is_func[:9, :9] = True
is_func[:9, N-8:] = True
is_func[N-8:, :9] = True

# Timing patterns
is_func[6, :] = True
is_func[:, 6] = True

# Alignment pattern at (26, 26) (0-based) - in Version 4, alignment is at (26, 26)
is_func[24:29, 24:29] = True

# Dark module at (4*V + 9, 8) -> (25, 8)
is_func[25, 8] = True

# Unmask pattern 2: (c % 3 == 0)
unmasked = np.zeros((N, N), dtype=int)
for r in range(N):
    for c in range(N):
        if (c % 3) == 0:
            unmasked[r, c] = grid[r, c] ^ 1
        else:
            unmasked[r, c] = grid[r, c]

# Zigzag scan from bottom-right (col 32, 31) to left
# skipping col 6 (timing)
bits = []
c = N - 1
upward = True
while c > 0:
    if c == 6:
        c -= 1
        continue
    
    rows = range(N - 1, -1, -1) if upward else range(N)
    for r in rows:
        for col in (c, c - 1):
            if not is_func[r, col]:
                bits.append(unmasked[r, col])
    upward = not upward
    c -= 2

print(f'Total data+EC bits scanned: {len(bits)} (expected 100*8 = 800 bits)')

# Convert bits to bytes
codewords = []
for i in range(0, len(bits), 8):
    chunk = bits[i:i+8]
    if len(chunk) == 8:
        val = int(''.join(str(b) for b in chunk), 2)
        codewords.append(val)

print(f'Total codewords: {len(codewords)}')
print(f'First 20 codewords: {codewords[:20]}')

# Decode mode (first 4 bits)
mode_bits = bits[:4]
mode = int(''.join(str(b) for b in mode_bits), 2)
modes = {1: 'Numeric', 2: 'Alphanumeric', 4: 'Byte', 8: 'Kanji'}
print(f'Mode indicator: {mode_bits} = {mode} ({modes.get(mode, "Unknown")})')

if mode == 4: # Byte mode
    # In Version 4, Byte mode character count indicator is 8 bits
    count_bits = bits[4:12]
    char_count = int(''.join(str(b) for b in count_bits), 2)
    print(f'Byte mode length: {char_count} bytes')
    
    payload_bits = bits[12:12 + char_count * 8]
    payload_bytes = bytearray()
    for i in range(0, len(payload_bits), 8):
        b = int(''.join(str(x) for x in payload_bits[i:i+8]), 2)
        payload_bytes.append(b)
    print(f'Payload bytes: {bytes(payload_bytes)}')
    try:
        print(f'Decoded text: {payload_bytes.decode("utf-8")}')
    except Exception as e:
        print(f'Decode error: {e}')

elif mode == 2: # Alphanumeric mode
    count_bits = bits[4:13]
    char_count = int(''.join(str(b) for b in count_bits), 2)
    print(f'Alphanumeric length: {char_count} chars')
    ALPHANUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
    cur = 13
    res = ""
    for _ in range(char_count // 2):
        pair_val = int(''.join(str(x) for x in bits[cur:cur+11]), 2)
        res += ALPHANUM[pair_val // 45] + ALPHANUM[pair_val % 45]
        cur += 11
    if char_count % 2 == 1:
        single_val = int(''.join(str(x) for x in bits[cur:cur+6]), 2)
        res += ALPHANUM[single_val]
        cur += 6
    print(f'Decoded alphanumeric text: {res}')

elif mode == 1: # Numeric mode
    count_bits = bits[4:14]
    char_count = int(''.join(str(b) for b in count_bits), 2)
    print(f'Numeric length: {char_count} digits')
