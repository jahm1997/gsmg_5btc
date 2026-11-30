"""
Experimento 24: Bateria Exhaustiva de Cierre (DBBI + FAED + Tablero 14x14 + 4 Oraculos AES)
===========================================================================================
Ejecuta una exploracion profunda y sin pausas sobre:
1. Run-Length de Primos vs Compuestos en DBBI y FAED (donde b,c,e,g={2,3,5,7} son primos y a,d,f,h,i={1,4,6,8,9} compuestos).
2. El corte en el indice 64 de DBBI ('beeggecbe') y su combinacion con FAED y con las 95 celdas '0' / 101 celdas '1'.
3. Decodificacion de DBBI (91) y FAED (570) mediante:
   - Diferencias finitas (deltas mod 9 y mod 10) entre caracteres consecutivos.
   - Polibio / Bifid / Trifid / Straddling Checkerboard (VIC cipher con los digitos 1 y 4, o con los primos 2, 3, 5, 7!).
     ¡RECORDATORIO CRITICO!: En la Fase 3.2 el creador uso el cifrado VIC (Straddling Checkerboard) con digitos 1 y 4!
     ¿Y si DBBI (en digitos 1..9) o FAED (en digitos 1..9) es un Straddling Checkerboard (VIC) cuyos digitos de escape
     (straddle digits) son {2, 3, 5, 7} o {1, 4}?!
   - Indexacion cruzada: usar los valores de DBBI (1..9) y FAED (1..9) como offsets sobre el poema de las Rosas,
     sobre el discurso del Arquitecto, sobre la sopa de SalPhaseIon, y sobre la URL gsmg.io/theseedisplanted.
4. Prueba automatica de TODAS las salidas (directas, SHA256, doble SHA256, y dentro de la receta de 4 partes de COSMIC)
   contra los 4 oraculos: SALPH, P32, URLBLOB y COSMIC.
"""
import base64
import hashlib
import itertools
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]

trans_1_9 = str.maketrans("abcdefghio", "1234567890")
trans_0_8 = str.maketrans("abcdefghi", "012345678")

d1 = [ord(c) - ord("a") + 1 for c in DBBI]
d0 = [ord(c) - ord("a") for c in DBBI]
f1 = [ord(c) - ord("a") + 1 for c in FAED]
f0 = [ord(c) - ord("a") for c in FAED]

print("=== 1. ANALISIS DE CORRIDAS DE PRIMOS {b,c,e,g} VS COMPUESTOS {a,d,f,h,i} ===")
for name, s in [("DBBI", DBBI), ("FAED", FAED)]:
    pc = "".join("P" if ch in "bceg" else "C" for ch in s)
    runs = [(k, len(list(g))) for k, g in itertools.groupby(pc)]
    p_lens = [r[1] for r in runs if r[0] == "P"]
    c_lens = [r[1] for r in runs if r[0] == "C"]
    all_lens = [r[1] for r in runs]
    print(f"{name}: P={pc.count('P')}, C={pc.count('C')}, total_runs={len(runs)} (P_runs={len(p_lens)}, C_runs={len(c_lens)})")
    print(f"  p_lens: {p_lens[:25]}")
    print(f"  c_lens: {c_lens[:25]}")

seeds = {}
def add_seed(lbl: str, b: bytes):
    if b and lbl not in seeds:
        seeds[lbl] = b

def add_str_variants(prefix: str, s: str):
    if not s:
        return
    add_seed(f"{prefix}_str", s.encode())
    s19 = s.translate(trans_1_9)
    if s19 != s:
        add_seed(f"{prefix}_d19", s19.encode())
        if s19.strip("0") and all(c.isdigit() for c in s19):
            v = int(s19)
            hx = hex(v)[2:]
            if len(hx) % 2: hx = "0" + hx
            add_seed(f"{prefix}_int_raw", bytes.fromhex(hx))
            add_seed(f"{prefix}_int_hex", hx.encode())

# A) Longitudes de corridas P/C de DBBI y FAED
for name, s in [("dbbi", DBBI), ("faed", FAED)]:
    pc = "".join("P" if ch in "bceg" else "C" for ch in s)
    runs = [(k, len(list(g))) for k, g in itertools.groupby(pc)]
    p_lens = [r[1] for r in runs if r[0] == "P"]
    c_lens = [r[1] for r in runs if r[0] == "C"]
    all_lens = [r[1] for r in runs]
    add_seed(f"{name}_runs_all_str", "".join(map(str, all_lens)).encode())
    add_seed(f"{name}_runs_P_str", "".join(map(str, p_lens)).encode())
    add_seed(f"{name}_runs_C_str", "".join(map(str, c_lens)).encode())
    # Si las longitudes son 1..13 -> mapear a letras a..z
    add_seed(f"{name}_runs_all_az", "".join(chr(ord("a") + (x - 1) % 26) for x in all_lens).encode())
    add_seed(f"{name}_runs_P_az", "".join(chr(ord("a") + (x - 1) % 26) for x in p_lens).encode())
    add_seed(f"{name}_runs_C_az", "".join(chr(ord("a") + (x - 1) % 26) for x in c_lens).encode())
    # Si filtramos solo los caracteres en posiciones de primos / compuestos:
    only_P_chars = "".join(ch for ch in s if ch in "bceg")
    only_C_chars = "".join(ch for ch in s if ch not in "bceg")
    add_str_variants(f"{name}_onlyP", only_P_chars)
    add_str_variants(f"{name}_onlyC", only_C_chars)
    # En base 4 los primos b,c,e,g -> 0,1,2,3!
    b4_map = str.maketrans("bceg", "0123")
    b4_str = only_P_chars.translate(b4_map)
    val_b4 = int(b4_str, 4)
    hx_b4 = hex(val_b4)[2:]
    if len(hx_b4) % 2: hx_b4 = "0" + hx_b4
    add_seed(f"{name}_onlyP_b4_raw", bytes.fromhex(hx_b4))
    add_seed(f"{name}_onlyP_b4_hex", hx_b4.encode())
    # Y en base 5 los compuestos a,d,f,h,i -> 0,1,2,3,4!
    b5_map = str.maketrans("adfhi", "01234")
    b5_str = only_C_chars.translate(b5_map)
    val_b5 = int(b5_str, 5)
    hx_b5 = hex(val_b5)[2:]
    if len(hx_b5) % 2: hx_b5 = "0" + hx_b5
    add_seed(f"{name}_onlyC_b5_raw", bytes.fromhex(hx_b5))
    add_seed(f"{name}_onlyC_b5_hex", hx_b5.encode())

# B) Diferencias finitas (deltas mod 9 y mod 10) en DBBI y FAED
for name, vals0, vals1 in [("dbbi", d0, d1), ("faed", f0, f1)]:
    diff_m9  = [(vals0[i+1] - vals0[i]) % 9 for i in range(len(vals0)-1)]
    diff_m10 = [(vals1[i+1] - vals1[i]) % 10 for i in range(len(vals1)-1)]
    abs_diff = [abs(vals1[i+1] - vals1[i]) for i in range(len(vals1)-1)]
    add_seed(f"{name}_diff_m9_str", "".join(map(str, diff_m9)).encode())
    add_seed(f"{name}_diff_m10_str", "".join(map(str, diff_m10)).encode())
    add_seed(f"{name}_abs_diff_str", "".join(map(str, abs_diff)).encode())
    v_dm9 = int("".join(map(str, diff_m9)), 9)
    hx_dm9 = hex(v_dm9)[2:]
    if len(hx_dm9) % 2: hx_dm9 = "0" + hx_dm9
    add_seed(f"{name}_diff_m9_raw", bytes.fromhex(hx_dm9))
    add_seed(f"{name}_diff_m9_hex", hx_dm9.encode())

# C) Straddling Checkerboard (VIC Cipher) sobre DBBI y FAED
# En Fase 3.2 el creador uso VIC con alfabeto 'FUBCDORA.LETHINGKYMVPS.JQZXW' y straddle digits (1, 4) (que en 1..9 son 'a' y 'd'!).
# ¿Y si los straddle digits son los 4 primos {2, 3, 5, 7} = {b, c, e, g} (o {1, 4} = {a, d})?
def vic_parse_tokens(digits_1_9: list[int], straddle_set: set[int]) -> list[int]:
    tokens = []
    i = 0
    n = len(digits_1_9)
    while i < n:
        d = digits_1_9[i]
        if d in straddle_set and i + 1 < n:
            tokens.append(d * 10 + digits_1_9[i+1])
            i += 2
        else:
            tokens.append(d)
            i += 1
    return tokens

for name, vals1 in [("dbbi", d1), ("faed", f1)]:
    for sname, sset in [("vic_14", {1, 4}), ("vic_2357", {2, 3, 5, 7}), ("vic_25", {2, 5}), ("vic_37", {3, 7})]:
        toks = vic_parse_tokens(vals1, sset)
        uniq = sorted(set(toks))
        print(f"VIC [{name} - {sname}]: {len(toks)} tokens, {len(uniq)} simbolos unicos")
        add_seed(f"{name}_{sname}_tokstr", "".join(map(str, toks)).encode())
        # Mapear por orden de aparicion o orden numerico al alfabeto estandar y al alfabeto VIC de Fase 3.2
        vic_alpha_p32 = "FUBCDORA.LETHINGKYMVPS/JQZXW0123456789"
        std_alpha     = "abcdefghijklmnopqrstuvwxyz0123456789._"
        if len(uniq) <= len(std_alpha):
            map_std = {u: std_alpha[idx] for idx, u in enumerate(uniq)}
            map_p32 = {u: vic_alpha_p32[idx].lower() for idx, u in enumerate(uniq)}
            s_std = "".join(map_std[t] for t in toks)
            s_p32 = "".join(map_p32[t] for t in toks)
            add_seed(f"{name}_{sname}_std", s_std.encode())
            add_seed(f"{name}_{sname}_p32", s_p32.encode())

# D) Cuadrado de Polibio 3x3 (o 9x9) tomando pares de DBBI (45 pares) y FAED (285 pares)
# Con zero-out del elemento #64 (o del primer/ultimo elemento para alinear paridad en DBBI=91 -> 90 chars = 45 pares!):
for drop_idx in (0, 28, 31, 63, 64, 90):  # 0=primero, 31=centro de gebebbg, 63/64=#FEFEFE, 90=ultimo
    dbbi_90 = DBBI[:drop_idx] + DBBI[drop_idx+1:]
    v0_90 = [ord(c) - ord("a") for c in dbbi_90]
    pairs_45 = [v0_90[i]*9 + v0_90[i+1] for i in range(0, 90, 2)]
    add_seed(f"dbbi90_d{drop_idx}_b9_str", "".join(map(str, pairs_45)).encode())
    add_seed(f"dbbi90_d{drop_idx}_az", "".join(chr(ord("a") + (p % 26)) for p in pairs_45).encode())
    add_seed(f"dbbi90_d{drop_idx}_ascii", bytes((p + 32) % 128 for p in pairs_45))

# E) Indexacion sobre el Poema de las Rosas, la URL y el Discurso del Arquitecto usando DBBI y FAED
POEM_CLEAN = "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush"
URL_CLEAN  = "gsmg.io/theseedisplanted"
ARCH_CLEAN = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

for tname, txt in [("poem", POEM_CLEAN), ("url", URL_CLEAN), ("arch", ARCH_CLEAN)]:
    L = len(txt)
    for bname, vals1, vals0 in [("dbbi", d1, d0), ("faed", f1, f0)]:
        # Camina acumulando pasos v_i sobre el texto
        pos1 = 0; out1 = []
        pos0 = 0; out0 = []
        for v1, v0 in zip(vals1, vals0):
            pos1 = (pos1 + v1) % L
            out1.append(txt[pos1])
            pos0 = (pos0 + v0) % L
            out0.append(txt[pos0])
        add_seed(f"idx_{tname}_{bname}_step1", "".join(out1).encode())
        add_seed(f"idx_{tname}_{bname}_step0", "".join(out0).encode())

# F) El corte en el indice 64 de DBBI ('beeggecbe', 9 letras primas en indices 64..72) y de FAED
dbbi_at64_9  = DBBI[64:73]   # 'beeggecbe'
dbbi_from64  = DBBI[64:]     # 27 letras (27 = 3^3!)
dbbi_to64    = DBBI[:64]     # 64 letras exactas!
faed_to64    = FAED[:64]
faed_from64  = FAED[64:]
faed_at64_64 = FAED[64:128]
faed_at104   = FAED[103:103+64]

for lbl, s in [
    ("dbbi_at64_9", dbbi_at64_9),
    ("dbbi_from64_27", dbbi_from64),
    ("dbbi_to64_64", dbbi_to64),
    ("faed_to64_64", faed_to64),
    ("faed_from64", faed_from64),
    ("faed_at64_64", faed_at64_64),
    ("faed_at104_64", faed_at104),
]:
    add_str_variants(lbl, s)

print(f"\nTotal semillas generadas en Experimento 24: {len(seeds)}")

ORACLES = [
    ("SALPH",  base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")),
    ("P32",    base64.b64decode("U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46zgKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4")),
    ("URLBLOB", base64.b64decode("".join((BASE_DIR / "ct_urlblob.txt").read_text().split()))),
    ("COSMIC",  base64.b64decode("".join((BASE_DIR / "ct_cosmic.txt").read_text().split()))),
]

def evp_md5(pw: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 6:
        return False
    pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr >= 0.80

hits = []
tested = 0
for sname, sbytes in seeds.items():
    h1 = hashlib.sha256(sbytes).digest()
    h1_hex = h1.hex().encode()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()
    for oname, blob in ORACLES:
        salt = blob[8:16]
        enc  = blob[16:]
        for vname, pwb in [("raw", sbytes), ("sha1_raw", h1), ("sha1_hex", h1_hex), ("sha2_hex", h2_hex)]:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc)
                tested += 1
                if check_pt(pt):
                    body = pt[:-pt[-1]]
                    hits.append((oname, sname, vname, kname, body))

print(f"Total desencripciones ejecutadas en Experimento 24: {tested}")
print(f"Hits encontrados: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

