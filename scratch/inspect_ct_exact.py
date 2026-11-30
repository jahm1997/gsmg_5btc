import base64

with open(r'./ct_salphaseion.txt', 'r', encoding='utf-8') as f:
    s_salph = f.read().strip()

with open(r'./ct_p32_trailing.txt', 'r', encoding='utf-8') as f:
    s_p32 = f.read().strip()

b_salph = base64.b64decode(s_salph)
b_p32 = base64.b64decode(s_p32)

print("=== DECODED BASE64 ===")
print("SALPHASEION:")
print("  Total binary bytes:", len(b_salph))
print("  Starts with:", b_salph[:8])
print("  Salt hex:", b_salph[8:16].hex())
print("  CT bytes:", len(b_salph[16:]))
print("  Full binary hex:", b_salph.hex())

print("\nP32 TRAILING:")
print("  Total binary bytes:", len(b_p32))
print("  Starts with:", b_p32[:8])
print("  Salt hex:", b_p32[8:16].hex())
print("  CT bytes:", len(b_p32[16:]))
print("  Full binary hex:", b_p32.hex())
