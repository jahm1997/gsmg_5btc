import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
import gsmg_oracle

with open("bloques_salphaseion.json", "r", encoding="utf-8") as f:
    faed = json.load(f)["faed"]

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

s1 = tokens_faed[4:153]
row0_toks = ["a", "b", "c", "d", "e", "f", "h"]
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
tok_to_val = {t: i for i, t in enumerate(board_order_toks)}

s1_vals_real = [tok_to_val[t] for t in s1]
VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
vic_vals = [int(c) for c in VIC149]

words_b = [
    "fund", "funds", "btc", "bitc", "bitcoin", "live", "need", "half",
    "key", "keys", "vic", "jrk", "desk", "uwer", "you", "won", "youwon",
]
words_4plus = [w for w in words_b if len(w) >= 4]


def count_indep(matched, txt):
    spans = []
    chosen = []
    for w in sorted(matched, key=len, reverse=True):
        pos = txt.find(w)
        if pos != -1:
            end = pos + len(w)
            if not any(not (end <= s or pos >= e) for s, e in spans):
                spans.append((pos, end))
                chosen.append(w)
    return chosen


def ic(s):
    c = Counter(s)
    n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


# Quadgrams
qg = {}
qfile = Path("quadgrams_generated.tsv")
if qfile.exists():
    with qfile.open("r", encoding="utf-8") as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) == 2:
                qg[p[0].upper()] = float(p[1])
floor = min(qg.values()) - 1.5 if qg else -12.0


def score_qg(t):
    u = t.upper()
    return sum(qg.get(u[i : i + 4], floor) for i in range(len(u) - 3)) / (len(u) - 3)


txt26 = "".join(chr(97 + (a - b) % 26) for a, b in zip(s1_vals_real, vic_vals))
txt25 = "".join(chr(97 + (a - b) % 25) for a, b in zip(s1_vals_real, vic_vals))
print(f"txt26 IC={ic(txt26):.5f}, QG={score_qg(txt26):.3f}")
print(f"txt25 IC={ic(txt25):.5f}, QG={score_qg(txt25):.3f}")

# Probar txt26 y txt25 y ventanas en el oraculo AES y secp256k1
cts = {
    fn: gsmg_oracle.cargar_4_candados()[fn]
    for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")
}
oracle_hits = 0
for label, cand in [
    ("txt26", txt26), ("txt25", txt25),
    ("txt26_upper", txt26.upper()), ("txt25_upper", txt25.upper()),
    ("bitcfund", "bitcfund"), ("fundbitc", "fundbitc"),
    ("bitcfunds", "bitcfunds"), ("bitcoinfund", "bitcoinfund"), ("bitcoinfunds", "bitcoinfunds"),
]:
    b = cand.encode("ascii")
    h = hashlib.sha256(b).hexdigest().encode("ascii")
    for pw in (b, h):
        for cn, ct in cts.items():
            for md in ("sha256", "md5"):
                r = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if r is not None:
                    oracle_hits += 1
                    print(f"ORACLE HIT: {label} {cn} {md} -> {r}")
print(f"Oracle hits directos sobre txt26/txt25: {oracle_hits}")

# Monte Carlo N=20000 para B
N = 20000
rng = random.Random(987654)
t0 = time.time()
c_raw2 = 0
c_indep2 = 0
c_indep4_2 = 0
c_qg_ge = 0
real_qg = score_qg(txt26)
real_ic = ic(txt26)
c_ic_ge = 0

for _ in range(N):
    sv = list(s1_vals_real)
    rng.shuffle(sv)
    best_nw = 0
    best_ni = 0
    best_ni4 = 0
    max_qg = -999.0
    max_ic = 0.0
    for mod in (26, 25):
        for vals in (
            [(a - b) % mod for a, b in zip(sv, vic_vals)],
            [(a + b) % mod for a, b in zip(sv, vic_vals)],
            [(b - a) % mod for a, b in zip(sv, vic_vals)],
        ):
            txt = "".join(chr(97 + v) for v in vals)
            matched = [w for w in words_b if w in txt]
            if len(matched) >= 2:
                best_nw = max(best_nw, len(matched))
                ind = count_indep(matched, txt)
                best_ni = max(best_ni, len(ind))
                best_ni4 = max(best_ni4, sum(1 for w in ind if len(w) >= 4))
            # check qg/ic on mod26 sub only for direct comparison
            if mod == 26 and vals[0] == (sv[0] - vic_vals[0]) % 26:
                q = score_qg(txt)
                i_v = ic(txt)
                if q >= real_qg:
                    c_qg_ge += 1
                if i_v >= real_ic:
                    c_ic_ge += 1
    if best_nw >= 2:
        c_raw2 += 1
    if best_ni >= 2:
        c_indep2 += 1
    if best_ni4 >= 2:
        c_indep4_2 += 1

print(f"MC B (N={N}) en {time.time()-t0:.2f}s:")
print(f"  >=2 palabras (lista 17) en >=1 de 6 ops:        {c_raw2}/{N} ({c_raw2/N*100:.3f}%), p_corr={(c_raw2+1)/(N+1):.5f}")
print(f"  >=2 palabras indep. en >=1 de 6 ops:            {c_indep2}/{N} ({c_indep2/N*100:.3f}%), p_corr={(c_indep2+1)/(N+1):.5f}")
print(f"  >=2 palabras indep. len>=4 (como bitc+fund):    {c_indep4_2}/{N} ({c_indep4_2/N*100:.3f}%), p_corr={(c_indep4_2+1)/(N+1):.5f}")
print(f"  QG(sub26) >= real ({real_qg:.3f}):               {c_qg_ge}/{N} ({c_qg_ge/N*100:.2f}%)")
print(f"  IC(sub26) >= real ({real_ic:.5f}):               {c_ic_ge}/{N} ({c_ic_ge/N*100:.2f}%)")
