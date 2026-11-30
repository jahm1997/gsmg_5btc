import string

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
primes_24 = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]
genesis_colors_24 = 'BBBBYBBBYYBBBBYBBYYBYYBY'

base_map = {'o': '0'}
for i in range(1, 10):
    base_map[chr(ord('a') + i - 1)] = str(i)

def decode_digits_to_ascii(dig_str):
    try:
        n = int(dig_str)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = '0' + h
        b = bytes.fromhex(h)
        printable = sum(1 for byte in b if 32 <= byte <= 126)
        ratio = printable / len(b)
        text = ''.join([chr(byte) if 32 <= byte <= 126 else '.' for byte in b])
        return ratio, text, b
    except Exception as e:
        return 0, '', b''

print("=== HIPÓTESIS DE ZERO-OUT SOBRE DBBI ===")

# H1: Non-primes zeroed out ({a, d, f, h, i} -> 0)
digs_h1 = ''.join([base_map[c] if c in ('b', 'c', 'e', 'g') else '0' for c in dbbi])
r1, t1, _ = decode_digits_to_ascii(digs_h1)
print(f"H1 (Non-primes -> 0):     ratio={r1:.2f} | text=\"{t1}\"")

# H2: Primes zeroed out ({b, c, e, g} -> 0)
digs_h2 = ''.join(['0' if c in ('b', 'c', 'e', 'g') else base_map[c] for c in dbbi])
r2, t2, _ = decode_digits_to_ascii(digs_h2)
print(f"H2 (Primes -> 0):         ratio={r2:.2f} | text=\"{t2}\"")

# H3: Matrixsumlist mask (35 zeros zeroed out)
m_str = 'matrixsumlist'
m_bytes = m_str.encode('ascii')
m_bits_91 = ''
for b_val in m_bytes:
    bits = bin(b_val)[2:].zfill(8)
    m_bits_91 += bits[1:]

digs_h3 = ''.join([base_map[dbbi[i]] if m_bits_91[i] == '1' else '0' for i in range(91)])
r3, t3, _ = decode_digits_to_ascii(digs_h3)
print(f"H3 (M91 mask -> 0):       ratio={r3:.2f} | text=\"{t3}\"")

# H4: Yellow positions in 24 primes zeroed out
yellow_primes = [primes_24[i] for i in range(24) if genesis_colors_24[i] == 'Y']
digs_h4 = list(''.join(base_map[c] for c in dbbi))
for yp in yellow_primes:
    digs_h4[yp - 1] = '0'
r4, t4, _ = decode_digits_to_ascii(''.join(digs_h4))
print(f"H4 (Yellow primes -> 0):  ratio={r4:.2f} | text=\"{t4}\"")

# H5: Discordant 6 zeroed out
disc_primes = [3, 7, 13, 23, 73, 79]
digs_h5 = list(''.join(base_map[c] for c in dbbi))
for dp in disc_primes:
    digs_h5[dp - 1] = '0'
r5, t5, _ = decode_digits_to_ascii(''.join(digs_h5))
print(f"H5 (6 discordantes -> 0): ratio={r5:.2f} | text=\"{t5}\"")

# H6: Only prime positions kept, non-prime positions zeroed out!
# "pi(91) = 24 primes"
digs_h6 = list('0' * 91)
for p in primes_24:
    digs_h6[p - 1] = base_map[dbbi[p - 1]]
r6, t6, _ = decode_digits_to_ascii(''.join(digs_h6))
print(f"H6 (Only 24 primes kept): ratio={r6:.2f} | text=\"{t6}\"")

# H7: What if ONLY the 24 prime digits are converted (length 24)?
# 24 digits = ~10 bytes
digs_24 = ''.join([base_map[dbbi[p - 1]] for p in primes_24])
r7, t7, _ = decode_digits_to_ascii(digs_24)
print(f"H7 (Exact 24 primes dig): ratio={r7:.2f} | text=\"{t7}\"")

# H8: 18 surviving characters converted to digits!
surviving_18 = "bbbaegbhhfffccecia"
digs_18 = ''.join([base_map[c] for c in surviving_18])
r8, t8, _ = decode_digits_to_ascii(digs_18)
print(f"H8 (18 surviving dig):    ratio={r8:.2f} | text=\"{t8}\"")

