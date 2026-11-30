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

HEX_CHARS = set(b"0123456789abcdefABCDEF")

# El criterio anterior era `clean.startswith(b"5") and len(clean) >= 51`, que acepta
# cualquier plano cuyo primer byte sea '5', 'K' o 'L': 3/256 de falso positivo por
# descifrado con padding valido. Una WIF de verdad se valida por su checksum
# base58check, que da 1 en 2^32. Mismo arreglo que en experimento_225. 2026-11-10.
B58_CHARS_WIF = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_INDEX_WIF = {c: i for i, c in enumerate(B58_CHARS_WIF)}


def es_wif_valida(clean: bytes) -> bool:
    """True solo si `clean` es una clave privada WIF con checksum correcto."""
    if not isinstance(clean, (bytes, bytearray)):
        return False
    if len(clean) not in (51, 52):
        return False
    if any(c not in B58_INDEX_WIF for c in clean):
        return False
    num = 0
    for c in clean:
        num = num * 58 + B58_INDEX_WIF[c]
    ancho = 38 if len(clean) == 52 else 37
    try:
        raw = num.to_bytes(ancho, "big")
    except OverflowError:
        return False
    if raw[0] != 0x80:
        return False
    if ancho == 38 and raw[33] != 0x01:
        return False
    cuerpo, chk = raw[:-4], raw[-4:]
    return hashlib.sha256(hashlib.sha256(cuerpo).digest()).digest()[:4] == chk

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
                
                # Criterios de exito:
                is_hex_64 = (len(clean) == 64 and all(c in HEX_CHARS for c in clean))
                is_pad16_64 = (pad == 16 and len(clean) == 64)
                is_wif = es_wif_valida(clean)
                
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                is_english = (ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower())
                
                if is_hex_64 or is_pad16_64 or is_wif or is_english:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    print(f"Plaintext Hex: {clean.hex()[:60]}...")
                    return True
    return False

candidates = set()

print("=================================================================")
print("=== 1. LA DUALIDAD YIN-YANG: SUMAS DE CEROS (NEGROS = 95) ===")
print("=================================================================")
# Matriz Génesis:
# Yang (1s): 101 unos
yang_rows = "610876654997879" # 15 dígitos porque el 10 son dos dígitos
yang_cols = "8108108736759668"
yang_full = "6108766549978798108108736759668"

# Yin (0s): 95 ceros (14 - x para cada fila y columna)
# Filas: [8, 4, 6, 7, 8, 8, 9, 10, 5, 5, 7, 6, 7, 5]
yin_rows = "846788910557675"
# Columnas: [6, 4, 6, 4, 6, 7, 11, 8, 7, 9, 5, 8, 8, 6]
yin_cols = "646467118795886"
yin_full = "846788910557675646467118795886"

print(f"YANG (1s / Blancos) Rows: {yang_rows} | Cols: {yang_cols} | Sum: 101")
print(f"YIN  (0s / Negros ) Rows: {yin_rows} | Cols: {yin_cols} | Sum: 95")
print(f"YIN Full String (len {len(yin_full)}): {yin_full}")

# Intercalados celda a celda:
interleaved_rows = "".join(f"{y}{i}" for y, i in zip([6,10,8,7,6,6,5,4,9,9,7,8,7,9], [8,4,6,7,8,8,9,10,5,5,7,6,7,5]))
interleaved_cols = "".join(f"{y}{i}" for y, i in zip([8,10,8,10,8,7,3,6,7,5,9,6,6,8], [6,4,6,4,6,7,11,8,7,9,5,8,8,6]))
interleaved_full = interleaved_rows + interleaved_cols

yin_candidates = [
    yin_full, yin_rows, yin_cols,
    f"{yin_rows} {yin_cols}", f"{yin_rows}\n{yin_cols}",
    f"{yang_full}{yin_full}", f"{yin_full}{yang_full}",
    f"{yang_full} {yin_full}", f"{yang_full}\n{yin_full}",
    interleaved_full,
    "10195", "95101", "101 95", "95 101", "101/95", "95/101",
    "846788910557675", "646467118795886"
]

for yc in yin_candidates:
    candidates.add((yc.encode(), f"yin: {yc[:25]}"))
    candidates.add((hashlib.sha256(yc.encode()).hexdigest().encode(), f"sha(yin): {yc[:25]}"))
    candidates.add((hashlib.sha256(yc.encode()).digest(), f"raw_sha(yin): {yc[:25]}"))

print("\n=================================================================")
print("=== 2. CRUCE DIRECTO EN COSMIC RECIPE (YIN COMO YINYANG) ===")
print("=================================================================")
# Formula: yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
yb_candidates = [
    "51923711131723",      # original spiral primes
    "52373723",            # zeroed out 1 and 9
    "50023700030723",      # replaced 1 and 9 with 0
    "23573723",            # sorted del 1 and 9
    "2476",                # yellow=24, blue=76
    "7624",                # blue=76, yellow=24
    "yellowblueprimes"     # literal token
]

msl_candidates = [
    yang_full,              # 6108766549978798108108736759668
    "matrixsumlist"
]

ac_candidates = [
    "yourselfselfgoodlucknever",
    "selfgoodlucknever",
    "lastwordsbeforearchichoice"
]

yy_from_yin = [
    yin_full,               # 846788910557675646467118795886
    yin_rows,
    yin_cols,
    "95",
    "10195",
    "95101",
    f"{yang_full}{yin_full}",
    hashlib.sha256(yin_full.encode()).hexdigest(),
    "846788910557675646467118795886"
]

for yb in yb_candidates:
    for msl in msl_candidates:
        for ac in ac_candidates:
            for yy in yy_from_yin:
                # Concat directa
                comb = f"{yb}{msl}{ac}{yy}"
                candidates.add((comb.encode(), f"cosmic_yin_{yb[:4]}_{yy[:6]}"))
                candidates.add((hashlib.sha256(comb.encode()).hexdigest().encode(), f"sha(cosmic_yin_{yb[:4]}_{yy[:6]})"))
                # Con espacios
                comb_s = f"{yb} {msl} {ac} {yy}"
                candidates.add((comb_s.encode(), f"cosmic_s_yin"))
                candidates.add((hashlib.sha256(comb_s.encode()).hexdigest().encode(), f"sha(cosmic_s_yin)"))

print(f"Total candidatos para evaluar: {len(candidates)}")

print("\n--- EJECUTANDO DESCRIPCIÓN Y AUDITORÍA EN TODOS LOS ORÁCULOS ---")
hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"\nExp 224 finalizado. Total probados: {len(candidates)}, Hits: {hits}")

print("\n=================================================================")
print("=== 3. ANÁLISIS DE FAED (570 LETRAS) EN 95 BLOQUES DE 6 LETRAS ===")
print("=================================================================")
import json
faed = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))['faed']
print(f"Longitud de faed: {len(faed)} (570 / 95 = {len(faed)/95})")

# Dividir en 95 bloques de 6 letras:
blocks_6 = [faed[i:i+6] for i in range(0, len(faed), 6)]
print(f"Total bloques de 6 letras: {len(blocks_6)}")
print("Primeros 10 bloques de 6 letras:")
for idx, b in enumerate(blocks_6[:10]):
    print(f"  Bloque {idx+1:02d} (Cero {idx+1}): {b}")

# Buscar si algun bloque tiene patron alternante ABABAB (como fefefe):
alternating = [b for b in blocks_6 if b[0]==b[2]==b[4] and b[1]==b[3]==b[5]]
print(f"\nBloques con patron alternante exacto (ABABAB): {alternating}")

# Buscar ocurrencias de 'fe' o 'fefefe':
print(f"Ocurrencias de 'fefefe' en faed: {faed.count('fefefe')}")
print(f"Ocurrencias de 'fefe' en faed: {faed.count('fefe')}")
print(f"Ocurrencias de 'fe' en faed: {faed.count('fe')}")
print(f"Ocurrencias de 'ef' en faed: {faed.count('ef')}")

