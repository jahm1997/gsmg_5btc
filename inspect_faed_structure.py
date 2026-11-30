with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
faed = part0[91+104:91+104+570]

print("=== ANÁLISIS ESTRUCTURAL DE FAED (570) ===")
print("Longitud total faed:", len(faed))

faed_520 = faed[:520]
faed_50 = faed[520:]
print(f"\n1. faed[:520] (límite Satoshi MAX_SCRIPT_ELEMENT_SIZE): len={len(faed_520)}")
print(f"2. faed[520:] (exceso 50 BTC): len={len(faed_50)}")
print("faed_50:", faed_50)

# Cola de 32 caracteres (256 bits)
faed_tail32 = faed[-32:]
print(f"\n3. faed[-32:] (cola de 32 caracteres / 256 bits): len={len(faed_tail32)}")
print("faed_tail32:", faed_tail32)

# Cola de 24 caracteres (frontera 546 = 6 x 91)
faed_tail24 = faed[-24:]
print(f"\n4. faed[-24:] (cola de 24 caracteres / frontera 6x91): len={len(faed_tail24)}")
print("faed_tail24:", faed_tail24)

# Mapeo a números a=1..i=9
map_num = {c: str(ord(c) - ord('a') + 1) for c in "abcdefghi"}
tail32_digits = "".join(map_num[c] for c in faed_tail32)
print("\ntail32 como dígitos (a=1..i=9):", tail32_digits)
val32 = int(tail32_digits)
h32 = hex(val32)[2:]
print("tail32 hex:", h32)
if len(h32) % 2 != 0:
    h32 = "0" + h32
print("tail32 bytes len:", len(bytes.fromhex(h32)))
print("tail32 bytes:", bytes.fromhex(h32))

# faed_50 como dígitos
faed50_digits = "".join(map_num[c] for c in faed_50)
print("\nfaed_50 como dígitos:", faed50_digits)
val50 = int(faed50_digits)
h50 = hex(val50)[2:]
if len(h50) % 2 != 0:
    h50 = "0" + h50
print("faed_50 hex:", h50)
print("faed_50 bytes len:", len(bytes.fromhex(h50)))
print("faed_50 bytes:", bytes.fromhex(h50))
try:
    print("faed_50 ASCII:", bytes.fromhex(h50).decode("ascii"))
except Exception as e:
    print("faed_50 decode err:", e)
