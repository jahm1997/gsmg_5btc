# Experimento 235: Alineación de los 104 dígitos de tail_64 con los 104 bits de abba1
# y derivación del valor ASCII de dbbi / yellowblueprimes

vic_alphabet = "FUBCDORA.LETHINGKYMVPS.JQZXW"

# Straddling checkerboard table:
# Letters in top row (len 8, no prefix):
# F: 0, U: 1, B: 2, C: 3, D: 4, O: 5, R: 6, A: 7
# Straddlers: 8 and 9 (represented by '.' in the VIC alphabet string)
# Row 8: L: 80, E: 81, T: 82, H: 83, I: 84, N: 85, G: 86, K: 87, Y: 88, M: 89
# Row 9: V: 90, P: 91, S: 92, J: 93, Q: 94, Z: 95, X: 96, W: 97

# Build direct char to VIC digits mapping:
top_row = "FUBCDORA" # digits 0..7
mid_row = "LETHINGKYM" # digits 80..89
bot_row = "VPSJQZXW"   # digits 90..97

vic_map = {}
for d, c in enumerate(top_row):
    vic_map[c] = str(d)
for d, c in enumerate(mid_row):
    vic_map[c] = f"8{d}"
for d, c in enumerate(bot_row):
    vic_map[c] = f"9{d}"

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()

# Convert tail_64 to VIC digits:
tail_digits = "".join(vic_map[c] for c in tail_64)
print(f"tail_64 length: {len(tail_64)}")
print(f"tail_digits length: {len(tail_digits)}")
print(f"tail_digits: {tail_digits}")

# abba1 from SalPhaseIon (104 characters):
abba1 = "abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa"
assert len(abba1) == 104
abba1_bits = "".join("0" if c == 'a' else '1' for c in abba1)
print(f"abba1_bits:  {abba1_bits}")

# Let's check operations between tail_digits (104 digits) and abba1_bits (104 bits):
# 1. Modulo 2 of digits XOR abba1_bits
digit_bits = "".join(str(int(d) % 2) for d in tail_digits)
xor_bits = "".join(str(int(digit_bits[i]) ^ int(abba1_bits[i])) for i in range(104))
print(f"digit_bits:  {digit_bits}")
print(f"xor_bits:    {xor_bits}")

# 104 bits = exactly 13 bytes!
bytes_xor = [int(xor_bits[i:i+8], 2) for i in range(0, 104, 8)]
print("XOR bits as bytes:", bytes_xor)
print("XOR bytes ASCII:  ", "".join(chr(b) if 32 <= b <= 126 else "." for b in bytes_xor))

# Modulo 10 add/sub:
add_mod10 = "".join(str((int(tail_digits[i]) + int(abba1_bits[i])) % 10) for i in range(104))
sub_mod10 = "".join(str((int(tail_digits[i]) - int(abba1_bits[i])) % 10) for i in range(104))
print(f"add_mod10:   {add_mod10}")
print(f"sub_mod10:   {sub_mod10}")

# Filter tail_digits by abba1_bits == '1' (or '0'):
filtered_1 = "".join(tail_digits[i] for i in range(104) if abba1_bits[i] == '1')
filtered_0 = "".join(tail_digits[i] for i in range(104) if abba1_bits[i] == '0')
print(f"filtered by 1 (count {len(filtered_1)}): {filtered_1}")
print(f"filtered by 0 (count {len(filtered_0)}): {filtered_0}")

