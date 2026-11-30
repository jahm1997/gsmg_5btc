import base64

part1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
part2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

# Try decoding part1 directly
try:
    d1 = base64.b64decode(part1)
    print("Part 1 decoded with z len:", len(d1))
    print("Part 1 decoded magic:", d1[:8])
    print("Part 1 decoded salt:", d1[8:16].hex())
    print("Part 1 remaining ciphertext len:", len(d1[16:]))
except Exception as e:
    print("Part 1 error:", e)

# Try decoding part2 directly
try:
    d2 = base64.b64decode(part2)
    print("Part 2 decoded len:", len(d2))
except Exception as e:
    print("Part 2 error:", e)

# Combined part1 + part2
combined = part1 + part2
d_comb = base64.b64decode(combined)
print("Combined len:", len(d_comb))
print("Combined ciphertext len:", len(d_comb[16:]))

