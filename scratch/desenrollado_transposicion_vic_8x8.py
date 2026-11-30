import os, sys, json, hashlib, base64
from pathlib import Path
from collections import Counter

sys.path.insert(0, ".")
import gsmg_oracle

# Load quadgram model if available
try:
    QG, QG_FLOOR = gsmg_oracle.load_quadgrams()
    def score_text(t):
        return gsmg_oracle.score_qg(t, QG, QG_FLOOR)
except Exception:
    QG = None
    def score_text(t):
        # Fallback metric: printable ratio and frequency of common English letters
        score = sum(1 for c in t if c in "etaoinshrdluETAOINSHRDLU")
        return score / max(1, len(t))

# Load soup tokens
with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']
dbbi = soup_data['dbbi']
M91 = 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'

diff_std = ''.join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff_std[27:]
assert len(tail_64) == 64

# Tokenize faed
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i') and idx + 1 < len(faed):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
s3a = tokens_faed[306:370]
s3b = tokens_faed[372:436]
assert len(s3a) == 64 and len(s3b) == 64

# Board order
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25

# Generate candidate 8-element permutations
def get_rank_permutation(key_str):
    assert len(key_str) == 8
    return sorted(range(8), key=lambda i: (key_str[i], i))

candidate_keys_8 = [
    tail_64[0:8],    # xcpkwgbn
    tail_64[8:16],   # axdgjgdu
    tail_64[16:24],  # nnvmpabt
    tail_64[24:32],  # afpaaxmj
    tail_64[32:40],  # ylzbuwer
    tail_64[40:48],  # dnxydesk
    tail_64[48:56],  # uobxcamv
    tail_64[56:64],  # djlqtsga
    "youwonde",      # from youwon
    "deskjrkv",      # desk + jrk + v
    "nutjrkva",      # Col 7
    "bdbmesmg",      # Col 6
]

permutations_8 = [get_rank_permutation(k) for k in candidate_keys_8]
# Also add inverse permutations
for p in list(permutations_8):
    inv_p = [0] * 8
    for i, pos in enumerate(p):
        inv_p[pos] = i
    permutations_8.append(inv_p)

# Transposition operations on 64 items (8x8)
def transpose_write_rows_read_cols(items, col_order):
    grid = [items[r*8:(r+1)*8] for r in range(8)]
    out = []
    for c in col_order:
        for r in range(8):
            out.append(grid[r][c])
    return out

def transpose_write_cols_read_rows(items, col_order):
    grid = [[None]*8 for _ in range(8)]
    idx = 0
    for c in col_order:
        for r in range(8):
            grid[r][c] = items[idx]
            idx += 1
    out = []
    for r in range(8):
        for c in range(8):
            out.append(grid[r][c])
    return out

def transpose_permute_cols(items, col_order):
    grid = [items[r*8:(r+1)*8] for r in range(8)]
    out = []
    for r in range(8):
        for c in col_order:
            out.append(grid[r][c])
    return out

# Candidate alphabets
def make_alpha25(kw):
    seen = set()
    res = []
    for c in kw.upper():
        if 'A' <= c <= 'Z' and c != 'J' and c not in seen:
            seen.add(c)
            res.append(c)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if c != 'J' and c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

alpha_pool = [
    ("FUBCDORA", make_alpha25("FUBCDORA")),
    ("DESK", make_alpha25("DESK")),
    ("YOUWON", make_alpha25("YOUWON")),
    ("JRK", make_alpha25("JRK")),
    ("GSMG", make_alpha25("GSMG")),
    ("ATONESI", make_alpha25("ATONESI")),
]

print("=== EVALUATING 8x8 TRANSPOSITIONS WITH CHECKERBOARD ALPHABETS ===")
best_results = []

trans_funcs = [
    ("permute_cols", transpose_permute_cols),
    ("write_rows_read_cols", transpose_write_rows_read_cols),
    ("write_cols_read_rows", transpose_write_cols_read_rows),
]

for sec_label, sec_tokens in [("Sector 3a", s3a), ("Sector 3b", s3b)]:
    for p_idx, perm in enumerate(permutations_8):
        for f_name, f_trans in trans_funcs:
            transposed_tokens = f_trans(sec_tokens, perm)
            for a_name, alpha in alpha_pool:
                map_tbl = {t: ch for t, ch in zip(board_order_toks, alpha)}
                decoded_text = "".join(map_tbl.get(t, '?') for t in transposed_tokens)
                sc = score_text(decoded_text)
                best_results.append((sc, sec_label, p_idx, f_name, a_name, decoded_text))

best_results.sort(key=lambda x: x[0], reverse=True)

print("\n--- TOP 10 COMBINACIONES (MEJOR SCORE LÉXICO) ---")
for rank, (sc, sec_label, p_idx, f_name, a_name, dec_text) in enumerate(best_results[:10], 1):
    print(f"#{rank:02d} [Score: {sc:.3f}] {sec_label} | Perm: {p_idx} | Trans: {f_name} | Alpha: {a_name}")
    print(f"     Texto: {dec_text}")

# Check top candidate against oracles
cosmic_raw = Path('ct_cosmic.txt').read_bytes()
cosmic_ct = base64.b64decode(b"".join(cosmic_raw.split()))
for sc, sec_label, p_idx, f_name, a_name, dec_text in best_results[:20]:
    b_cand = dec_text.encode('ascii', errors='ignore')
    r_cosmic = gsmg_oracle.evaluar_candidato_aes(cosmic_ct, b_cand, md='sha256')
    if r_cosmic and r_cosmic.get('racha', 0) >= 16:
        print(f"!!! HIT DIRECTO EN COSMIC !!! {r_cosmic}")
    # Also sha256 hex
    h_cand = hashlib.sha256(b_cand).hexdigest().encode('ascii')
    r_cosmic_h = gsmg_oracle.evaluar_candidato_aes(cosmic_ct, h_cand, md='sha256')
    if r_cosmic_h and r_cosmic_h.get('racha', 0) >= 16:
        print(f"!!! HIT SHA256 EN COSMIC !!! {r_cosmic_h}")

print("\nEvaluación formal de transposición 8x8 completada.")
