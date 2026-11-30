import json, os, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]
faed = d["faed"]

# Oracles
targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        import base64
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode() if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def test_pw(pw, label=""):
    pw_str = pw if isinstance(pw, str) else pw.decode('latin1', errors='ignore')
    if len(pw_str.strip()) < 3:
        return
    for tname, (salt, ct) in targets.items():
        for md in ("md5", "sha256"):
            for cand in [pw_str, pw_str.lower(), pw_str.upper(), hashlib.sha256(pw_str.encode()).hexdigest()]:
                try:
                    k, iv = evp(cand, salt, 32, 16, md)
                    dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
                        clean = pt[:-pad]
                        # check printable
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        print(f"!!! HIT PADDING on {tname} with {cand[:30]} ({label}) md={md} ratio={ratio:.2f}")
                        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
                            print(f"    PLAINTEXT: {clean[:80]}")
                except Exception:
                    pass

table_p32 = {
 '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
 '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
 '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}

# Also Naddiseo's variant with ZJQWX
table_alt = dict(table_p32)
table_alt.update({'45':'Z','46':'J','47':'Q','48':'W','49':'X'})

def decode_vic(s, strad, tbl):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in strad and i + 1 < len(s):
            out.append(tbl.get(s[i:i+2], '?'))
            i += 2
        else:
            out.append(tbl.get(c, '?'))
            i += 1
    return ''.join(out)

print("Starting sweep over straddles and permutations...")
# Mappings of 'abcdefghi'
# Case 1: a..i -> 0..8
# Case 2: a..i -> 1..9
# Case 3: permutations of the 2 straddles among a..i
import itertools

tested = 0
for base, m_type in [("012345678", "0..8"), ("123456789", "1..9")]:
    m = {c: base[i] for i, c in enumerate("abcdefghi")}
    for name, text in [("dbbi", dbbi), ("faed", faed)]:
        digs = ''.join(m[c] for c in text)
        # Try all pairs of straddles in base
        for s1, s2 in itertools.combinations(base, 2):
            for tbl, tname in [(table_p32, "p32"), (table_alt, "alt")]:
                res = decode_vic(digs, (s1, s2), tbl)
                test_pw(res, f"{name}_{m_type}_s({s1},{s2})_{tname}")
                tested += 1

print(f"Tested {tested} combinations directly against oracles.")

