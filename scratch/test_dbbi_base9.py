dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabeabb"
print("len dbbi:", len(dbbi))

# Test 1: a=0..i=8
val_0 = 0
for c in dbbi:
    val_0 = val_0 * 9 + (ord(c) - ord('a'))

h0 = hex(val_0)[2:]
if len(h0) % 2 != 0: h0 = '0' + h0
b0 = bytes.fromhex(h0)
print(f"Base 9 (a=0..i=8): hex len={len(h0)} ({len(b0)} bytes)")
print("  Hex:", h0)
try:
    print("  ASCII:", b0.decode('ascii'))
except Exception:
    print("  Raw:", b0)

# Test 2: a=1..i=9
val_1 = 0
for c in dbbi:
    val_1 = val_1 * 9 + (ord(c) - ord('a') + 1)

h1 = hex(val_1)[2:]
if len(h1) % 2 != 0: h1 = '0' + h1
b1 = bytes.fromhex(h1)
print(f"\nBase 9 (a=1..i=9): hex len={len(h1)} ({len(b1)} bytes)")
print("  Hex:", h1)
try:
    print("  ASCII:", b1.decode('ascii'))
except Exception:
    print("  Raw:", b1)
