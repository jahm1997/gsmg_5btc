import math, hashlib, base64
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
std_map = {chr(ord('a') + i): i + 1 for i in range(9)}

# 1. Coprimalidad gcd(d, index) == 1
coprime_chars_1 = [c for i, c in enumerate(dbbi, 1) if math.gcd(std_map[c], i) == 1]
non_coprime_chars_1 = [c for i, c in enumerate(dbbi, 1) if math.gcd(std_map[c], i) > 1]

# 2. Coprimalidad phi(91) = 72
phi91_chars = [c for i, c in enumerate(dbbi, 1) if math.gcd(i, 91) == 1]
non_phi91_chars = [c for i, c in enumerate(dbbi, 1) if math.gcd(i, 91) > 1]

# 3. Multiplos de 7 (13 letras) y Multiplos de 13 (7 letras)
m7_chars = [c for i, c in enumerate(dbbi, 1) if i % 7 == 0]
m13_chars = [c for i, c in enumerate(dbbi, 1) if i % 13 == 0]

strings_to_test = [
    ("coprimes_gcd", "".join(coprime_chars_1)),
    ("non_coprimes_gcd", "".join(non_coprime_chars_1)),
    ("phi91_72", "".join(phi91_chars)),
    ("non_phi91_19", "".join(non_phi91_chars)),
    ("m7_13chars", "".join(m7_chars)),
    ("m13_7chars", "".join(m13_chars)),
    ("m7_nums", "".join(str(std_map[c]) for c in m7_chars)),
    ("m13_nums", "".join(str(std_map[c]) for c in m13_chars)),
]

candidates = set()

for label, s in strings_to_test:
    candidates.add(s)
    candidates.add(s.lower())
    candidates.add(s.upper())
    # Hash sha256 (shabef)
    candidates.add(hashlib.sha256(s.encode()).hexdigest())
    candidates.add(hashlib.sha256(s.lower().encode()).hexdigest())
    candidates.add(hashlib.sha256(s.upper().encode()).hexdigest())
    
    # Primos a bits
    bits = "".join('1' if c in 'bceg' else '0' for c in s)
    candidates.add(bits)
    candidates.add(hashlib.sha256(bits.encode()).hexdigest())
    
    # Bytes directos de los bits
    if len(bits) % 8 == 0:
        b_raw = bytes(int(bits[i*8:(i+1)*8], 2) for i in range(len(bits)//8))
        candidates.add(b_raw.hex())
        candidates.add(hashlib.sha256(b_raw).hexdigest())

print(f"Total candidatos de la teoria de coprimos: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT VERIFICADO EN {tname} ({md}) ★★★]")
                        print(f"Cand: {cand[:80]}")
                        print(f"Plaintext: {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 138 finalizado. Total hits: {hits}")

