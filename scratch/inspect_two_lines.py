import base64

line1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
line2_b64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

b1 = base64.b64decode(line1_b64)
b2 = base64.b64decode(line2_b64)

print("Line 1 Base64 len:", len(line1_b64), "Decoded binary bytes:", len(b1))
print("  Starts with:", b1[:8])
print("  Salt:", b1[8:16].hex())
print("  Ciphertext bytes:", len(b1[16:]), "->", len(b1[16:])//16, "AES blocks")

print("\nLine 2 Base64 len:", len(line2_b64), "Decoded binary bytes:", len(b2))
print("  Ciphertext bytes:", len(b2), "->", len(b2)//16, "AES blocks")

# Notice: Line 1 has Salted__ header (16 bytes) + 32 bytes CT (2 blocks) = 48 bytes!
# Line 2 has NO header! It is 48 bytes (3 blocks) of raw ciphertext!
# Together: 32 bytes CT + 48 bytes CT = 80 bytes CT (5 blocks)!
