# -*- coding: utf-8 -*-
"""
Experimento 85: Los 4 Nuevos Angulos Tecnicos de Alta Precision:
1. Analisis esteganografico de typos en el Discurso del Arquitecto (I, C, H, U, typos exactos, etc.)
2. El proyecto GSMG / Zion (sal + phase + ion / Seion) y terminos internos
3. Mecanica XOR de hashes SHA-256 para la receta Cosmic de 4 partes e inversion Yin-Yang (s + s_rev)
4. Mapeo Base-9 por pares sobre la matriz de primos 11x11 (121 chars) y 10x11 (110 chars)
Probado contra salph_inner, p32_trailing, urlblob y cosmic.
"""
import base64
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_str = set()
tested_bytes = set()
hits = 0

def check_raw(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested_bytes: return
    tested_bytes.add(pwb)
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡HIT DETECTADO!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto ({len(body)} B): {body[:150]}")
                    hits += 1

def check_str(s: str, label: str):
    if not s or s in tested_str: return
    tested_str.add(s)
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    check_raw(b, f"{label}:raw")
    check_raw(h_hex, f"{label}:sha_hex")
    check_raw(h_raw, f"{label}:sha_raw")

# =========================================================================
# ANGULO 1: ESTEGANOGRAFIA DE TYPOS EN EL DISCURSO DEL ARQUITECTO
# =========================================================================
# Typos detectados:
# WAISTING (vs WASTING) -> extra 'I'
# PRICES (vs PRIZES) -> 'C' (vs Z)
# THROPHIES (vs TROPHIES) -> extra 'H'
# FOURTY (vs FORTY) -> extra 'U'
typo_letters = ["ichu", "ICHU", "ich", "ICH", "chu", "CHU", "uich", "cihu"]
for tl in typo_letters:
    check_str(tl, "typo_letters")

# Frases con los typos exactos vs sin typos:
phrase_with_typos = "INSTEADOFJUSTWAISTINGYOURLIFETIMEBYHUNTINGFORWORTHLESSPRICESANDTHROPHIESLIKETHIS"
phrase_clean = "INSTEADOFJUSTWASTINGYOURLIFETIMEBYHUNTINGFORWORTHLESSPRIZESANDTROPHIESLIKETHIS"
check_str(phrase_with_typos, "phrase_with_typos")
check_str(phrase_with_typos.lower(), "phrase_with_typos_low")
check_str(phrase_clean, "phrase_clean")
check_str(phrase_clean.lower(), "phrase_clean_low")

# =========================================================================
# ANGULO 2: PROYECTO GSMG / ZION / SEION
# =========================================================================
zion_cands = [
    "zion", "Zion", "ZION", "seion", "Seion", "SEION",
    "salphaseion", "SalPhaseIon", "salphasezion", "salphase",
    "alphaandomega", "alphaomega", "alphazion", "alpha seion",
    "alphatozion", "fromalphatozion",
    "tradingbot", "arbitrage", "algorithmictrading", "gsmgplatform",
]
for zc in zion_cands:
    check_str(zc, "zion_project")

# =========================================================================
# ANGULO 3: MECANICA XOR DE HASHES SHA-256 E INVERSION YIN-YANG
# =========================================================================
# En Fase 2 se uso XOR de hashes SHA-256!
# Probemos el XOR de los 4 ingredientes de Cosmic:
# H = sha256(ybp) ^ sha256(msl) ^ sha256(lw) ^ sha256(yy)
YBP_OPTS = ["BBBYBBBYBBY", "0x776", "yellowblueprimes", "51923711131723"]
MSL_OPTS = ["6108766549978798108108736759668", "matrixsumlist"]
LW_OPTS = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
YY_OPTS = [
    "yinyang", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "lucy", "betterhalf", "42", "101010", "whiterabbit", "duckrabbit",
    "globallysupportingmygeneration", "puzzlepiece", "thefirstpuzzlepiece"
]

def xor_bytes(b_list):
    res = b_list[0]
    for b in b_list[1:]:
        res = bytes(x ^ y for x, y in zip(res, b))
    return res

for y, m, l, yy in product(YBP_OPTS, MSL_OPTS, LW_OPTS, YY_OPTS):
    h_y = hashlib.sha256(y.encode()).digest()
    h_m = hashlib.sha256(m.encode()).digest()
    h_l = hashlib.sha256(l.encode()).digest()
    h_yy = hashlib.sha256(yy.encode()).digest()
    
    # XOR de los 4 hashes de 32 bytes
    h_xor = xor_bytes([h_y, h_m, h_l, h_yy])
    check_raw(h_xor, "xor4_raw")
    check_raw(h_xor.hex().encode("ascii"), "xor4_hex_lower")
    check_raw(h_xor.hex().upper().encode("ascii"), "xor4_hex_upper")
    
    # Inversion Yin/Yang: string + string_reversed
    s_full = y + m + l + yy
    check_str(s_full + s_full[::-1], "yinyang_mirror")
    check_str(s_full[::-1] + s_full, "yinyang_mirror_rev")

# =========================================================================
# ANGULO 4: MAPEO BASE-9 POR PARES DE LA MATRIZ 11x11 (121) Y 10x11 (110)
# =========================================================================
MAT_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"
MAT_110 = MAT_121[11:] # Las 10 filas de 11 que paso el usuario

print(f"Longitud MAT_121: {len(MAT_121)}, MAT_110: {len(MAT_110)}")

B64_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

for name, s_mat in [("mat110", MAT_110), ("mat121", MAT_121)]:
    # Pares de letras (si len es impar, ignorar la ultima o procesar pares)
    pairs = [s_mat[i:i+2] for i in range(0, len(s_mat) - 1, 2)]
    
    # Caso 1: a=0..i=8
    # Caso 2: a=1..i=9
    for base_zero in (True, False):
        offset_a = 0 if base_zero else 1
        base_name = "b0_8" if base_zero else "b1_9"
        
        vals = []
        for p in pairs:
            v1 = ord(p[0]) - ord('a') + offset_a
            v2 = ord(p[1]) - ord('a') + offset_a
            vals.append(v1 * 9 + v2)
        
        # Mapeo A: valor directo a byte (0..80 o 0..90)
        b_direct = bytes(v % 256 for v in vals)
        check_raw(b_direct, f"{name}_{base_name}_direct")
        
        # Mapeo B: offset +32 (ASCII imprimible: 32..112)
        b_plus32 = bytes((v + 32) % 256 for v in vals)
        check_raw(b_plus32, f"{name}_{base_name}_plus32")
        try:
            txt32 = b_plus32.decode("ascii")
            print(f"  [Texto {name} +32]: {txt32}")
            check_str(txt32, f"{name}_{base_name}_txt32")
        except Exception:
            pass
            
        # Mapeo C: offset +48 ('0'..'z')
        b_plus48 = bytes((v + 48) % 256 for v in vals)
        check_raw(b_plus48, f"{name}_{base_name}_plus48")
        try:
            txt48 = b_plus48.decode("ascii")
            print(f"  [Texto {name} +48]: {txt48}")
            check_str(txt48, f"{name}_{base_name}_txt48")
        except Exception:
            pass

        # Mapeo D: Base64 index (v % 64)
        b64_str = "".join(B64_CHARS[v % 64] for v in vals)
        print(f"  [Base64 {name}]: {b64_str}")
        check_str(b64_str, f"{name}_{base_name}_b64")

print(f"\nTotal evaluados en Experimento 85: {len(tested_str)} cadenas, {len(tested_bytes)} bytes ({len(tested_bytes)*8} AES) | Hits: {hits}")

