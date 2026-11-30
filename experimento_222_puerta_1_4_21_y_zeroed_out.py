import hashlib, base64
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
}

b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
ORACLES["salph_line1"] = (raw_line1[8:16], raw_line1[16:])

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_pw(pw_bytes, desc=""):
    for oname, (salt, ct) in ORACLES.items():
        if len(ct) % 16 != 0: continue
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            except: continue
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower() or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

candidates = set()

print("=================================================================")
print("=== 1. ZEROED OUT DE 1 Y 9 EN YELLOWBLUEPRIMES ===")
print("=================================================================")
# Cadena base original: 51923711131723 (Yellow 5,19 + Blue 2,3,7,11,13,17,23)
yb_orig = "51923711131723"

# A. Eliminando 1 y 9 (dejando solo primos 2, 3, 5, 7)
yb_del = "".join(c for c in yb_orig if c in "2357")
# B. Reemplazando 1 y 9 por '0' ("zeroed out")
yb_zero = "".join(c if c in "2357" else "0" for c in yb_orig)

# En orden numerico creciente de primos: 2, 3, 5, 7, 11, 13, 17, 19, 23 -> 23571113171923
yb_sorted = "23571113171923"
yb_sorted_del = "".join(c for c in yb_sorted if c in "2357")
yb_sorted_zero = "".join(c if c in "2357" else "0" for c in yb_sorted)

print(f"Original              : {yb_orig}")
print(f"Eliminando 1 y 9      : {yb_del}")
print(f"Reemplazando 1 y 9->0 : {yb_zero}")
print(f"Sorted original       : {yb_sorted}")
print(f"Sorted del 1 y 9      : {yb_sorted_del}")
print(f"Sorted zero 1 y 9     : {yb_sorted_zero}")

yb_variants = [yb_orig, yb_del, yb_zero, yb_sorted, yb_sorted_del, yb_sorted_zero]

for yb in yb_variants:
    candidates.add((yb.encode(), f"yb_cand: {yb}"))
    candidates.add((hashlib.sha256(yb.encode()).hexdigest().encode(), f"sha(yb): {yb}"))

print("\n=================================================================")
print("=== 2. MÁSCARA 101010 (DECIMACIÓN PAR/IMPAR) SOBRE DBBI ===")
print("=================================================================")
dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

even_chars = dbbi[0::2] # Indices pares 0, 2, 4... (46 letras)
odd_chars = dbbi[1::2]  # Indices impares 1, 3, 5... (45 letras)

print(f"dbbi even (len {len(even_chars)}): {even_chars}")
print(f"dbbi odd  (len {len(odd_chars)} ): {odd_chars}")

# Probar encode_cfob inverso sobre even y odd:
for name, s in [("dbbi_even", even_chars), ("dbbi_odd", odd_chars)]:
    digits = "".join(str(ord(c) - ord('a') + 1) for c in s)
    n = int(digits)
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    raw = bytes.fromhex(h)
    printable = sum(1 for b in raw if 32 <= b < 127) / len(raw)
    ascii_clean = "".join(chr(b) if 32 <= b < 127 else '.' for b in raw)
    print(f"{name} encode_cfob: len={len(raw)}B, printable={printable:.2f} | ASCII: {ascii_clean[:40]}")
    candidates.add((s.encode(), name))
    candidates.add((digits.encode(), f"{name}_digits"))
    candidates.add((raw, f"{name}_raw"))
    candidates.add((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha({name})"))

# Mascara 101010 con '0' (poner en '0' pares o impares)
dbbi_mask_even0 = "".join('0' if i % 2 == 0 else str(ord(c) - ord('a') + 1) for i, c in enumerate(dbbi))
dbbi_mask_odd0  = "".join(str(ord(c) - ord('a') + 1) if i % 2 == 0 else '0' for i, c in enumerate(dbbi))

for name, dig_str in [("mask_even0", dbbi_mask_even0), ("mask_odd0", dbbi_mask_odd0)]:
    n = int(dig_str)
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    raw = bytes.fromhex(h)
    printable = sum(1 for b in raw if 32 <= b < 127) / len(raw)
    ascii_clean = "".join(chr(b) if 32 <= b < 127 else '.' for b in raw)
    print(f"{name}: len={len(raw)}B, printable={printable:.2f} | ASCII: {ascii_clean[:40]}")
    candidates.add((raw, f"{name}_raw"))
    candidates.add((dig_str.encode(), f"{name}_digits"))

print("\n=================================================================")
print("=== 3. LA 'OTRA PUERTA' EN {1}, {4}, {21} ===")
print("=================================================================")
url_24 = "gsmg.io/theseedisplanted"
# 1-indexed: 1, 4, 21
chars_1_4_21 = url_24[0] + url_24[3] + url_24[20]
print(f"URL chars at {{1, 4, 21}} (1-based): '{chars_1_4_21}'")
# 0-indexed: 1, 4, 21
chars_1_4_21_0 = url_24[1] + url_24[4] + url_24[21]
print(f"URL chars at {{1, 4, 21}} (0-based): '{chars_1_4_21_0}'")

# dbbi chars at {1, 4, 21}
dbbi_1_4_21 = dbbi[0] + dbbi[3] + dbbi[20]
print(f"dbbi chars at {{1, 4, 21}} (1-based): '{dbbi_1_4_21}'")

door_tokens = [
    "1,4,21", "1 4 21", "1421", "2141", "{1},{4},{21}", "{1,4,21}",
    chars_1_4_21, chars_1_4_21_0, dbbi_1_4_21,
    "adu", "ADU", "without further ado", "withoutfurtherado",
    "another door", "anotherdoor", "the another door", "theanotherdoor"
]

for dt in door_tokens:
    candidates.add((dt.encode(), f"door: {dt}"))
    candidates.add((hashlib.sha256(dt.encode()).hexdigest().encode(), f"sha(door): {dt}"))

print("\n=================================================================")
print("=== 4. CRUCE EN COSMIC RECIPE (YB ZEROED-OUT + DOOR + YY) ===")
print("=================================================================")
msl_vals = ["6108766549978798108108736759668", "matrixsumlist"]
ac_vals = ["yourselfselfgoodlucknever", "selfgoodlucknever"]
yy_vals = ["yinyang", "oracle-queen", "fubcd-king", "betterhalf", "halfandbetterhalf", "1421", "adu"]

for yb in yb_variants:
    for msl in msl_vals:
        for ac in ac_vals:
            for yy in yy_vals:
                # Concat directa
                comb = f"{yb}{msl}{ac}{yy}"
                candidates.add((comb.encode(), f"cosmic_{yb[:6]}_{yy}"))
                candidates.add((hashlib.sha256(comb.encode()).hexdigest().encode(), f"sha(cosmic_{yb[:6]}_{yy})"))
                # Con espacio
                comb_s = f"{yb} {msl} {ac} {yy}"
                candidates.add((comb_s.encode(), f"cosmic_s_{yb[:6]}_{yy}"))
                candidates.add((hashlib.sha256(comb_s.encode()).hexdigest().encode(), f"sha(cosmic_s_{yb[:6]}_{yy})"))

print(f"\nTotal candidatos en Exp 222: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 222 finalizado. Total probados: {len(candidates)}, Hits: {hits}")

