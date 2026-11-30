p1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
abba2 = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
p2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

print("len(p1):", len(p1))
print("len(abba2):", len(abba2))
print("len(p2):", len(p2))
print("Total:", len(p1) + len(abba2) + len(p2))

# What is p1 + p2 in Base64?
import base64
print("p1 ends with:", p1[-1])
print("If p1 is 64 chars without trailing z:", p1[:-1])
print("Can p1[:-1] + p2 decode Base64?:")
try:
    dec = base64.b64decode(p1[:-1] + p2)
    print("Decoded len:", len(dec))
    print("Salt:", dec[8:16].hex())
except Exception as e:
    print("Error:", e)

print("Can p1 + p2 decode Base64?:")
try:
    dec2 = base64.b64decode(p1 + p2)
    print("Decoded len:", len(dec2))
except Exception as e:
    print("Error:", e)
