import base64
import hashlib
from Crypto.Cipher import AES

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# 1. Reconstruct dbbi + faed
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

total_str = dbbi + faed
assert len(total_str) == 661, f"Expected 661, got {len(total_str)}"

# Prime positions (1-indexed: 2, 3, 5, 7, 11, ... up to 661)
prime_chars = [total_str[p - 1] for p in range(1, 662) if is_prime(p)]
assert len(prime_chars) == 121, f"Expected 121 prime chars, got {len(prime_chars)}"

grid_11x11 = [prime_chars[i*11:(i+1)*11] for i in range(11)]

print("=== MATRIZ 11x11 DE CARACTERES PRIMOS ===")
for r in grid_11x11:
    print(" ".join(r))

# Define binary filters
# a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=8, i=9
filters = {
    # 1. Par vs Impar
    "par_1_impar_0": lambda c: 1 if (ord(c) - 96) % 2 == 0 else 0,
    "impar_1_par_0": lambda c: 1 if (ord(c) - 96) % 2 != 0 else 0,
    
    # 2. Vocales vs Consonantes
    "vocal_1_cons_0": lambda c: 1 if c in "aei" else 0,
    "cons_1_vocal_0": lambda c: 1 if c not in "aei" else 0,
    
    # 3. Primos vs Compuestos (en a=1..i=9: 2,3,5,7 son b,c,e,g)
    "primo_1_comp_0": lambda c: 1 if c in "bceg" else 0,
    "comp_1_primo_0": lambda c: 1 if c not in "bceg" else 0,
    
    # 4. Umbral Alto / Bajo
    "alto_1_bajo_0": lambda c: 1 if ord(c) - 96 > 5 else 0, # f,g,h,i
    "bajo_1_alto_0": lambda c: 1 if ord(c) - 96 <= 5 else 0,
    
    # 5. Letra individual activada
    "solo_g": lambda c: 1 if c == 'g' else 0,
    "solo_b": lambda c: 1 if c == 'b' else 0,
    "solo_d": lambda c: 1 if c == 'd' else 0,
    "solo_f": lambda c: 1 if c == 'f' else 0,
}

print("\n=== RENDERIZADO VISUAL DE MAPAS DE BITS ===")
bitstrings = {}
for fname, ffunc in filters.items():
    bits = [ffunc(c) for c in prime_chars]
    bstr = "".join(str(b) for b in bits)
    bitstrings[fname] = bstr
    
    print(f"\n--- Filtro: {fname} (total 1s: {sum(bits)}) ---")
    for r in range(11):
        row_bits = bits[r*11:(r+1)*11]
        print("".join("██" if b == 1 else "  " for b in row_bits))

# Now test if the bitstrings convert to ASCII text, Hex, or decrypt OpenSSL!
# 121 bits: 15 bytes * 8 = 120 bits (1 bit leftover)
# Or read in spiral CCW / CW!
def evp(passphrase_bytes, salt, md='md5'):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.new(md, prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(raw_ct, passphrase, md='md5'):
    if len(raw_ct) < 16 or raw_ct[:8] != b'Salted__':
        return None
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
    if isinstance(passphrase, str):
        passphrase_bytes = passphrase.encode('utf-8')
    else:
        passphrase_bytes = passphrase
    key, iv = evp(passphrase_bytes, salt, md)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt[-pad:] == bytes([pad]) * pad:
            return pt[:-pad]
    return None

def printable_ratio(b):
    if not b:
        return 0.0
    return sum(1 for c in b if 32 <= c <= 126 or c in (9, 10, 13)) / len(b)

targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

# Test candidates from bitstrings
candidates = set()
for fname, bstr in bitstrings.items():
    candidates.add(bstr)
    # 15 bytes
    bytes_15 = bytes(int(bstr[i:i+8], 2) for i in range(0, 120, 8))
    candidates.add(bytes_15.hex())
    pr = printable_ratio(bytes_15)
    if pr > 0.5:
        print(f"[!] High ASCII printable on {fname}: {bytes_15}")
    
    # Also 15 bytes ignoring the first bit (bits 1..121)
    bytes_15_shift = bytes(int(bstr[i:i+8], 2) for i in range(1, 121, 8))
    candidates.add(bytes_15_shift.hex())

print(f"\nTotal password candidates from binary gates: {len(candidates)}")

hits = 0
for cand in list(candidates):
    b = cand.encode('utf-8')
    variations = [
        cand,
        hashlib.sha256(b).hexdigest(),
        hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()
    ]
    for v in variations:
        for md in ['md5', 'sha256']:
            for tname, raw_ct in targets.items():
                res = decrypt_openssl(raw_ct, v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ ¡CANDADO ABIERTO! ★★★] Target: {tname} | KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext ({len(res)}B): {res[:300]}")
                        hits += 1

print(f"Fin de escaneo. Aciertos: {hits}")

