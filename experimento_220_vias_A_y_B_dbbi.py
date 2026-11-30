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

# 65 tokens de dbbi
tokens = ['db', 'bi', 'bf', 'bh', 'c', 'c', 'be', 'bg', 'i', 'h', 'a', 'be', 'be', 'i', 'h', 'be', 'g', 'g', 'e', 'g', 'e', 'be', 'bb', 'g', 'e', 'h', 'h', 'e', 'bh', 'h', 'f', 'ba', 'bf', 'dh', 'be', 'f', 'f', 'c', 'db', 'bf', 'c', 'c', 'c', 'g', 'bf', 'be', 'e', 'g', 'g', 'e', 'c', 'be', 'dc', 'i', 'bf', 'bf', 'f', 'g', 'i', 'g', 'be', 'e', 'e', 'a', 'be']

candidates = set()

# =========================================================================
# VÍA A: MAPEO A DÍGITOS HEXADECIMALES (64 NIBBLES = 32 BYTES / 256 BITS)
# =========================================================================
print("=== EJECUTANDO VÍA A: 64 NIBBLES HEXADECIMALES ===")

# Los 16 símbolos no-db (si db es prefijo):
symbols_16 = ['a', 'ba', 'bb', 'be', 'bf', 'bg', 'bh', 'bi', 'c', 'dc', 'dh', 'e', 'f', 'g', 'h', 'i']
hex_digits = "0123456789abcdef"

# 1. Mapeo por orden alfabético de tokens -> 0..f
map_alpha = {tok: hex_digits[idx] for idx, tok in enumerate(symbols_16)}
map_alpha['db'] = '0' # por si se incluye

# 2. Mapeo por frecuencia de tokens (los más frecuentes -> dígitos comunes)
tok_freqs = ['be', 'g', 'e', 'c', 'bf', 'h', 'i', 'f', 'bh', 'a', 'bi', 'bg', 'bb', 'ba', 'dh', 'dc']
map_freq = {tok: hex_digits[idx] for idx, tok in enumerate(tok_freqs)}
map_freq['db'] = '0'

# 3. Mapeo por orden de primera aparición
seen = []
for t in tokens:
    if t != 'db' and t not in seen:
        seen.append(t)
map_appear = {tok: hex_digits[idx] for idx, tok in enumerate(seen)}
map_appear['db'] = '0'

maps_A = [("alpha", map_alpha), ("freq", map_freq), ("appear", map_appear)]

# Evaluar 64 nibbles sin el primer db (tokens[1:])
# o sin el último (tokens[:64])
for name_m, m in maps_A:
    for tok_slice, desc_s in [(tokens[1:], "tail64"), (tokens[:64], "head64"), (tokens, "all65")]:
        hex_str = "".join(m.get(t, '0') for t in tok_slice)
        if len(hex_str) % 2 != 0: hex_str = hex_str[:-1]
        raw_b = bytes.fromhex(hex_str)
        candidates.add((raw_b, f"viaA_{name_m}_{desc_s}_raw"))
        candidates.add((hex_str.encode(), f"viaA_{name_m}_{desc_s}_hex"))
        candidates.add((hashlib.sha256(raw_b).hexdigest().encode(), f"sha(viaA_{name_m}_{desc_s}_raw)"))

# =========================================================================
# VÍA B: MAPEO CON EL ALFABETO VIC FASE 3.2 (FUBCDORA.LETHINGKYMVPS/JQZXW)
# =========================================================================
print("=== EJECUTANDO VÍA B: ALFABETO VIC FASE 3.2 ===")

vic_alpha = "FUBCDORA.LETHINGKYMVPS/JQZXW"
# 7 columnas libres (letras solas): a, c, e, f, g, h, i
# Fila 0 (sin prefijo): a, c, e, f, g, h, i -> F, U, B, C, D, O, R
# Fila 1 (prefijo b): ba, bb, bc, bd, be, bf, bg, bh, bi -> A, ., L, E, T, H, I, N, G
# Fila 2 (prefijo d): da, db, dc, dd, de, df, dg, dh, di -> K, Y, M, V, P, S, /, J, Q

vic_map = {
    # Fila 0
    'a': 'F', 'c': 'U', 'e': 'B', 'f': 'C', 'g': 'D', 'h': 'O', 'i': 'R',
    # Fila 1 (prefijo b)
    'ba': 'A', 'bb': '.', 'be': 'T', 'bf': 'H', 'bg': 'I', 'bh': 'N', 'bi': 'G',
    # Fila 2 (prefijo d)
    'db': 'Y', 'dc': 'M', 'dh': 'J',
}

# Variantes de asignación de columnas en Fila 0:
# Variante 1: Orden natural de vic_alpha
# Variante 2: Asignación por orden de dígitos (a=1, c=3, e=5, f=6, g=7, h=8, i=9)
# En vic_alpha, las letras eran:
# Fila 0: F U B C D O R (o FUBCD ORACLE -> F U B C D O R A)
cols_7 = ['a', 'c', 'e', 'f', 'g', 'h', 'i']
b_cols = ['ba', 'bb', 'be', 'bf', 'bg', 'bh', 'bi']
d_cols = ['db', 'dc', 'dh']

# Decodificar tokens con vic_map
pt_vic = "".join(vic_map.get(t, '?') for t in tokens)
print(f"Vía B Texto Decodificado VIC 1:\n{pt_vic}\n")
candidates.add((pt_vic.encode(), "viaB_vic_text1"))
candidates.add((pt_vic.lower().encode(), "viaB_vic_text1_lower"))
candidates.add((hashlib.sha256(pt_vic.encode()).hexdigest().encode(), "sha(viaB_vic_text1)"))
candidates.add((hashlib.sha256(pt_vic.lower().encode()).hexdigest().encode(), "sha(viaB_vic_text1_lower)"))

# Variante 3: Invertir el tablero (Fila 0 = letras más frecuentes: E, T, A, O, I, N, S)
etaoin_map = {
    'be': 'E', 'g': 'T', 'e': 'A', 'c': 'O', 'bf': 'I', 'h': 'N', 'i': 'S',
    'f': 'H', 'db': 'R', 'bh': 'D', 'a': 'L', 'bi': 'C', 'bg': 'U', 'bb': 'M', 'ba': 'W', 'dh': 'F', 'dc': 'G'
}
pt_etaoin = "".join(etaoin_map.get(t, '?') for t in tokens)
print(f"Vía B Texto Decodificado ETAOIN:\n{pt_etaoin}\n")
candidates.add((pt_etaoin.encode(), "viaB_etaoin_text"))
candidates.add((pt_etaoin.lower().encode(), "viaB_etaoin_text_lower"))
candidates.add((hashlib.sha256(pt_etaoin.encode()).hexdigest().encode(), "sha(viaB_etaoin)"))

# Variante 4: Sustitución de los pares repetidos
# Notemos que en dbbi:
# be aparece 10 veces, g 9 veces, e 8 veces, c 7 veces, bf 6 veces.
# Si be = ' ' (espacio entre palabras):
map_space = dict(etaoin_map)
map_space['be'] = ' '
pt_space = "".join(map_space.get(t, '?') for t in tokens)
print(f"Vía B Texto con be = ESPACIO:\n{pt_space}\n")
candidates.add((pt_space.encode(), "viaB_space_text"))
candidates.add((pt_space.lower().encode(), "viaB_space_text_lower"))

# También probar como matrixsumlist en Cosmic Recipe
yb = "51923711131723"
ac = "yourselfselfgoodlucknever"
for cand_msl in [pt_vic, pt_vic.lower(), pt_etaoin, pt_etaoin.lower(), hex_str]:
    for yy in ["yinyang", "oracle-queen", "fubcd-king", "betterhalf", "ycul"]:
        comb = f"{yb}{cand_msl}{ac}{yy}"
        candidates.add((comb.encode(), f"cosmic_dbbi_{yy}"))
        candidates.add((hashlib.sha256(comb.encode()).hexdigest().encode(), f"sha(cosmic_dbbi_{yy})"))

print(f"\nTotal candidatos en Exp 220: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 220 finalizado. Total probados: {len(candidates)}, Hits: {hits}")

