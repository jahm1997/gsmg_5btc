with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
dbbi = part0[:91]
faed = part0[91+104:91+104+570]

primes_map = {'b': '2', 'c': '3', 'e': '5', 'g': '7'}
all_map = {'a': '1', 'b': '2', 'c': '3', 'd': '4', 'e': '5', 'f': '6', 'g': '7', 'h': '8', 'i': '9'}

print("=== EXPERIMENTO REINSERTING THE PRIME BASICS / ZERO OUT ===")

# --- Caso 1: En dbbi, mantener primos (2,3,5,7) y pasar no-primos a 0 ---
dbbi_zero_out = "".join(primes_map.get(c, "0") for c in dbbi)
print(f"dbbi_zero_out (len {len(dbbi_zero_out)}): {dbbi_zero_out}")
val_dbbi_zero = int(dbbi_zero_out)
h_dbbi_zero = hex(val_dbbi_zero)[2:]
if len(h_dbbi_zero) % 2 != 0:
    h_dbbi_zero = "0" + h_dbbi_zero
print(f"dbbi_zero hex (len {len(h_dbbi_zero)//2} bytes): {h_dbbi_zero}")
b_dbbi_zero = bytes.fromhex(h_dbbi_zero)
print("dbbi_zero raw bytes:", b_dbbi_zero)
try:
    print("dbbi_zero ASCII:", b_dbbi_zero.decode("ascii"))
except Exception as e:
    print("dbbi_zero decode err:", e)

# --- Caso 2: En dbbi, mantener no-primos y pasar primos a 0 ---
dbbi_zero_primes = "".join("0" if c in primes_map else all_map[c] for c in dbbi)
print(f"\ndbbi_zero_primes (len {len(dbbi_zero_primes)}): {dbbi_zero_primes}")
val_dbbi_zp = int(dbbi_zero_primes)
h_dbbi_zp = hex(val_dbbi_zp)[2:]
if len(h_dbbi_zp) % 2 != 0:
    h_dbbi_zp = "0" + h_dbbi_zp
print(f"dbbi_zp hex: {h_dbbi_zp}")
print("dbbi_zp bytes:", bytes.fromhex(h_dbbi_zp))

# --- Caso 3: En faed, mantener primos (2,3,5,7) y pasar no-primos a 0 ---
faed_zero_out = "".join(primes_map.get(c, "0") for c in faed)
print(f"\nfaed_zero_out len: {len(faed_zero_out)}")
val_faed_zero = int(faed_zero_out)
h_faed_zero = hex(val_faed_zero)[2:]
if len(h_faed_zero) % 2 != 0:
    h_faed_zero = "0" + h_faed_zero
print(f"faed_zero hex (len {len(h_faed_zero)//2} bytes): {h_faed_zero[:64]}...{h_faed_zero[-32:]}")

# --- Caso 4: Cola de 32 de faed con zero-out ---
faed_32 = faed[-32:]
faed32_zero_out = "".join(primes_map.get(c, "0") for c in faed_32)
print(f"\nfaed_32 zero_out (len {len(faed32_zero_out)}): {faed32_zero_out}")
val_f32 = int(faed32_zero_out)
hf32 = hex(val_f32)[2:]
if len(hf32) % 2 != 0:
    hf32 = "0" + hf32
print(f"faed_32 hex (len {len(hf32)//2} bytes): {hf32}")
print("faed_32 bytes:", bytes.fromhex(hf32))
try:
    print("faed_32 ASCII:", bytes.fromhex(hf32).decode("ascii"))
except Exception as e:
    print("faed_32 decode err:", e)

# --- Caso 5: Exceso de 50 de faed con zero-out ---
faed_50 = faed[520:]
faed50_zero_out = "".join(primes_map.get(c, "0") for c in faed_50)
print(f"\nfaed_50 zero_out (len {len(faed50_zero_out)}): {faed50_zero_out}")
val_f50 = int(faed50_zero_out)
hf50 = hex(val_f50)[2:]
if len(hf50) % 2 != 0:
    hf50 = "0" + hf50
print(f"faed_50 hex (len {len(hf50)//2} bytes): {hf50}")
print("faed_50 bytes:", bytes.fromhex(hf50))
try:
    print("faed_50 ASCII:", bytes.fromhex(hf50).decode("ascii"))
except Exception as e:
    print("faed_50 decode err:", e)
