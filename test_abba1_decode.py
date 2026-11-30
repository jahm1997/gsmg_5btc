import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
abba1 = soup["abba1"]

print("len(abba1):", len(abba1))

# Try a=0, b=1
bits_01 = "".join('0' if c == 'a' else '1' for c in abba1)
print("bits_01 len:", len(bits_01))

print("--- Testing a=0, b=1 ---")
for offset in range(8):
    b_slice = bits_01[offset:offset + (len(bits_01)-offset)//8*8]
    decoded = []
    for i in range(0, len(b_slice), 8):
        val = int(b_slice[i:i+8], 2)
        decoded.append(chr(val) if 32 <= val <= 126 else f"\\x{val:02x}")
    print(f"Offset {offset}: {''.join(decoded)}")

# Try a=1, b=0
bits_10 = "".join('1' if c == 'a' else '0' for c in abba1)
print("\n--- Testing a=1, b=0 ---")
for offset in range(8):
    b_slice = bits_10[offset:offset + (len(bits_10)-offset)//8*8]
    decoded = []
    for i in range(0, len(b_slice), 8):
        val = int(b_slice[i:i+8], 2)
        decoded.append(chr(val) if 32 <= val <= 126 else f"\\x{val:02x}")
    print(f"Offset {offset}: {''.join(decoded)}")
