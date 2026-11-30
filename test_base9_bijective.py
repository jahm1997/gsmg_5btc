dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

# Calculo de Base-9 Biyectiva (a=1..i=9):
# n = sum(v * 9^k)
n_bij = 0
for char in dbbi:
    v = ord(char) - ord('a') + 1 # 1..9
    n_bij = n_bij * 9 + v

h_bij = hex(n_bij)[2:]
if len(h_bij) % 2 != 0: h_bij = '0' + h_bij
raw_bij = bytes.fromhex(h_bij)

print(f"=== DBBI EN BASE-9 BIYECTIVA (a=1..i=9) ===")
print(f"Entero n (digitos decimales): {len(str(n_bij))}")
print(f"Valor hex ({len(h_bij)} chars = {len(raw_bij)} bytes):\n{h_bij}")
print(f"\nBytes crudos (repr):\n{raw_bij}")
printable_bij = sum(1 for b in raw_bij if 32 <= b < 127) / len(raw_bij)
print(f"Ratio imprimible ASCII: {printable_bij:.2f}")

# Ahora al reves (Little-Endian / orden invertido de dbbi):
n_bij_rev = 0
for char in reversed(dbbi):
    v = ord(char) - ord('a') + 1
    n_bij_rev = n_bij_rev * 9 + v

h_bij_rev = hex(n_bij_rev)[2:]
if len(h_bij_rev) % 2 != 0: h_bij_rev = '0' + h_bij_rev
raw_bij_rev = bytes.fromhex(h_bij_rev)
print(f"\n=== DBBI EN BASE-9 BIYECTIVA (INVERSO) ===")
print(f"Valor hex:\n{h_bij_rev}")
print(f"Bytes crudos:\n{raw_bij_rev}")
print(f"Ratio imprimible: {sum(1 for b in raw_bij_rev if 32 <= b < 127)/len(raw_bij_rev):.2f}")

