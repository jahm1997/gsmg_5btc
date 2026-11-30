import hashlib, base64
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

# Las 11 letras de dbbi en las celdas del conejo:
s_conejo = "bihbefdbcbe"
s_nums = "29825642325"
mask_primes = "10011001111"

candidates = set()
for s in [s_conejo, s_nums, mask_primes]:
    candidates.add(s)
    candidates.add(s.upper())
    candidates.add(hashlib.sha256(s.encode()).hexdigest())
    candidates.add(hashlib.sha256(s.upper().encode()).hexdigest())

# Con enter, thispassword, matrixsumlist
for s in [s_conejo, s_nums]:
    for w in ["enter", "thispassword", "yinyang", "matrixsumlist"]:
        candidates.add(f"{s}{w}")
        candidates.add(f"{w}{s}")
        candidates.add(hashlib.sha256(f"{s}{w}".encode()).hexdigest())

print(f"Total candidatos Exp 139: {len(candidates)}")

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
                        print(f"Cand: {cand}")
                        print(f"Plaintext: {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 139 finalizado. Total hits: {hits}")

