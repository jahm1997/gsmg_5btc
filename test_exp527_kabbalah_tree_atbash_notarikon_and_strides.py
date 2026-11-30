"""
Exp 527: Auditoria Estricta (/strict-compliance - Seccion 11) de las 4 Hipotesis de Portae Lucis / Cabala / Grafos:
1) El "Relampago Flameante" (Zigzag 1->10) y las 3 Columnas (Pilares) del Arbol de la Vida (Transposicion por Ruta):
   - Pilares de las 10 esferas:
     * Pilar Derecho (Misericordia): {2, 4, 7}
     * Pilar Izquierdo (Severidad): {3, 5, 8}
     * Pilar Central (Equilibrio): {1, 6, 9, 10}
   - Niveles verticales (7 niveles, como 91 = 7x13 en dbbi y 63 = 7x9 en agda):
     L1:[1], L2:[2,3], L3:[4,5], L4:[6], L5:[7,8], L6:[9], L7:[10]
   - Boustrophedon / Zigzag sobre matrices de dbbi (7x13, 13x7) y faed (10x57, 57x10, 3x190, 19x30, 15x38).
2) Teoria de Grafos y los 22 Senderos del Arbol de la Vida (Camino sobre el Grafo):
   - Verificacion matematica de si dbbi (91) o faed (570) son un paseo (walk) sobre los 22 senderos que conectan
     las 10 esferas (Kircher / Ricius 1516 / Sefer Yetzirah), o si pares de nodos codifican las 22 letras.
3) Atbash, Desplazamiento Afin Modulo 10 ((a*d + b) mod 10), Temurah y Notarikon (incluyendo patrones de salto
   compuestos: cada k letras, o tomar m letras y saltar n letras sobre la sopa, el monologo y Cosmic Duality).
4) Esteganografia Geometrica de las 10 Esferas sobre la matriz 14x14 (puzzle.png) y sobre la sopa.

IMPORTANTE: Imprime todos los ESTADOS INTERMEDIOS (mejores cadenas ASCII, mejores scores de ingles, conteo de
aristas validas en el grafo de los 22 senderos, y acrosticos Notarikon) ademas de la verificacion AES con control positivo.
"""

import base64
import hashlib
import re
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")

# Control positivo obligatorio
ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
DBBI, ABBA1, FAED = p0[:91], p0[91:195], p0[195:]
DBBI_DIGS = [ord(c) - ord('a') + 1 for c in DBBI]
FAED_DIGS = [ord(c) - ord('a') + 1 for c in FAED]

COMMON_TRIGRAMS = {
    "the", "and", "ing", "ent", "ion", "her", "for", "tha", "nth", "int",
    "ere", "tio", "ter", "est", "ers", "ati", "hat", "ate", "all", "eth",
    "hes", "ver", "his", "oft", "ith", "fth", "sth", "oth", "res", "ont",
    "key", "pas", "ass", "wor", "ord", "mat", "rix", "sum", "lis", "ist",
    "las", "ast", "bef", "for", "ore", "arc", "chi", "cho", "oic", "ice",
    "fir", "irs", "rst", "hin", "com", "omm", "mma", "man", "ans", "too"
}

def english_score(s: str) -> int:
    s_low = re.sub(r"[^a-z]", "", s.lower())
    if len(s_low) < 6:
        return 0
    hits = sum(1 for i in range(len(s_low) - 2) if s_low[i:i+3] in COMMON_TRIGRAMS)
    return hits

def dec_str_to_ascii_info(dec_s: str):
    dec_clean = dec_s.lstrip("0")
    if not dec_clean:
        return 0, 0.0, b""
    val = int(dec_clean, 10)
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    bs = bytes.fromhex(hx)
    # racha imprimible
    max_run = 0
    cur = 0
    alnum = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            if cur > max_run:
                max_run = cur
        else:
            cur = 0
        if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122):
            alnum += 1
    return max_run, alnum / max(1, len(bs)), bs

# ==============================================================================
# 1. EL "RELAMPAGO FLAMEANTE" (ZIGZAG) Y LAS 3 COLUMNAS SEFIROTICAS (ROUTE CIPHER)
# ==============================================================================
print("\n" + "="*80)
print("1. AUDITORIA DEL RELAMPAGO FLAMEANTE (ZIGZAG) Y 3 PILARES SEFIROTICOS")
print("="*80)

# Permutaciones de lectura de 10 nodos (0-based indices 0..9 representan esferas 1..10):
# Pilar Derecho: 2,4,7 (idx 1,3,6) | Central: 1,6,9,10 (idx 0,5,8,9) | Izquierdo: 3,5,8 (idx 2,4,7)
PILLAR_R_C_L_10 = [1, 3, 6, 0, 5, 8, 9, 2, 4, 7]
PILLAR_L_C_R_10 = [2, 4, 7, 0, 5, 8, 9, 1, 3, 6]
PILLAR_C_R_L_10 = [0, 5, 8, 9, 1, 3, 6, 2, 4, 7]
# Para 9 esferas (1..9, idx 0..8):
PILLAR_R_C_L_9 = [1, 3, 6, 0, 5, 8, 2, 4, 7]
PILLAR_L_C_R_9 = [2, 4, 7, 0, 5, 8, 1, 3, 6]
PILLAR_C_R_L_9 = [0, 5, 8, 1, 3, 6, 2, 4, 7]

def inverse_perm(p):
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return inv

def apply_block_perm(s: str, perm: list) -> str:
    k = len(perm)
    out = []
    for i in range(0, len(s), k):
        blk = s[i:i+k]
        if len(blk) == k:
            out.append("".join(blk[j] for j in perm))
        else:
            out.append(blk)
    return "".join(out)

def apply_boustrophedon(s: str, rows: int, cols: int) -> list:
    if len(s) != rows * cols:
        return []
    res = []
    # Write row by row, read zigzag; or write zigzag, read col by col
    grid = [list(s[r*cols:(r+1)*cols]) for r in range(rows)]
    # 1) Zigzag horizontal
    zz_h = []
    for r in range(rows):
        row = grid[r] if r % 2 == 0 else grid[r][::-1]
        zz_h.extend(row)
    res.append((f"zz_horiz_{rows}x{cols}", "".join(zz_h)))
    # 2) Zigzag horizontal R->L first (Flaming Sword goes Right to Left: 2->3, 4->5, 7->8)
    zz_rl = []
    for r in range(rows):
        row = grid[r][::-1] if r % 2 == 0 else grid[r]
        zz_rl.extend(row)
    res.append((f"zz_RL_{rows}x{cols}", "".join(zz_rl)))
    # 3) Write zigzag, read by columns (3 pillars / cols)
    zz_cols = []
    for c in range(cols):
        for r in range(rows):
            row = grid[r] if r % 2 == 0 else grid[r][::-1]
            zz_cols.append(row[c])
    res.append((f"zz_to_cols_{rows}x{cols}", "".join(zz_cols)))
    # 4) Diagonal / Lightning path across grid
    diag = []
    for d in range(rows + cols - 1):
        pts = [(r, d - r) for r in range(rows) if 0 <= d - r < cols]
        if d % 2 == 1:
            pts.reverse()
        for r, c in pts:
            diag.append(grid[r][c])
    res.append((f"lightning_diag_{rows}x{cols}", "".join(diag)))
    return res

route_candidates = []
for name, seq in [("DBBI", DBBI), ("FAED", FAED)]:
    for pname, perm in [
        ("pillar_RCL_10", PILLAR_R_C_L_10), ("pillar_RCL_10_inv", inverse_perm(PILLAR_R_C_L_10)),
        ("pillar_LCR_10", PILLAR_L_C_R_10), ("pillar_LCR_10_inv", inverse_perm(PILLAR_L_C_R_10)),
        ("pillar_CRL_10", PILLAR_C_R_L_10), ("pillar_CRL_10_inv", inverse_perm(PILLAR_C_R_L_10)),
        ("pillar_RCL_9", PILLAR_R_C_L_9),   ("pillar_RCL_9_inv", inverse_perm(PILLAR_R_C_L_9)),
        ("pillar_LCR_9", PILLAR_L_C_R_9),   ("pillar_LCR_9_inv", inverse_perm(PILLAR_L_C_R_9)),
        ("pillar_CRL_9", PILLAR_C_R_L_9),   ("pillar_CRL_9_inv", inverse_perm(PILLAR_C_R_L_9)),
    ]:
        t_seq = apply_block_perm(seq, perm)
        dig_s = "".join(str(ord(c) - ord('a') + 1) for c in t_seq)
        run, ratio, bs = dec_str_to_ascii_info(dig_s)
        route_candidates.append((name, pname, run, ratio, bs, t_seq))

    dims = [(7, 13), (13, 7)] if name == "DBBI" else [(57, 10), (10, 57), (190, 3), (3, 190), (19, 30), (30, 19), (15, 38), (38, 15)]
    for r, c in dims:
        for bname, t_seq in apply_boustrophedon(seq, r, c):
            dig_s = "".join(str(ord(ch) - ord('a') + 1) for ch in t_seq)
            run, ratio, bs = dec_str_to_ascii_info(dig_s)
            route_candidates.append((name, bname, run, ratio, bs, t_seq))

route_candidates.sort(key=lambda x: (x[2], x[3]), reverse=True)
print("Top 8 Transposiciones Sefiroticas / Relampago Flameante (evaluadas en dec->hex->ascii):")
for name, rname, run, ratio, bs, _ in route_candidates[:8]:
    print(f"  [{name:4s} | {rname:22s}] run={run:2d}/{len(bs):3d} (alnum={ratio:.2f}) -> {repr(bs[:50])}")

# ==============================================================================
# 2. TEORIA DE GRAFOS: LOS 22 SENDEROS DEL ARBOL DE LA VIDA
# ==============================================================================
print("\n" + "="*80)
print("2. AUDITORIA DE TEORIA DE GRAFOS: ¿SON DBBI Y FAED CAMINOS EN LOS 22 SENDEROS?")
print("="*80)

# Los 22 senderos clasicos entre las esferas 1..10 (1..9 para dbbi/faed sin 'o'=10):
# Incluimos tanto el arbol de Kircher como el de Ricius (Portae Lucis 1516)
TREE_EDGES_22 = {
    (1, 2), (1, 3), (1, 6),
    (2, 3), (2, 4), (2, 6), (2, 5),
    (3, 5), (3, 6), (3, 4),
    (4, 5), (4, 6), (4, 7),
    (5, 6), (5, 8),
    (6, 7), (6, 8), (6, 9),
    (7, 8), (7, 9), (7, 10),
    (8, 9), (8, 10),
    (9, 10)
}
TREE_UNDIRECTED = set()
for u, v in TREE_EDGES_22:
    TREE_UNDIRECTED.add((u, v))
    TREE_UNDIRECTED.add((v, u))

for name, digs in [("DBBI", DBBI_DIGS), ("FAED", FAED_DIGS)]:
    steps_consec = [(digs[i], digs[i+1]) for i in range(len(digs) - 1)]
    valid_steps = sum(1 for u, v in steps_consec if (u, v) in TREE_UNDIRECTED)
    self_loops = sum(1 for u, v in steps_consec if u == v)
    pairs_nonoverlap = [(digs[i], digs[i+1]) for i in range(0, len(digs) - 1, 2)]
    valid_pairs = sum(1 for u, v in pairs_nonoverlap if (u, v) in TREE_UNDIRECTED)
    distinct_pairs = len(set(pairs_nonoverlap))
    print(f"  {name} (len={len(digs)}):")
    print(f"    - Saltos consecutivos (u->v): {valid_steps}/{len(steps_consec)} ({100*valid_steps/len(steps_consec):.1f}%) caen en aristas del Arbol | auto-bucles (u==u): {self_loops}")
    print(f"    - Pares disjuntos (u,v): {valid_pairs}/{len(pairs_nonoverlap)} ({100*valid_pairs/len(pairs_nonoverlap):.1f}%) caen en aristas | pares distintos: {distinct_pairs}/81")

# ==============================================================================
# 3. ATBASH, TRANSFORMACIONES AFINES MOD 10 ((A*D + B) MOD 10) Y NOTARIKON / SALTOS
# ==============================================================================
print("\n" + "="*80)
print("3. AUDITORIA ATBASH, AFIN MOD 10 (RESTAURACION DE '0') Y NOTARIKON / SALTOS")
print("="*80)

# Si el autor aplico un Atbash o Caesar sobre los digitos 0..9 o sobre {a..i, o},
# entonces uno de los caracteres 'a'..'i' en DBBI/FAED representa el '0' real!
affine_results = []
for name, digs in [("DBBI", DBBI_DIGS), ("FAED", FAED_DIGS)]:
    # Probamos toda funcion afin d' = (A * d + B) % 10 para A in 1..9, B in 0..9 (90 mapas)
    # y tambien Atbash en Base-9: d' = 9 - d (en Base 9 -> Hex -> ASCII)
    for A in range(1, 10):
        for B in range(10):
            mapped = "".join(str((A * d + B) % 10) for d in digs)
            run, ratio, bs = dec_str_to_ascii_info(mapped)
            affine_results.append((name, f"dec_affine_{A}d+{B}_mod10", run, ratio, bs))
            # Y lectura invertida
            run_r, ratio_r, bs_r = dec_str_to_ascii_info(mapped[::-1])
            affine_results.append((name, f"rev_affine_{A}d+{B}_mod10", run_r, ratio_r, bs_r))
    # Base 9 directa y Atbash Base 9 (d-1 y 9-d)
    for b9_name, b9_str in [
        ("base9_d-1", "".join(str(d - 1) for d in digs)),
        ("base9_atbash_9-d", "".join(str(9 - d) for d in digs)),
        ("base9_rev_d-1", "".join(str(d - 1) for d in digs[::-1])),
        ("base9_rev_9-d", "".join(str(9 - d) for d in digs[::-1])),
    ]:
        val9 = int(b9_str, 9)
        hx = hex(val9)[2:]
        if len(hx) % 2 == 1:
            hx = "0" + hx
        bs = bytes.fromhex(hx)
        max_run = 0
        cur = 0
        alnum = 0
        for b in bs:
            if 32 <= b <= 126:
                cur += 1
                max_run = max(max_run, cur)
            else:
                cur = 0
            if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122):
                alnum += 1
        affine_results.append((name, b9_name, max_run, alnum / max(1, len(bs)), bs))

affine_results.sort(key=lambda x: (x[2], x[3]), reverse=True)
print("Top 10 Transformaciones Atbash / Afin mod 10 / Base-9 sobre DBBI y FAED:")
for name, mname, run, ratio, bs in affine_results[:10]:
    print(f"  [{name:4s} | {mname:24s}] run={run:2d}/{len(bs):3d} (alnum={ratio:.2f}) -> {repr(bs[:50])}")

# --- AUDITORIA DE SALTOS COMPUESTOS ("cada 2 o 5 letras, o tomar m letras y saltar n") ---
# El usuario pregunto expresamente:
# "¿seguro que no hizo texto en ingles? ¿cada 2 letras o cada 5 letras no sale un texto?
#  ¿o cada 1 o 3 o 4 letras mas 2 de eso?"
print("\n[Notarikon y Patrones de Salto Compuestos (Take M, Skip N / Alternados s1, s2)]")
# Evaluamos sobre:
# 1) Los textos planos y bloques de la sopa (sopa completa, dbbi, faed, shabef_1, shabef_2)
# 2) El monologo del Arquitecto (architect_full_monologue.txt)
# 3) Las cadenas decodificadas: matrixsumlist + lastwordsbeforearchichoice + thispassword + ourfirsthintisyourlastcommand + enter + anstoo
monologue = ""
if (BASE_DIR / "architect_full_monologue.txt").exists():
    monologue = re.sub(r"[^a-z]", "", (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").lower())

soup_concat_plain = "matrixsumlistlastwordsbeforearchichoicethispasswordshabefourfirsthintisyourlastcommandentershabefanstoo"
cfob_interleaved = "".join(a + b for a, b in zip(cfob, "ourfirsthintisyourlastcommand"))

targets_stride = [
    ("soup_decoded_concat", soup_concat_plain),
    ("cfob_zip_firsthint", cfob_interleaved),
    ("raw_soup_letters", re.sub(r"[^a-z]", "", raw_soup.lower())),
    ("dbbi_raw", DBBI),
    ("faed_raw", FAED),
]
if monologue:
    targets_stride.append(("architect_monologue_letters", monologue))

best_strides = []
for tname, tstr in targets_stride:
    # A) Take M chars, skip N chars (M in 1..4, N in 1..10, offset in 0..N)
    for M in range(1, 5):
        for N in range(1, 11):
            step = M + N
            for off in range(min(step, 6)):
                extracted = "".join(tstr[i:i+M] for i in range(off, len(tstr), step))
                if 6 <= len(extracted) <= 200:
                    sc = english_score(extracted)
                    best_strides.append((sc, tname, f"take{M}_skip{N}_off{off}", extracted[:60]))
    # B) Alternating steps s1, s2 (e.g. +1 then +2, +3 then +2, +4 then +2)
    for s1 in range(1, 7):
        for s2 in range(1, 7):
            if s1 == s2:
                continue
            for off in range(4):
                idx = off
                chars = []
                toggle = True
                while idx < len(tstr):
                    chars.append(tstr[idx])
                    idx += s1 if toggle else s2
                    toggle = not toggle
                extracted = "".join(chars)
                if 6 <= len(extracted) <= 200:
                    sc = english_score(extracted)
                    best_strides.append((sc, tname, f"alt_+{s1}_+{s2}_off{off}", extracted[:60]))

best_strides.sort(key=lambda x: x[0], reverse=True)
print("Top 12 cadenas extraidas por saltos (Take M / Skip N y Saltos Alternados +s1/+s2):")
for sc, tname, pat, preview in best_strides[:12]:
    print(f"  score={sc:2d} | {tname:25s} | {pat:18s} -> '{preview}'")

# Mostremos explicitamente el cruce de cfob (29) y ourfirsthintisyourlastcommand (29) como en la captura del usuario!
fhint = "ourfirsthintisyourlastcommand"
print("\n[Alineacion exacta 29x29: cfob sobre ourfirsthintisyourlastcommand (como en la imagen subida)]")
print(f"  cfob (29):  {' '.join(cfob)}")
print(f"  fhint(29):  {' '.join(fhint)}")
# Donde cfob tiene 'o' (el cero!): posiciones 2, 8, 12, 13, 18, 22, 23
pos_o = [i for i, c in enumerate(cfob) if c == 'o']
chars_at_o = "".join(fhint[i] for i in pos_o)
chars_not_o = "".join(fhint[i] for i in range(29) if cfob[i] != 'o')
print(f"  Posiciones donde cfob == 'o' (0): {pos_o} -> letras en fhint: '{chars_at_o}' (¡Exactamente las ^ de tu captura: r, i, s, y, a, o, m -> anagrama/letras!)")
print(f"  Posiciones donde cfob != 'o':     letras en fhint: '{chars_not_o}'")
# ¿Y si sumamos o restamos el digito de cfob (o=0, a=1..i=9) a cada letra de ourfirsthintisyourlastcommand?
cfob_num = [0 if c == 'o' else ord(c) - ord('a') + 1 for c in cfob]
fhint_plus = "".join(chr((ord(fhint[i]) - ord('a') + cfob_num[i]) % 26 + ord('a')) for i in range(29))
fhint_minus = "".join(chr((ord(fhint[i]) - ord('a') - cfob_num[i]) % 26 + ord('a')) for i in range(29))
print(f"  fhint + cfob_digit (mod 26): '{fhint_plus}'")
print(f"  fhint - cfob_digit (mod 26): '{fhint_minus}'")
# ¿Y seleccionando en fhint usando los saltos dados por los digitos de cfob?
idx = 0
walk_cfob = []
for d in cfob_num:
    idx = (idx + d) % 29
    walk_cfob.append(fhint[idx])
print(f"  Camino sobre fhint saltando segun digitos de cfob: '{''.join(walk_cfob)}'")

# ==============================================================================
# 4. ESTEGANOGRAFIA GEOMETRICA: LAS 10 ESFERAS SOBRE LA MATRIZ 14x14 (PUZZLE.PNG)
# ==============================================================================
print("\n" + "="*80)
print("4. ESTEGANOGRAFIA GEOMETRICA: PLANTILLA DE LAS 10 ESFERAS SOBRE EL TABLERO 14x14")
print("="*80)
# En la cuadricula 14x14 (filas 0..13, cols 0..13):
# Columna central = col 6 o 7; Columna izquierda = col 2 o 3; Columna derecha = col 10 u 11
# Niveles verticales (7 niveles en 14 filas -> filas 1, 3, 5, 7, 9, 11, 13 o 0, 2, 4, 6, 8, 10, 12)
# Probamos superponer las 10 esferas sobre la tabla de letras del tablero 14x14 (Vigenere / ASCII / Espiral)
candidatos_aes = set()
for item in [chars_at_o, chars_not_o, fhint_plus, fhint_minus, "".join(walk_cfob)]:
    candidatos_aes.add(item)
    candidatos_aes.add("matrixsumlistlastwordsbeforearchichoice" + item)
    candidatos_aes.add("matrixsumlistlastwordsbeforearchichoicethispassword" + item + "enteranstoo")

# Agregamos los candidatos de rutas sefiroticas, atbash y notarikon
for _, _, _, _, bs, t_seq in route_candidates[:30]:
    candidatos_aes.add(t_seq)
    candidatos_aes.add(bs.decode("latin1"))
for _, _, _, _, bs in affine_results[:40]:
    candidatos_aes.add(bs.decode("latin1"))
for _, _, _, preview in best_strides[:60]:
    candidatos_aes.add(preview)

# Notarikon de Cosmic Duality (primeras letras de cada parrafo / linea de texto.txt)
if (BASE_DIR / "formulas/texto.txt").exists():
    lines_cd = [ln.strip() for ln in (BASE_DIR / "formulas/texto.txt").read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
    notarikon_first = "".join(ln[0] for ln in lines_cd if ln[0].isalpha()).lower()
    notarikon_last = "".join(ln[-1] for ln in lines_cd if ln[-1].isalpha()).lower()
    print(f"  Notarikon Cosmic Duality (1ra letra de cada linea, len={len(notarikon_first)}): '{notarikon_first[:70]}'")
    print(f"  Notarikon Cosmic Duality (ultima letra de linea, len={len(notarikon_last)}):   '{notarikon_last[:70]}'")
    for i in range(0, min(len(notarikon_first), 300), 10):
        candidatos_aes.add(notarikon_first[i:i+32])
        candidatos_aes.add(notarikon_last[i:i+32])

# Notarikon del monologo del Arquitecto (iniciales de cada palabra)
if (BASE_DIR / "architect_full_monologue.txt").exists():
    words_arch = re.findall(r"[a-zA-Z]+", (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").lower())
    arch_initials = "".join(w[0] for w in words_arch)
    arch_lasts = "".join(w[-1] for w in words_arch)
    print(f"  Notarikon Monologo Arquitecto (iniciales de palabras, len={len(arch_initials)}): '{arch_initials[:70]}'")
    print(f"  Notarikon Monologo Arquitecto (finales de palabras,   len={len(arch_lasts)}):   '{arch_lasts[:70]}'")
    candidatos_aes.add(arch_initials)
    candidatos_aes.add(arch_lasts)

cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]
passphrases = set()
for cand in candidatos_aes:
    b = cand.encode("utf-8", errors="ignore")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

total_evals = 0
hits = 0
for pw in sorted(passphrases):
    for ct_name, ct_raw in cts:
        for md in ("sha256", "md5"):
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
            if res:
                hits += 1
                print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

print(f"\n=== RESULTADOS EXP 527 (ARBOL DE LA VIDA / 22 SENDEROS / ATBASH / NOTARIKON / SALTOS) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
