import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fname):
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_key(cand_str):
    candidates = [
        cand_str.encode("utf-8"),
        cand_str.lower().encode("utf-8"),
        cand_str.upper().encode("utf-8"),
        hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("utf-8"),
        hashlib.sha256(cand_str.encode("utf-8")).digest()
    ]
    for cand in candidates:
        for oname, (salt, ct) in oracles.items():
            for md in ['md5', 'sha256']:
                k, iv = evp_kdf(cand, salt, md)
                try:
                    pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                        plain = pt[:-pad]
                        print(f"🔥 [HIT {md.upper()}] Oracle: {oname} | Cand: {cand_str} | PT: {plain}")
                        return True
                except: pass
            if len(cand) in (16, 24, 32):
                for iv_opt in [bytes(16), salt + salt[:8]]:
                    try:
                        pt = AES.new(cand, AES.MODE_CBC, iv_opt[:16]).decrypt(ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                            plain = pt[:-pad]
                            print(f"🔥 [HIT Direct-AES] Oracle: {oname} | Cand: {cand_str} | PT: {plain}")
                            return True
                    except: pass
    return False

cands = [
    "DGITGUFECNETB",
    "EOSNAJ8KLPCJO",
    "TQODQCRSUJSDV",
    "9MLQMMDCKTDJR",
    "bgbiehebcgcf",
    "heigbefffgifa",
    "bgbiehebcgcfheigbefffgifa",
    "heigbefffgifabgbiehebcgcf",
    "dgitgufecnetb",
    "eosnaj8klpcjo",
    "cnqokrH0",
    "2qVi;R9g",
    "deaadaefgeabgaegggdiaehggcbgibaeceigdcgfgeggcehaah",
    "feaadiecahaeeaeeggcifegghedffaahceegfiifceigiediah"
]

print(f"Testing {len(cands)} candidates from Exp 237 against all 4 oracles...")
hits = 0
for c in cands:
    if test_key(c):
        hits += 1

print(f"Done. Hits: {hits}")

