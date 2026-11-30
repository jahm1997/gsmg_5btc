import base64
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")

# 1. Cargar datos reales
with open("bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)

diff_std = "".join(chr(ord("a") + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff_std[27:]
assert len(tail_64) == 64

# Tokenizar faed
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ("g", "i") and idx + 1 < len(faed):
        tokens_faed.append(c + faed[idx + 1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
s1 = tokens_faed[4:153]
s2 = tokens_faed[157:302]
s3a = tokens_faed[306:370]
s3b = tokens_faed[372:436]
assert len(s1) == 149 and len(s2) == 145 and len(s3a) == 64 and len(s3b) == 64

row0_toks = ["a", "b", "c", "d", "e", "f", "h"]
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
tok_to_val = {t: i for i, t in enumerate(board_order_toks)}

# =========================================================================
# VERIFICACION FRENTE C CONTRA FUENTES LOCALES DEL REPO
# =========================================================================
print("=== 0. VERIFICACION DE FUENTES LOCALES (FRENTE C) ===")
raw_soup = Path("sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
parts = raw_soup.split("z")
p0, agda, cfob, p3, p4 = parts
assert p0[:91] == dbbi
assert p0[91:195] == abba1
assert p0[195:] == faed
rebuilt_b64 = p3[35:] + "z" + p4[40:104]
ct_salph_txt = "".join(Path("ct_salphaseion.txt").read_text(encoding="utf-8").split())
print(f"sopa P0 == dbbi+abba1+faed: {p0 == dbbi + abba1 + faed}")
print(f"sopa (H1[:-1]+'z'+H2) == ct_salphaseion.txt: {rebuilt_b64 == ct_salph_txt} (len={len(rebuilt_b64)})")

readme_text = Path("gsmg_repo/README.md").read_text(encoding="utf-8")
# Extraer linea de Salphaseion en README.md (linea 371-373)
readme_lines = readme_text.splitlines()
salph_line = readme_lines[370].lstrip("> ").replace(" ", "").replace("*", "")
h1_readme = readme_lines[371].split("**")[0].lstrip("> ").replace(" ", "")
h2_readme = readme_lines[371].split("**")[2].replace(" ", "")
tag_readme = readme_lines[372].lstrip("> ").replace(" ", "")
abba2_readme = readme_lines[371].split("**")[1].replace(" ", "")
rebuilt_readme = salph_line + "z" + agda + "z" + cfob + "z" + "shabefourfirsthintisyourlastcommand" + h1_readme + abba2_readme + h2_readme + tag_readme
# Comprobar linea 371..373 completa sin espacios ni **
readme_soup_joined = "".join(readme_lines[370:373]).replace(">", "").replace("*", "").replace(" ", "")
print(f"gsmg_repo/README.md sopa == sopa_salphaseion_cruda.txt: {readme_soup_joined == raw_soup}")
b64_readme = "".join(readme_lines[394:396]).replace(">", "").replace(" ", "")
# En README line 395-396 es H1 y H2 sin abba2
print(f"gsmg_repo/README.md lines 395-396 == ct_salphaseion.txt: {b64_readme == ct_salph_txt}")

# =========================================================================
# PARTE (A): AUDITORIA DE COMPARACIONES MULTIPLES - LAGGED FIBONACCI EN S3
# =========================================================================
print("\n=== 1. AUDITORIA MONTE CARLO COMPLETA DE (A): FIBONACCI + 8x8 EN S3 ===")

perm_p0 = sorted(range(8), key=lambda i: (tail_64[i], i))


def transpose_write_rows_read_cols(items, col_order):
    grid = [items[r * 8 : (r + 1) * 8] for r in range(8)]
    out = []
    for c in col_order:
        for r in range(8):
            out.append(grid[r][c])
    return out


words_target = sorted(set([
    "salvation", "verlossing", "redding", "salphation", "yinyang", "duality",
    "grace", "genade", "peace", "vrede", "truth", "waarheid",
    "chess", "king", "queen", "koning", "koningin", "rook", "bishop", "knight",
    "pawn", "board", "sadboard", "matrix", "neo", "oracle", "architect",
    "choice", "ciaobellao", "fubcd",
    "half", "betterhalf", "lucy", "private", "keys", "sleutel", "sleutels",
    "secret", "geheim", "prize", "prijs", "funds", "live", "btc", "bitcoin",
    "door", "deur", "rabbit", "white", "nest", "seed", "zaad", "planted",
    "youwon", "desk", "jrk", "gsmg", "uwer", "wins", "shock", "dud", "mes", "nut",
]))
print(f"Vocabulario (a): {len(words_target)} palabras")


def generate_lagged_stream(seed_vals, length, lag, mod=26):
    s = list(seed_vals)
    while len(s) < length:
        s.append((s[-lag] + s[-1]) % mod)
    return s[:length]


def generate_chain_add_stream(seed_vals, length, mod=26):
    s = list(seed_vals)
    idx = 0
    while len(s) < length:
        s.append((s[idx] + s[idx + 1]) % mod)
        idx += 1
    return s[:length]


def make_alpha25(kw):
    seen = set()
    res = []
    for c in kw.upper():
        if "A" <= c <= "Z" and c != "J" and c not in seen:
            seen.add(c)
            res.append(c)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if c != "J" and c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res).lower()


alphabets = [
    ("ATONESI", make_alpha25("ATONESI")),
    ("FUBCDORA", make_alpha25("FUBCDORA")),
    ("DESK", make_alpha25("DESK")),
]

seeds = [
    ("tail_row0", [ord(c) - 97 for c in tail_64[:8]]),
    ("youwon", [ord(c) - 97 for c in "youwon"]),
    ("desk", [ord(c) - 97 for c in "desk"]),
    ("jrk", [ord(c) - 97 for c in "jrk"]),
    ("markers_1_4_21", [1, 4, 21]),
    ("markers_1_1_4_1", [1, 1, 4, 1]),
    ("pref21_head", [ord(c) - 97 for c in diff_std[:7]]),
]

# Precomputar todas las 1680 configuraciones (y mapear las configuraciones unicas por eficiencia exacta)
# Cada entrada: (sector_idx 0=s3a/1=s3b, mod, ks_tuple, op, alpha_or_none)
configs_all = []
unique_transforms = {}  # key: (sector_idx, mod, ks_tuple, op, alpha_str) -> count
for s_idx in (0, 1):
    for seed_name, seed in seeds:
        for lag in range(1, len(seed) + 1):
            for mod in (25, 26):
                ks_lag = tuple(generate_lagged_stream(seed, 64, lag, mod))
                ks_chain = tuple(generate_chain_add_stream(seed, 64, mod))
                for ks_name, ks in (("lag", ks_lag), ("chain", ks_chain)):
                    for op in ("sub", "add"):
                        for a_name, alpha in alphabets:
                            a_key = alpha if mod == 25 else None
                            tkey = (s_idx, mod, ks, op, a_key)
                            unique_transforms[tkey] = unique_transforms.get(tkey, 0) + 1
                            configs_all.append((s_idx, seed_name, lag, mod, ks_name, op, a_name, tkey))

assert len(configs_all) == 1680
print(f"Total configuraciones: {len(configs_all)} | Transformaciones efectivamente distintas: {len(unique_transforms)}")

unique_tkeys = list(unique_transforms.keys())


def eval_search_a(s3a_vals_trans, s3b_vals_trans):
    """Ejecuta el proceso completo de busqueda (a) y devuelve resumen de hallazgos."""
    both_vals = (s3a_vals_trans, s3b_vals_trans)
    best_nwords = 0
    best_sumlen = 0
    best_maxlen = 0
    n_configs_hit = 0
    n_unique_hit = 0
    best_hit_words = []
    any_ge2_words = False
    any_ge2_sumlen6 = False  # >=2 palabras con suma de longitudes >= 6 (igual o mejor que jrk+btc)

    for tkey in unique_tkeys:
        s_idx, mod, ks, op, a_key = tkey
        base_vals = both_vals[s_idx]
        if op == "sub":
            res_vals = [(b - k) % mod for b, k in zip(base_vals, ks)]
        else:
            res_vals = [(b + k) % mod for b, k in zip(base_vals, ks)]
        if a_key is not None:
            text = "".join(a_key[v] for v in res_vals)
        else:
            text = "".join(chr(97 + v) for v in res_vals)

        matched = [w for w in words_target if w in text]
        if matched:
            nw = len(matched)
            ml = max(len(w) for w in matched)
            sl = sum(len(w) for w in matched)
            if nw >= 2 or ml >= 5:
                cnt = unique_transforms[tkey]
                n_configs_hit += cnt
                n_unique_hit += 1
                if nw >= 2:
                    any_ge2_words = True
                if nw >= 2 and sl >= 6:
                    any_ge2_sumlen6 = True
                if (nw, sl, ml) > (best_nwords, best_sumlen, best_maxlen):
                    best_nwords = nw
                    best_sumlen = sl
                    best_maxlen = ml
                    best_hit_words = matched
    return {
        "n_configs_hit": n_configs_hit,
        "n_unique_hit": n_unique_hit,
        "any_hit": n_unique_hit > 0,
        "any_ge2_words": any_ge2_words,
        "any_ge2_sumlen6": any_ge2_sumlen6,
        "best_nwords": best_nwords,
        "best_sumlen": best_sumlen,
        "best_maxlen": best_maxlen,
        "best_words": best_hit_words,
    }


s3a_vals_real = [tok_to_val[t] for t in transpose_write_rows_read_cols(s3a, perm_p0)]
s3b_vals_real = [tok_to_val[t] for t in transpose_write_rows_read_cols(s3b, perm_p0)]
real_a = eval_search_a(s3a_vals_real, s3b_vals_real)
print(f"Dato REAL (a): {real_a}")

t0 = time.time()
N_A = 400
rng_a = random.Random(20261125)

# Nulo A1: barajar s3a y s3b por separado (preserva marginales de cada sector)
s3a_base = [tok_to_val[t] for t in s3a]
s3b_base = [tok_to_val[t] for t in s3b]
a1_any = 0
a1_ge2 = 0
a1_ge2_sum6 = 0
a1_ge_best = 0  # (nw, sl) >= (2, 6) or ml >= 6

for _ in range(N_A):
    sa = list(s3a_base)
    sb = list(s3b_base)
    rng_a.shuffle(sa)
    rng_a.shuffle(sb)
    sa_t = transpose_write_rows_read_cols(sa, perm_p0)
    sb_t = transpose_write_rows_read_cols(sb, perm_p0)
    res = eval_search_a(sa_t, sb_t)
    if res["any_hit"]:
        a1_any += 1
    if res["any_ge2_words"]:
        a1_ge2 += 1
    if res["any_ge2_sumlen6"]:
        a1_ge2_sum6 += 1
    if (res["best_nwords"] >= 2 and res["best_sumlen"] >= 6) or res["best_nwords"] >= 3 or res["best_maxlen"] >= 6:
        a1_ge_best += 1

# Nulo A2: barajar los 436 tokens completos de faed y extraer [306:370] y [372:436]
faed_vals_all = [tok_to_val[t] for t in tokens_faed]
a2_any = 0
a2_ge2 = 0
a2_ge2_sum6 = 0
for _ in range(N_A):
    fv = list(faed_vals_all)
    rng_a.shuffle(fv)
    sa_t = transpose_write_rows_read_cols(fv[306:370], perm_p0)
    sb_t = transpose_write_rows_read_cols(fv[372:436], perm_p0)
    res = eval_search_a(sa_t, sb_t)
    if res["any_hit"]:
        a2_any += 1
    if res["any_ge2_words"]:
        a2_ge2 += 1
    if res["any_ge2_sumlen6"]:
        a2_ge2_sum6 += 1

print(f"Tiempo MC (a) ({N_A}x2 barajados): {time.time() - t0:.2f}s")
print(f"Null A1 (barajar S3a y S3b independientes, N={N_A}):")
print(f"  Criterio del script (nw>=2 o len>=5): {a1_any}/{N_A} ({a1_any/N_A*100:.1f}%), p_corr={(a1_any+1)/(N_A+1):.4f}")
print(f"  >=2 palabras en una config:           {a1_ge2}/{N_A} ({a1_ge2/N_A*100:.1f}%), p_corr={(a1_ge2+1)/(N_A+1):.4f}")
print(f"  >=2 palabras con sumlen>=6 (jrk+btc): {a1_ge2_sum6}/{N_A} ({a1_ge2_sum6/N_A*100:.1f}%), p_corr={(a1_ge2_sum6+1)/(N_A+1):.4f}")
print(f"Null A2 (barajar 436 tokens de faed, N={N_A}):")
print(f"  Criterio del script (nw>=2 o len>=5): {a2_any}/{N_A} ({a2_any/N_A*100:.1f}%), p_corr={(a2_any+1)/(N_A+1):.4f}")
print(f"  >=2 palabras en una config:           {a2_ge2}/{N_A} ({a2_ge2/N_A*100:.1f}%), p_corr={(a2_ge2+1)/(N_A+1):.4f}")
print(f"  >=2 palabras con sumlen>=6 (jrk+btc): {a2_ge2_sum6}/{N_A} ({a2_ge2_sum6/N_A*100:.1f}%), p_corr={(a2_ge2_sum6+1)/(N_A+1):.4f}")


# =========================================================================
# PARTE (B): AUDITORIA DE COMPARACIONES MULTIPLES - (S1 vs VIC149) MOD 26/25
# =========================================================================
print("\n=== 2. AUDITORIA MONTE CARLO COMPLETA DE (B): (S1 vs VIC149) x 6 OPS x 17 PALABRAS ===")

s1_vals_real = [tok_to_val[t] for t in s1]
vic_vals = [int(c) for c in VIC149]
assert len(s1_vals_real) == len(vic_vals) == 149

txt26_expected = "mzdxatxazzfxgawdteyucfcgoetzvelesdznjbywuddzcaycuudqeeceeuyanzfdcwzfaczlgdymteytbitcaemeuucbrzdjbddgfyezdkvaaadinydfcwscphcvrhubbfundaquocadxbzdxxbdo"
txt25_expected = "mydwaswayyfwgavdsextcfcgoesyuelerdynjbxvuddycaxcutdqeeceeuxanyfdcvyfacylgdxmsexsbiscaemettcbrydjbddgfxeydkuaaadinxdfcvrcphcurhubbftndaqtocadwbydwwbdo"

txt26_calc = "".join(chr(97 + (a - b) % 26) for a, b in zip(s1_vals_real, vic_vals))
txt25_calc = "".join(chr(97 + (a - b) % 25) for a, b in zip(s1_vals_real, vic_vals))
assert txt26_calc == txt26_expected, "Mismatch txt26!"
assert txt25_calc == txt25_expected, "Mismatch txt25!"
print("Verificacion exacta: (S1 - VIC149) mod 26 == txt26 y mod 25 == txt25 [OK]")

words_b = [
    "fund", "funds", "btc", "bitc", "bitcoin", "live", "need", "half",
    "key", "keys", "vic", "jrk", "desk", "uwer", "you", "won", "youwon",
]
assert len(words_b) == 17


def count_independent_hits(matched_words, text):
    """Cuenta palabras independientes (sin solapamiento de subcadena en el texto)."""
    # Ordenar por longitud descendente para evitar doble conteo (ej. 'funds' y 'fund', 'youwon' y 'you'/'won')
    spans = []
    chosen = []
    for w in sorted(matched_words, key=len, reverse=True):
        start = 0
        found_indep = False
        while True:
            pos = text.find(w, start)
            if pos == -1:
                break
            end = pos + len(w)
            if not any(not (end <= s or pos >= e) for s, e in spans):
                spans.append((pos, end))
                chosen.append(w)
                found_indep = True
                break
            start = pos + 1
    return chosen


def eval_search_b(s1_vals):
    best_nw = 0
    best_indep = 0
    best_sumlen = 0
    best_indep_ge4 = 0
    best_indep_sumlen_ge4 = 0
    details = []

    for mod in (26, 25):
        ops = [
            ("sub", [(a - b) % mod for a, b in zip(s1_vals, vic_vals)]),
            ("add", [(a + b) % mod for a, b in zip(s1_vals, vic_vals)]),
            ("rev", [(b - a) % mod for a, b in zip(s1_vals, vic_vals)]),
        ]
        for op_name, vals in ops:
            txt = "".join(chr(97 + v) for v in vals)
            matched = [w for w in words_b if w in txt]
            if matched:
                indep = count_independent_hits(matched, txt)
                indep_ge4 = [w for w in indep if len(w) >= 4]
                nw = len(matched)
                ni = len(indep)
                sl = sum(len(w) for w in indep)
                sl4 = sum(len(w) for w in indep_ge4)
                if nw > best_nw:
                    best_nw = nw
                if ni > best_indep:
                    best_indep = ni
                if sl > best_sumlen:
                    best_sumlen = sl
                if len(indep_ge4) > best_indep_ge4:
                    best_indep_ge4 = len(indep_ge4)
                if sl4 > best_indep_sumlen_ge4:
                    best_indep_sumlen_ge4 = sl4
                details.append((mod, op_name, matched, indep))
    return best_nw, best_indep, best_sumlen, best_indep_ge4, best_indep_sumlen_ge4, details


real_b = eval_search_b(s1_vals_real)
print(f"Dato REAL (b): best_nw={real_b[0]}, best_indep={real_b[1]}, best_sumlen={real_b[2]}, best_indep_ge4={real_b[3]}, details={real_b[5]}")

t1 = time.time()
N_B = 2000
rng_b = random.Random(20261126)

b1_nw_ge2 = 0
b1_indep_ge2 = 0
b1_indep_ge4_2 = 0
b1_sumlen_ge8 = 0

for _ in range(N_B):
    sv = list(s1_vals_real)
    rng_b.shuffle(sv)
    nw, ni, sl, ni4, sl4, _ = eval_search_b(sv)
    if nw >= 2:
        b1_nw_ge2 += 1
    if ni >= 2:
        b1_indep_ge2 += 1
    if ni4 >= 2:
        b1_indep_ge4_2 += 1
    if ni4 >= 2 and sl4 >= 8:
        b1_sumlen_ge8 += 1

b2_nw_ge2 = 0
b2_indep_ge2 = 0
b2_indep_ge4_2 = 0
for _ in range(N_B):
    fv = list(faed_vals_all)
    rng_b.shuffle(fv)
    nw, ni, sl, ni4, sl4, _ = eval_search_b(fv[4:153])
    if nw >= 2:
        b2_nw_ge2 += 1
    if ni >= 2:
        b2_indep_ge2 += 1
    if ni4 >= 2:
        b2_indep_ge4_2 += 1

print(f"Tiempo MC (b) ({N_B}x2 barajados): {time.time() - t1:.2f}s")
print(f"Null B1 (barajar S1, N={N_B}):")
print(f"  >=2 palabras (raw lista 17) en >=1 de 6 ops:    {b1_nw_ge2}/{N_B} ({b1_nw_ge2/N_B*100:.2f}%), p_corr={(b1_nw_ge2+1)/(N_B+1):.4f}")
print(f"  >=2 palabras independientes en >=1 de 6 ops:    {b1_indep_ge2}/{N_B} ({b1_indep_ge2/N_B*100:.2f}%), p_corr={(b1_indep_ge2+1)/(N_B+1):.4f}")
print(f"  >=2 palabras indep. len>=4 (como bitc+fund):    {b1_indep_ge4_2}/{N_B} ({b1_indep_ge4_2/N_B*100:.2f}%), p_corr={(b1_indep_ge4_2+1)/(N_B+1):.4f}")
print(f"Null B2 (barajar 436 tokens de faed, N={N_B}):")
print(f"  >=2 palabras (raw lista 17) en >=1 de 6 ops:    {b2_nw_ge2}/{N_B} ({b2_nw_ge2/N_B*100:.2f}%), p_corr={(b2_nw_ge2+1)/(N_B+1):.4f}")
print(f"  >=2 palabras independientes en >=1 de 6 ops:    {b2_indep_ge2}/{N_B} ({b2_indep_ge2/N_B*100:.2f}%), p_corr={(b2_indep_ge2+1)/(N_B+1):.4f}")
print(f"  >=2 palabras indep. len>=4 (como bitc+fund):    {b2_indep_ge4_2}/{N_B} ({b2_indep_ge4_2/N_B*100:.2f}%), p_corr={(b2_indep_ge4_2+1)/(N_B+1):.4f}")

# =========================================================================
# PARTE (3): STATS DE SECTOR 2 Y FAED COMO DATOS
# =========================================================================
print("\n=== 3. INSPECCION DE SECTOR 2 (145 TOKENS) Y FAED COMO DATOS ===")


def calc_ic(seq):
    n = len(seq)
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


for lbl, seq in [("faed_436", tokens_faed), ("S1_149", s1), ("S2_145", s2), ("S3a_64", s3a), ("S3b_64", s3b)]:
    print(f"  {lbl:10s}: len={len(seq):3d} | unique={len(set(seq)):2d} | IC={calc_ic(seq):.5f} | top5={Counter(seq).most_common(5)}")
