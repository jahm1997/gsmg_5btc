import os, sys, json, hashlib, base64
from pathlib import Path
from collections import Counter

sys.path.insert(0, ".")
import gsmg_oracle

# ---------------------------------------------------------
# F1: RECONOCIMIENTO Y REUTILIZACIÓN
# Reutilizamos los bloques canónicos de la sopa y los candados
# ---------------------------------------------------------
with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']
dbbi = soup_data['dbbi']
M91 = 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'

diff_std = ''.join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff_std[27:]
assert len(tail_64) == 64

# Tokenizar faed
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

# Tablero canónico de 25 tokens
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25
tok_to_val = {t: i for i, t in enumerate(board_order_toks)}

# Permutación óptima descubierta en Dem 208
# row0 de tail_64: xcpkwgbn -> rank: [6, 1, 5, 3, 7, 2, 4, 0]
perm_p0 = sorted(range(8), key=lambda i: (tail_64[i], i))

def transpose_write_rows_read_cols(items, col_order):
    grid = [items[r*8:(r+1)*8] for r in range(8)]
    out = []
    for c in col_order:
        for r in range(8):
            out.append(grid[r][c])
    return out

# Tokens transpuestos bajo la permutación P0
s3a_trans = transpose_write_rows_read_cols(s3a, perm_p0)
s3b_trans = transpose_write_rows_read_cols(s3b, perm_p0)

# Diccionario amplio Inglés + Neerlandés + Términos del Puzzle
words_target = set([
    # Salvación y Duality
    "salvation", "verlossing", "redding", "salphation", "yinyang", "duality",
    "grace", "genade", "peace", "vrede", "truth", "waarheid",
    # Ajedrez y Matrix
    "chess", "king", "queen", "koning", "koningin", "rook", "bishop", "knight",
    "pawn", "board", "sadboard", "matrix", "neo", "oracle", "architect",
    "choice", "ciaobellao", "fubcd",
    # Números, claves y BTC
    "half", "betterhalf", "lucy", "private", "keys", "sleutel", "sleutels",
    "secret", "geheim", "prize", "prijs", "funds", "live", "btc", "bitcoin",
    "door", "deur", "rabbit", "white", "nest", "seed", "zaad", "planted",
    # Testigos ya conocidos
    "youwon", "desk", "jrk", "gsmg", "uwer", "wins", "shock", "dud", "mes", "nut"
])

# Funciones generadoras de flujos de retraso (Lagged Fibonacci)
def generate_lagged_stream(seed_vals, length, lag, mod=26):
    s = list(seed_vals)
    while len(s) < length:
        val = (s[-lag] + s[-1]) % mod
        s.append(val)
    return s[:length]

def generate_chain_add_stream(seed_vals, length, mod=26):
    s = list(seed_vals)
    idx = 0
    while len(s) < length:
        val = (s[idx] + s[idx+1]) % mod
        s.append(val)
        idx += 1
    return s[:length]

# Alfabeto ATONESI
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

alpha_atonesi = make_alpha25("ATONESI")
alpha_fubcdora = make_alpha25("FUBCDORA")
alpha_desk = make_alpha25("DESK")

alphabets = [("ATONESI", alpha_atonesi), ("FUBCDORA", alpha_fubcdora), ("DESK", alpha_desk)]

# Seeds derivadas de la arquitectura
seeds = [
    ("tail_row0", [ord(c) - 97 for c in tail_64[:8]]),
    ("youwon", [ord(c) - 97 for c in "youwon"]),
    ("desk", [ord(c) - 97 for c in "desk"]),
    ("jrk", [ord(c) - 97 for c in "jrk"]),
    ("markers_1_4_21", [1, 4, 21]),
    ("markers_1_1_4_1", [1, 1, 4, 1]),
    ("pref21_head", [ord(c) - 97 for c in diff_std[:7]]),
]

print("=== F2-F3: EJECUCIÓN EXHAUSTIVA DE LAGGED FIBONACCI (CERO GOTEO) ===")
total_evaluaciones = 0
hallazgos_lexicos = []

for s_label, sec_toks in [("Sector 3a", s3a_trans), ("Sector 3b", s3b_trans)]:
    base_vals = [tok_to_val[t] for t in sec_toks]
    for seed_name, seed in seeds:
        for lag in range(1, len(seed) + 1):
            for mod in [25, 26]:
                # Generar keystream
                ks_lag = generate_lagged_stream(seed, 64, lag, mod)
                ks_chain = generate_chain_add_stream(seed, 64, mod)
                
                for ks_name, ks in [("lag", ks_lag), ("chain", ks_chain)]:
                    for op in ["sub", "add"]:
                        total_evaluaciones += 1
                        if op == "sub":
                            res_vals = [(b - k) % mod for b, k in zip(base_vals, ks)]
                        else:
                            res_vals = [(b + k) % mod for b, k in zip(base_vals, ks)]
                        
                        # Mapear a letras con cada alfabeto
                        for a_name, alpha in alphabets:
                            if mod == 25:
                                text = "".join(alpha[v] for v in res_vals)
                            else:
                                text = "".join(chr(97 + v) for v in res_vals)
                            
                            # Escanear vocabulario
                            low = text.lower()
                            matched = []
                            for w in words_target:
                                if w in low:
                                    matched.append(w)
                            
                            if len(matched) >= 2 or any(len(w) >= 5 for w in matched):
                                hallazgos_lexicos.append({
                                    "sector": s_label,
                                    "seed": seed_name,
                                    "lag": lag,
                                    "mod": mod,
                                    "ks": ks_name,
                                    "op": op,
                                    "alpha": a_name,
                                    "words": matched,
                                    "text": text
                                })

print(f"Total combinaciones evaluadas: {total_evaluaciones * len(alphabets)}")
print(f"Total secuencias con palabras detectadas: {len(hallazgos_lexicos)}")

# Mostrar los mejores hallazgos léxicos
print("\n--- PRINCIPALES SECUENCIAS IDENTIFICADAS ---")
hallazgos_lexicos.sort(key=lambda x: (len(x["words"]), max(len(w) for w in x["words"])), reverse=True)
for h in hallazgos_lexicos[:15]:
    print(f"[{h['sector']} | {h['alpha']} | Seed: {h['seed']} L{h['lag']} M{h['mod']} {h['ks']} {h['op']}]")
    print(f"  Coincidencias: {h['words']}")
    print(f"  Texto (64):    {h['text']}")
