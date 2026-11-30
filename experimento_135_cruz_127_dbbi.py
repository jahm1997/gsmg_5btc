import json, hashlib, base64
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

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)
dbbi = d["dbbi"]

# Las dos lecturas de 13 grupos de 7 bits
rows13 = [dbbi[i*7:(i+1)*7] for i in range(13)]
rows7 = [dbbi[i*13:(i+1)*13] for i in range(7)]
cols13 = [''.join(rows7[r][c] for r in range(7)) for c in range(13)]

vals_r13_msb = [int(''.join('1' if ch in 'bceg' else '0' for ch in r), 2) for r in rows13]
vals_r13_lsb = [int(''.join('1' if ch in 'bceg' else '0' for ch in r)[::-1], 2) for r in rows13]

vals_c13_msb = [int(''.join('1' if ch in 'bceg' else '0' for ch in c), 2) for c in cols13]
vals_c13_lsb = [int(''.join('1' if ch in 'bceg' else '0' for ch in c)[::-1], 2) for c in cols13]

print("R13 MSB:", vals_r13_msb)
print("R13 LSB:", vals_r13_lsb)
print("C13 MSB:", vals_c13_msb)
print("C13 LSB:", vals_c13_lsb)

# Probar candidatos basados en la Cruz 127 y los 13 valores
candidates = set()

# 1. Secuencia de bytes directos
for name, seq in [
    ('r13_msb', vals_r13_msb),
    ('r13_lsb', vals_r13_lsb),
    ('c13_msb', vals_c13_msb),
    ('c13_lsb', vals_c13_lsb)
]:
    # Como string de números
    candidates.add("".join(str(x) for x in seq))
    candidates.add(",".join(str(x) for x in seq))
    candidates.add(" ".join(str(x) for x in seq))
    
    # Sin el elemento 127 (DEL)
    seq_no_del = [x for x in seq if x != 127]
    candidates.add("".join(str(x) for x in seq_no_del))
    candidates.add(",".join(str(x) for x in seq_no_del))
    candidates.add(" ".join(str(x) for x in seq_no_del))
    
    # Con el elemento 127 puesto a 0 (zeroed out)
    seq_zeroed = [0 if x == 127 else x for x in seq]
    candidates.add("".join(str(x) for x in seq_zeroed))
    candidates.add(",".join(str(x) for x in seq_zeroed))
    candidates.add(" ".join(str(x) for x in seq_zeroed))
    
    # Como bytes ASCII
    try:
        candidates.add(bytes(seq).decode('latin1'))
        candidates.add(bytes(seq_no_del).decode('latin1'))
        candidates.add(bytes(seq_zeroed).decode('latin1'))
    except:
        pass

# Hashes sha256 de todos ellos (shabef)
cands_with_sha = set(candidates)
for c in candidates:
    cands_with_sha.add(hashlib.sha256(c.encode('latin1', errors='ignore')).hexdigest())

print(f"Total candidatos de la Cruz de DBBI: {len(cands_with_sha)}")

hits = 0
for cand in cands_with_sha:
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
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Búsqueda finalizada. Total hits: {hits}")

