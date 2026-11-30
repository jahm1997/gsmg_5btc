abba2 = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
print("len(abba2):", len(abba2))

# How does abba2 decode to enter?
# Let's test a=0, b=1 and chunks of 8 bits:
bits_01 = "".join('0' if c == 'a' else '1' for c in abba2)
print("bits (a=0, b=1):", bits_01)

# Chunks of 8:
for i in range(0, len(bits_01), 8):
    byte_str = bits_01[i:i+8]
    val = int(byte_str, 2)
    print(f"Byte {i//8}: {byte_str} = {val} ('{chr(val)}')")

# Reverse: a=1, b=0:
bits_10 = "".join('1' if c == 'a' else '0' for c in abba2)
print("\nbits (a=1, b=0):", bits_10)
for i in range(0, len(bits_10), 8):
    byte_str = bits_10[i:i+8]
    val = int(byte_str, 2)
    print(f"Byte {i//8}: {byte_str} = {val} ('{chr(val)}')")
