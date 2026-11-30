#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATAQUE INTEGRAL FRENTE A (Fase 0 / Yellow-Blue-Primes / #FEFEFE / dbbi 7x13)
Y FRENTE B (Oráculos locales: salph_inner, p32_trailing, urlblob + spans del Arquitecto)
contra los 4 blobs reales verificados de Hosterjack:
  1. ct_salphaseion.txt  (80B ct, salt 3ab585348552415d)
  2. ct_p32_trailing.txt (80B ct, salt b45a5e3d827593ca)
  3. ct_urlblob.txt      (96B ct, salt 74c974e3f92e64b5)
  4. ct_cosmic.txt       (1328B ct, salt 2d3f6fe06dc950e6)
"""
import base64, hashlib, json, re, itertools
from Crypto.Cipher import AES

BASE = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar los 4 blobs reales
BLOBS = {}
for name in ["salphaseion", "p32_trailing", "urlblob", "cosmic"]:
    b64 = open(f"{BASE}\\ct_{name}.txt", "r", encoding="utf-8").read().strip()
    raw = base64.b64decode("".join(b64.split()))
    assert raw[:8] == b"Salted__"
    BLOBS[name] = (raw[8:16], raw[16:])
    print(f"Cargado {name:13s}: salt={raw[8:16].hex()} ct_len={len(raw[16:])}")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad):
        return False
    body = pt[:-pad]
    if len(body) < 4:
        return False
    printable = sum(1 for b in body if 32 <= b < 127 or b in (9, 10, 13))
    return (printable / len(body)) >= 0.85

# Cargar datos exactos de matrix.js
matrix_js = open(f"{BASE}\\hj_content_matrix.js", encoding="utf-8").read()
m_json = json.loads(matrix_js[matrix_js.find("{"):matrix_js.rfind("}")+1])
GRID = m_json["grid"]
BLUE = [tuple(x) for x in m_json["blue"]]
YELLOW = [tuple(x) for x in m_json["yellow"]]
SPIRAL = [tuple(x) for x in m_json["spiral"]]
FEFEFE = tuple(m_json["fefefe"][0])  # (7, 4) 0-based
URL_STR = m_json["decoded"]          # 'gsmg.io/theseedisplanted'

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# ==============================================================================
# FRENTE A: Extracción exhaustiva de Fase 0 (Yellow, Blue, Primes, #FEFEFE) y dbbi (7x13)
# ==============================================================================
spiral_idx_0 = {pos: i for i, pos in enumerate(SPIRAL)}
spiral_idx_1 = {pos: i + 1 for i, pos in enumerate(SPIRAL)}
rowmaj_idx_0 = {(r, c): r * 14 + c for r in range(14) for c in range(14)}
rowmaj_idx_1 = {(r, c): r * 14 + c + 1 for r in range(14) for c in range(14)}

# Posiciones de caracteres (0..23 y 1..24) marcadas por Azul y Amarillo
blue_char_0 = sorted(spiral_idx_0[p] // 8 for p in BLUE)
blue_char_1 = [x + 1 for x in blue_char_0]
yellow_char_0 = sorted(spiral_idx_0[p] // 8 for p in YELLOW)
yellow_char_1 = [x + 1 for x in yellow_char_0]

print("\n--- FRENTE A: Datos de Fase 0 (Génesis 14x14) ---")
print("Blue char pos (1-based):", blue_char_1)
print("Yellow char pos (1-based):", yellow_char_1)
print("Blue chars:", "".join(URL_STR[i] for i in blue_char_0))
print("Yellow chars:", "".join(URL_STR[i] for i in yellow_char_0))
print("Blue prime char pos (1-based):", [x for x in blue_char_1 if is_prime(x)])
print("Yellow prime char pos (1-based):", [x for x in yellow_char_1 if is_prime(x)])

frente_a_vals = set()

# 1. Índices de celdas azules y amarillas (espiral, row-major, char-index, 0/1-based, filtrados por primos)
for idx_map in (spiral_idx_0, spiral_idx_1, rowmaj_idx_0, rowmaj_idx_1):
    b_all = [idx_map[p] for p in BLUE]
    y_all = [idx_map[p] for p in YELLOW]
    b_spiral_ord = sorted(b_all)
    y_spiral_ord = sorted(y_all)
    for b_list in (b_all, b_spiral_ord, [x for x in b_all if is_prime(x)], [x for x in b_spiral_ord if is_prime(x)]):
        for y_list in (y_all, y_spiral_ord, [x for x in y_all if is_prime(x)], [x for x in y_spiral_ord if is_prime(x)]):
            bs = "".join(map(str, b_list))
            ys = "".join(map(str, y_list))
            frente_a_vals.update([bs, ys, ys + bs, bs + ys, str(sum(b_list)), str(sum(y_list)), str(sum(b_list)+sum(y_list))])

# 2. Posiciones de caracteres URL (1..24 y 0..23)
for b_c, y_c in [(blue_char_1, yellow_char_1), (blue_char_0, yellow_char_0)]:
    bp = [x for x in b_c if is_prime(x)]
    yp = [x for x in y_c if is_prime(x)]
    for bl in (b_c, bp):
        for yl in (y_c, yp):
            bs = "".join(map(str, bl))
            ys = "".join(map(str, yl))
            frente_a_vals.update([ys + bs, bs + ys, ys, bs])
            # Caracteres de la URL en esas posiciones
            b_ch = "".join(URL_STR[x - (1 if b_c is blue_char_1 else 0)] for x in bl)
            y_ch = "".join(URL_STR[x - (1 if y_c is yellow_char_1 else 0)] for x in yl)
            frente_a_vals.update([y_ch + b_ch, b_ch + y_ch, y_ch, b_ch])

# 3. "Zero out" de caracteres primos en URL_STR y en otros textos clave
for base_str in [URL_STR, "theseedisplanted", "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"]:
    # Eliminar o conservar posiciones primas (0-based y 1-based)
    keep_p1 = "".join(ch for i, ch in enumerate(base_str, 1) if is_prime(i))
    drop_p1 = "".join(ch for i, ch in enumerate(base_str, 1) if not is_prime(i))
    zero_p1 = "".join("0" if is_prime(i) else ch for i, ch in enumerate(base_str, 1))
    keep_p0 = "".join(ch for i, ch in enumerate(base_str) if is_prime(i))
    drop_p0 = "".join(ch for i, ch in enumerate(base_str) if not is_prime(i))
    frente_a_vals.update([keep_p1, drop_p1, zero_p1, keep_p0, drop_p0])

# 4. Análisis de dbbi (91 = 7x13 y 13x7) con fefefe=101010 y primos {2,3,5,7}
bloques = json.load(open(f"{BASE}\\bloques_salphaseion.json"))
dbbi = bloques["dbbi"]
faed = bloques["faed"]

# En dbbi: a=1..i=9 y a=0..i=8
for offset in (0, 1):
    vals = [ord(c) - ord('a') + offset for c in dbbi]
    # Filtrar solo primos {2,3,5,7}
    p_only = "".join(str(v) for v in vals if v in (2, 3, 5, 7))
    np_only = "".join(str(v) for v in vals if v not in (2, 3, 5, 7))
    # Binario: primo=1, no-primo=0 (y viceversa)
    bits_p1 = "".join("1" if v in (2, 3, 5, 7) else "0" for v in vals)
    bits_p0 = "".join("0" if v in (2, 3, 5, 7) else "1" for v in vals)
    frente_a_vals.update([p_only, np_only, bits_p1, bits_p0])
    # En matriz 7x13 y 13x7: sumas de filas y columnas
    for R, C in [(7, 13), (13, 7)]:
        grid_d = [vals[r*C:(r+1)*C] for r in range(R)]
        rsums = [sum(row) for row in grid_d]
        csums = [sum(grid_d[r][c] for r in range(R)) for c in range(C)]
        rs_str = "".join(map(str, rsums))
        cs_str = "".join(map(str, csums))
        frente_a_vals.update([rs_str, cs_str, rs_str + cs_str, cs_str + rs_str])
        # Filas/columnas primas
        r_primes = "".join(str(rsums[r]) for r in range(R) if is_prime(r+1))
        c_primes = "".join(str(csums[c]) for c in range(C) if is_prime(c+1))
        frente_a_vals.update([r_primes, c_primes, r_primes + c_primes])

print(f"Candidatos únicos generados en Frente A: {len(frente_a_vals)}")

# ==============================================================================
# FRENTE B: Oráculos pequeños (salph_inner, p32_trailing, urlblob) + Spans del Arquitecto
# ==============================================================================
frente_b_vals = set()

# 1. Todos los substrings / spans del discurso del Arquitecto ("lastwordsbeforearchichoice")
arch_wt = open(f"{BASE}\\hj_assets_js_views_walkthrough.js", encoding="utf-8").read()
m_arch = re.search(r"const ARCH = '([a-z]+)';", arch_wt)
ARCH = m_arch.group(1) if m_arch else ""
print(f"Longitud del discurso del Arquitecto (ARCH): {len(ARCH)} chars")

# Substrings finales de ARCH (las "últimas palabras" antes de la elección)
for L in range(1, min(120, len(ARCH) + 1)):
    frente_b_vals.add(ARCH[-L:])
# Substrings antes de palabras clave en ARCH ("choice", "theone", "ciaobellao", "bullshit", "privatekey")
for kw in ["ciaobellao", "ciaobella", "ireallyhopeyouretheone", "goodlucknevertheless", "privatekey", "sourcecodes", "primebasics"]:
    pos = ARCH.find(kw)
    if pos != -1:
        for L in range(4, 80):
            if pos - L >= 0:
                frente_b_vals.add(ARCH[pos-L:pos])
                frente_b_vals.add(ARCH[pos:pos+len(kw)])

# Frases reales del Arquitecto en la película Matrix Reloaded justo antes de la elección de Neo
matrix_arch_quotes = [
    "concordantlywhileyourfirstquestionmaybethemostpertinentyoumayormaynotrealizeitISalsoirrelevant",
    "therearetwodoors",
    "thedoortoyourrightleadstothesourceandthetemporarydisseminationofyourcode",
    "thedoortoyourleftleadsbacktothematrixtoherandtotheendofyourpecies",
    "asyouadequatelyputtheproblemischoice",
    "theproblemischoice",
    "butwealreadyknowwhatyouaregoingtododontwe",
    "ifIwereyouIwouldhopethatwedontmeetagain",
    "wedontmeetagain",
    "hopeisthequintessentialhumanillusion",
    "simultaneouslythesourceofyourgreateststrengthandyourgreatestweakness",
    "denialisthemostpredictableofallhumanresponses",
    "ciaobella",
    "ciaobellao",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "ireallyhopeyouretheoneciaobellao",
    "hopeyouretheoneciaobellao",
    "youretheoneciaobellao",
]
for q in matrix_arch_quotes:
    frente_b_vals.add(q)
    frente_b_vals.add(q.lower())

# 2. Combinaciones de tokens de SalPhaseIon para salph_inner
salph_tokens = [
    "dbbi", "matrixsumlist", "faed", "lastwordsbeforearchichoice",
    "thispassword", "sha256", "shabef", "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand", "enter", "anstoo", "fanstoo",
    "shabefanstoo", "sha256anstoo", "sha256fanstoo",
    "610876654997879", "8108108736759668",
    "6108766549978798108108736759668", "8108108736759668610876654997879",
    "101", "104", "103", "163", "140",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT", "hashthetext",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf", "THEMATRIXHASYOU", "thematrixhasyou",
    "FUBCDORA.LETHINGKYMVPS.JQZXW", "FUBCDORA.LETHINGKYMVPS/JQZXW",
    "fubcdkingoraclequeenthingkymvps", "afubcdkingandoraclequeenthingkymvps",
    "salvation", "Salvation", "SALVATION", "salphaseion", "SalPhaseIon",
]
for t in salph_tokens:
    frente_b_vals.add(t)
    # también sha256 de cada token individual para combinar
for r in range(2, 4):
    for comb in itertools.permutations([
        "matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword",
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "sha256", "anstoo", "fanstoo", "610876654997879", "8108108736759668"
    ], r):
        frente_b_vals.add("".join(comb))

print(f"Candidatos únicos generados en Frente B: {len(frente_b_vals)}")

# ==============================================================================
# EJECUCIÓN CONTRA LOS 4 ORÁCULOS / BLOBS REALES
# ==============================================================================
all_cands = frente_a_vals | frente_b_vals

# Añadir transformaciones de involución (invertir string, invertir bits/bytes como H8)
expanded = set()
for c in all_cands:
    if not c: continue
    expanded.add(c)
    expanded.add(c[::-1])

print(f"\nProbando {len(expanded)} candidatos base (x4 modos KDF/hash = {len(expanded)*4} pruebas por blob)...")

hits = 0
for idx, cand in enumerate(expanded):
    b_raw = cand.encode("utf-8", "ignore")
    b_sha_low = hashlib.sha256(b_raw).hexdigest().encode("ascii")
    b_sha_up  = hashlib.sha256(b_raw).hexdigest().upper().encode("ascii")
    
    for bname, (salt, ct) in BLOBS.items():
        for pw_bytes, mode in [(b_raw, "raw"), (b_sha_low, "sha256_low"), (b_sha_up, "sha256_up")]:
            # 1) EVP_BytesToKey(SHA-256) - el estándar confirmado de GSMG
            k, iv = evp_sha256(pw_bytes, salt)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            if check_pt(pt):
                pad = pt[-1]
                print(f"\n★★★ ¡IMPACTO EN {bname}! [evp_sha256 | {mode}] cand={cand[:80]!r}")
                print(f"Plaintext ({len(pt)-pad}B): {pt[:-pad]!r}")
                hits += 1
            # 2) EVP_BytesToKey(MD5)
            k, iv = evp_md5(pw_bytes, salt)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            if check_pt(pt):
                pad = pt[-1]
                print(f"\n★★★ ¡IMPACTO EN {bname}! [evp_md5 | {mode}] cand={cand[:80]!r}")
                print(f"Plaintext ({len(pt)-pad}B): {pt[:-pad]!r}")
                hits += 1

print(f"\nBarrido Frente A + B completado. Impactos confirmados: {hits}")

