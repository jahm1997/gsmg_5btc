with open('sopa_salphaseion_cruda.txt', 'r') as f:
    raw = f.read()

import re
# Look at the text between dbbi and faed:
print("First 250 chars of raw soup:")
print(raw[:250])

# How many 'a' and 'b' are there before faed?
m = re.search(r'dbbi(.*?)(faed.*)', raw)
if m:
    s = m.group(1)
    print("Between 'dbbi' and 'faed', length:", len(s))
    # where does pure a/b start?
    # Notice: the pure a/b chunk of matrixsumlist is 104 characters!
    # Let's find exactly where the 104 characters of matrixsumlist are:
    for i in range(len(s)):
        sub = s[i:i+104]
        if set(sub) <= {'a', 'b'} and len(sub) == 104:
            # Check if it decodes to matrixsumlist
            bits = sub.replace('a', '0').replace('b', '1')
            chars = "".join(chr(int(bits[j:j+8], 2)) for j in range(0, 104, 8))
            print(f"Match at offset {i}: decoded='{chars}'")
            print(f"Prefix before matrixsumlist (len={i}): {s[:i]}")
            print(f"Suffix after matrixsumlist (len={len(s)-i-104}): {s[i+104:]}")
