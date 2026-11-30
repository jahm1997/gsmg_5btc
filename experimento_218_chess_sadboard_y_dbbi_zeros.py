import hashlib, base64, json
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

# Line 1 of salph_inner alone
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

# =========================================================================
# BLOQUE 1: VÍA DBBI + ENCODE_CFOB INVERSO + INYECCIÓN DE CEROS + MATRIXSUMLIST
# =========================================================================
dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
# Convertir dbbi a digitos 1..9
dbbi_digits = [ord(c) - ord('a') + 1 for c in dbbi_str]

# 14x14 grid upper triangle coordinates (r < c, 91 celdas)
upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)] # exactly 91
lower_coords = [(r, c) for r in range(14) for c in range(0, r)]       # exactly 91

# Matriz Génesis en bits (black/blue = 1, white/yellow = 0)
# De puzzle.png:
genesis_bits_grid = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
]

# Las 12 celdas coloreadas en el triángulo superior (Upper Triangle):
# Upper colored: [(0,5), (0,13), (1,2), (1,10), (2,7), (3,4), (4,1), (4,8), (5,6), (5,10), (6,3), (6,11)]
upper_colored = [(0,5), (0,13), (1,2), (1,10), (2,7), (3,4), (4,1), (4,8), (5,6), (5,10), (6,3), (6,11)]

# A. Inserción / Sustitución de ceros en dbbi
# 1. Sustituir las 12 celdas coloreadas por '0'
digits_sub_colored = list(dbbi_digits)
for idx, coord in enumerate(upper_coords):
    if coord in upper_colored:
        digits_sub_colored[idx] = 0

str_sub_c = "".join(str(d) for d in digits_sub_colored)
try:
    h = hex(int(str_sub_c))[2:]
    if len(h) % 2 != 0: h = "0" + h
    raw_bytes = bytes.fromhex(h)
    candidates.add((raw_bytes, "dbbi_sub_colored_bytes"))
    candidates.add((str_sub_c.encode(), "dbbi_sub_colored_str"))
except: pass

# 2. Insertar '0' antes de las 12 celdas coloreadas
digits_ins_colored = []
for idx, coord in enumerate(upper_coords):
    if coord in upper_colored:
        digits_ins_colored.append(0)
    digits_ins_colored.append(dbbi_digits[idx])

str_ins_c = "".join(str(d) for d in digits_ins_colored)
try:
    h = hex(int(str_ins_c))[2:]
    if len(h) % 2 != 0: h = "0" + h
    raw_bytes = bytes.fromhex(h)
    candidates.add((raw_bytes, "dbbi_ins_colored_bytes"))
    candidates.add((str_ins_c.encode(), "dbbi_ins_colored_str"))
except: pass

# 3. Sustituir por '0' donde el bit génesis es 0
digits_sub_bit0 = list(dbbi_digits)
for idx, (r, c) in enumerate(upper_coords):
    if genesis_bits_grid[r][c] == 0:
        digits_sub_bit0[idx] = 0
str_sub_bit0 = "".join(str(d) for d in digits_sub_bit0)
try:
    h = hex(int(str_sub_bit0))[2:]
    if len(h) % 2 != 0: h = "0" + h
    candidates.add((bytes.fromhex(h), "dbbi_sub_bit0_bytes"))
    candidates.add((str_sub_bit0.encode(), "dbbi_sub_bit0_str"))
except: pass

# B. Nuevas matrixsumlist calculadas de dbbi en matriz 14x14
# Colocar dbbi en el triangulo superior de una matriz 14x14
M14 = [[0]*14 for _ in range(14)]
for idx, (r, c) in enumerate(upper_coords):
    M14[r][c] = dbbi_digits[idx]

# 1. Asimétrica pura (solo upper)
row_sums_upper = [sum(M14[r]) for r in range(14)]
col_sums_upper = [sum(M14[r][c] for r in range(14)) for c in range(14)]
msl_upper_str = "".join(str(x) for x in row_sums_upper) + "".join(str(x) for x in col_sums_upper)
candidates.add((msl_upper_str.encode(), "msl_upper_str"))
candidates.add((hashlib.sha256(msl_upper_str.encode()).hexdigest().encode(), "sha(msl_upper)"))

# 2. Simétrica (M[j][i] = M[i][j])
M14_sym = [[0]*14 for _ in range(14)]
for r in range(14):
    for c in range(14):
        if r < c:
            M14_sym[r][c] = M14[r][c]
            M14_sym[c][r] = M14[r][c]
row_sums_sym = [sum(M14_sym[r]) for r in range(14)]
msl_sym_str = "".join(str(x) for x in row_sums_sym)
candidates.add((msl_sym_str.encode(), "msl_sym_str"))
candidates.add((hashlib.sha256(msl_sym_str.encode()).hexdigest().encode(), "sha(msl_sym)"))

# 3. Sad Board 13x14 (182 celdas: dbbi en upper, agda+cfob en lower)
# agda (63) + cfob (28) = 91 chars
agda_cfob = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadeddecfobfdhgdobdgooiigdocdaoofidh"
lower_digits = [ord(c) - ord('a') + 1 if c != 'o' else 0 for c in agda_cfob]

M14_full = [[0]*14 for _ in range(14)]
for idx, (r, c) in enumerate(upper_coords):
    M14_full[r][c] = dbbi_digits[idx]
for idx, (r, c) in enumerate(lower_coords):
    if idx < len(lower_digits):
        M14_full[r][c] = lower_digits[idx]

row_sums_full = [sum(M14_full[r]) for r in range(14)]
col_sums_full = [sum(M14_full[r][c] for r in range(14)) for c in range(14)]
msl_full_str = "".join(str(x) for x in row_sums_full) + "".join(str(x) for x in col_sums_full)
candidates.add((msl_full_str.encode(), "msl_full_14x14"))
candidates.add((hashlib.sha256(msl_full_str.encode()).hexdigest().encode(), "sha(msl_full_14x14)"))

# =========================================================================
# BLOQUE 2: VÍA DE AJEDREZ / "SAD BOARD" / FRASES DE FASE 3.2
# =========================================================================
chess_phrases = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning.",
    "Raising the stakes without extra chances of winning",
    "raising the stakes without extra chances of winning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "a fubcd-king and oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "fubcd-king & oracle-queen, thingky mvps",
    "fubcd-king and oracle-queen, thingky mvps",
    "fubcd-king & oracle-queen",
    "fubcd-king and oracle-queen",
    "fubcd-king",
    "oracle-queen",
    "fubcd",
    "oracle",
    "thingky",
    "mvps",
    "thingky mvps",
    "sad board",
    "sadboard",
    "a sad board",
    "as wide as the first one seen",
    "aswideasthefirstoneseen",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "FUBCDORA.LETHINGKYMVPS/JQZXW",
    "fubcdoralethingkymvpsjqzxw",
    "FUBCD ORACLE THINGKY MVPS",
    "fubcd oracle thingky mvps",
    "fubcdoraclethingkymvps",
    # Mensaje VIC resuelto de 91 letras:
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "theprivatekeysbelongtohalfandbetterhalf",
    "HALF AND BETTER HALF",
    "HALFANDBETTERHALF",
    "half and better half",
    "halfandbetterhalf",
    "AND THEY ALSO NEED FUNDS TO LIVE",
    "ANDTHEYALSONEEDFUNDSTOLIVE",
    "andtheyalsoneedfundstolive",
]

for cp in chess_phrases:
    candidates.add((cp.encode(), f"chess: {cp[:25]}"))
    candidates.add((hashlib.sha256(cp.encode()).hexdigest().encode(), f"sha(chess): {cp[:25]}"))
    candidates.add((hashlib.sha256(cp.encode()).digest(), f"raw_sha(chess): {cp[:25]}"))

# Cruces en Cosmic Recipe usando las nuevas matrixsumlist y tokens de ajedrez
# yb = 51923711131723, ac = yourselfselfgoodlucknever
yb = "51923711131723"
ac = "yourselfselfgoodlucknever"

for msl_test in [msl_upper_str, msl_sym_str, msl_full_str]:
    for yy_test in ["oracle-queen", "fubcd-king", "halfandbetterhalf", "betterhalf", "ycul"]:
        cosmic_comb = f"{yb}{msl_test}{ac}{yy_test}"
        candidates.add((cosmic_comb.encode(), f"cosmic_new: {yy_test}"))
        candidates.add((hashlib.sha256(cosmic_comb.encode()).hexdigest().encode(), f"sha(cosmic_new)"))

print(f"Total candidates in Exp 218: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 218 finished. Total tested: {len(candidates)}, Hits: {hits}")

