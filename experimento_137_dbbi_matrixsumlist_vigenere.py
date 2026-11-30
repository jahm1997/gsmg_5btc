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

# Los 13 valores de dbbi
r13_msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
r13_lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
c13_msb = [59, 86, 82, 23, 126, 51, 127, 55, 85, 87, 108, 107, 117]
c13_lsb = [110, 53, 37, 116, 63, 102, 127, 118, 85, 117, 27, 107, 87]

msl_str = "matrixsumlist"
msl_ascii = [ord(c) for c in msl_str]
msl_nums = [int(c) for c in "6108766549978"] # primeros 13 dígitos de matrixsumlist (31 dígitos en total)

candidates = set()

for sname, svals in [('r13_msb', r13_msb), ('r13_lsb', r13_lsb), ('c13_msb', c13_msb), ('c13_lsb', c13_lsb)]:
    # 1. XOR con matrixsumlist
    xor_ascii = bytes([v ^ k for v, k in zip(svals, msl_ascii)])
    xor_nums = bytes([v ^ k for v, k in zip(svals, msl_nums)])
    
    # 2. Vigenere (suma y resta mod 128 o mod 256)
    sub_ascii = bytes([(v - k) % 128 for v, k in zip(svals, msl_ascii)])
    add_ascii = bytes([(v + k) % 128 for v, k in zip(svals, msl_ascii)])
    
    # 3. Beaufort: (k - v) % 128
    beau_ascii = bytes([(k - v) % 128 for v, k in zip(svals, msl_ascii)])
    
    for b_cand, label in [
        (xor_ascii, "xor_ascii"),
        (xor_nums, "xor_nums"),
        (sub_ascii, "sub_ascii"),
        (add_ascii, "add_ascii"),
        (beau_ascii, "beau_ascii")
    ]:
        try:
            s = b_cand.decode('ascii', errors='ignore')
            candidates.add(s)
            candidates.add(b_cand.hex())
            candidates.add(hashlib.sha256(b_cand).hexdigest())
            printable = sum(1 for b in b_cand if 32 <= b <= 126)
            if printable >= 10:
                print(f"[{sname} - {label}] Imprimible: {printable}/13: {s!r}")
        except:
            pass

print(f"\nTotal candidatos generados en Exp 137: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8', errors='ignore')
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

print(f"Experimento 137 finalizado. Total hits: {hits}")

