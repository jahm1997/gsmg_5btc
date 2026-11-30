import base64

b1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
b2_b64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

b1 = base64.b64decode(b1_b64)
b2 = base64.b64decode(b2_b64)

print(f"Blob 1 len: {len(b1)} bytes -> {b1.hex()}")
print(f"Blob 2 len: {len(b2)} bytes -> {b2.hex()}")

combined_b64 = b1_b64 + b2_b64
combined = base64.b64decode(combined_b64)
print(f"Combined base64 decode len: {len(combined)} bytes -> {combined.hex()}")
print(f"b1 + b2 len: {len(b1 + b2)} bytes")
print(f"Is b1 + b2 == combined? {b1 + b2 == combined}")
