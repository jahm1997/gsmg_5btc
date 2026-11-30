import os, base64, hashlib, itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Load targets
targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])
            print(f"Loaded {name}: salt={blob[8:16].hex()}, ct_len={len(blob[16:])}")

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def is_valid_wif(s):
    try:
        # Base58 check for Bitcoin WIF (starts with 5, K, L and length 51-52)
        if len(s) in (51, 52) and s[0] in ('5', 'K', 'L'):
            return True
    except Exception:
        pass
    return False

hits = []

def test_candidate(cand, label=""):
    if not cand: return
    # cand can be str or bytes
    cand_bytes = cand.encode('utf-8') if isinstance(cand, str) else cand
    cand_str = cand if isinstance(cand, str) else cand.decode('latin1', errors='ignore')
    
    # Forms to test:
    # 1. literal
    # 2. sha256(literal) as hex string
    # 3. md5(literal) as hex string
    # 4. literal.lower() and literal.upper()
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.extend([cand.lower().encode(), cand.upper().encode()])
        h_sha = hashlib.sha256(cand.encode()).hexdigest().encode()
        forms.append(h_sha)
        h_md5 = hashlib.md5(cand.encode()).hexdigest().encode()
        forms.append(h_md5)
    else:
        h_sha = hashlib.sha256(cand).hexdigest().encode()
        forms.append(h_sha)

    # Also test as raw 32-byte key if length == 32
    raw_keys = []
    if len(cand_bytes) == 32:
        raw_keys.append(cand_bytes)
    if len(cand_bytes) == 64:
        try:
            raw_keys.append(bytes.fromhex(cand_str))
        except Exception:
            pass

    for tname, (salt, ct) in targets.items():
        # A) EVP passphrase mode
        for pw in forms:
            for md in ("md5", "sha256"):
                try:
                    k, iv = evp(pw, salt, 32, 16, md)
                    dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT on {tname} (EVP {md}) | label: {label} | pw: {pw[:30]!r} | ratio: {ratio:.1%}"
                        print(">>>", hit_info)
                        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
                            print(f"    PLAINTEXT: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

        # B) Raw key mode (with IV=salt*2 or IV=0 or IV=salt)
        for rk in raw_keys:
            for iv in [b"\x00"*16, salt*2, salt + salt[::-1]]:
                try:
                    dec = Cipher(algorithms.AES(rk), modes.CBC(iv), backend=default_backend()).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT on {tname} (RAW KEY) | label: {label} | ratio: {ratio:.1%}"
                        print(">>>", hit_info)
                        if ratio > 0.65:
                            print(f"    PLAINTEXT: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("Test harness initialized successfully.")

