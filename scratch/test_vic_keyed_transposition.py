import json
import math
import sys
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
mono = (BASE / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip().upper()
alpha = "abcdefghi"

def key_to_order(key_str):
    """Standard cryptographic alphabetical column ranking (stable on ties)."""
    pairs = sorted((ch, i) for i, ch in enumerate(key_str))
    # rank[orig_col] = read_order; inv[read_order] = orig_col
    return [orig_col for _, orig_col in pairs]

def col_transpose_enc(pt, key_order):
    w = len(key_order)
    cols = [pt[i::w] for i in range(w)]
    return "".join(cols[k] for k in key_order)

def col_transpose_dec(ct, key_order):
    """Exact inverse of standard columnar transposition with uneven column lengths."""
    n = len(ct)
    w = len(key_order)
    q, r = divmod(n, w)
    # Original column c has length q+1 if c < r else q
    cols = {}
    pos = 0
    for c in key_order:
        L = q + (1 if c < r else 0)
        cols[c] = ct[pos:pos+L]
        pos += L
    out = []
    for row in range(q + (1 if r > 0 else 0)):
        for c in range(w):
            if row < len(cols[c]):
                out.append(cols[c][row])
    return "".join(out)

def markov1_z(s):
    n = len(s)
    bg = Counter(s[i:i+2] for i in range(n-1))
    c1, c2 = Counter(s[:-1]), Counter(s[1:])
    mc = 0.0
    for a in alpha:
        for b in alpha:
            exp = c1[a] * c2[b] / (n - 1)
            if exp > 0:
                mc += (bg[a+b] - exp) ** 2 / exp
    return (mc - 64.0) / math.sqrt(128.0)

# POSITIVE CONTROL: VIC9(Eng) + Columnar Transposition with non-divisor key "SALPHASEION" (len=11)
def encode_vic9(text, top="ESTONIA", esc1="g", esc2="i"):
    top_slots = [c for c in alpha if c not in (esc1, esc2)]
    rest = [c for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ" if c not in top]
    mp = {}
    for ch, sym in zip(top, top_slots): mp[ch] = sym
    for ch, sym in zip(rest[:9], alpha): mp[ch] = esc1 + sym
    for ch, sym in zip(rest[9:18], alpha): mp[ch] = esc2 + sym
    mp["J"] = mp["I"]
    return "".join(mp[c] for c in text if c in mp)

eng = "".join(c for c in mono if c.isalpha())[:436]
vic9 = encode_vic9(eng)[:570]
ord_salph = key_to_order("SALPHASEION")
ct_ctrl = col_transpose_enc(vic9, ord_salph)
pt_ctrl = col_transpose_dec(ct_ctrl, ord_salph)
assert pt_ctrl == vic9
print(f"[CONTROL POSITIVO] VIC9 original z={markov1_z(vic9):+.2f} -> tras ColTrans('SALPHASEION') z={markov1_z(ct_ctrl):+.2f} -> descifrado z={markov1_z(pt_ctrl):+.2f} [PASS]")

# Double transposition positive control
ord_mat = key_to_order("MATRIXSUMLIST")
ct_ctrl2 = col_transpose_enc(ct_ctrl, ord_mat)
pt_ctrl2 = col_transpose_dec(col_transpose_dec(ct_ctrl2, ord_mat), ord_salph)
assert pt_ctrl2 == vic9
print(f"[CONTROL POSITIVO 2] Doble ColTrans z={markov1_z(ct_ctrl2):+.2f} -> descifrado z={markov1_z(pt_ctrl2):+.2f} [PASS]")

# Build rich keyword list from EVERY confirmed puzzle element!
keywords = [
    "CAUSALITY", "THEMATRIXHASYOU", "THESEEDISPLANTED", "MATRIXSUMLIST",
    "LASTWORDSBEFOREARCHICHOICE", "THISPASSWORD", "ENTER", "SALPHASEION",
    "SALVATION", "YINYANG", "YINGYANG", "COSMICDUALITY", "YELLOWBLUEPRIMES",
    "CIAOBELLAO", "HASHTHETEXT", "FUBCDORA", "FUBCDORALETHINGKYMVPSJQZXW",
    "FUBCDORALETHI", "THINGKYMVPS", "SADBOARD", "HALFANDBETTERHALF",
    "BETTERHALF", "HALF", "HALFINNEY", "FRANFINNEY", "ORACLE", "ARCHITECT",
    "MEROVINGIAN", "KEYMAKER", "WHITERABBIT", "FOLLOWTHEWHITERABBIT",
    "JACQUEFRESCO", "HEISENBERG", "UNCERTAINTY", "PRINCIPLE", "SAFENET",
    "LUNA", "HSM", "SAFENETLUNAHSM", "ANOTHERDOOR", "FIRSTORZERO",
    "ONEFORONEFOURFORONE", "ONEFORONE", "FOURFORONE", "THEORYOFEVERYTHING",
    "INFRARED", "PURPLEPILL", "SHABEF", "ANSTOO", "SHABEFANSTOO",
    "OURFIRSTHINTISYOURLASTCOMMAND", "HUSHHUSH", "RABBITSNEST",
    "YOUWON", "DESK", "SEEDS", "QUIT", "FAED", "DBBI", "ABBA", "AGDA", "CFOB",
    "6108766549978798108108736759668", "610876654997879", "8108108736759668",
    "479484", "2357", "23571113171923", "11110", "101010", "104", "163", "164",
    "14", "91", "570", "436", "23", "16", "7", "140", "127", "8686", "86851591",
    "THEFLOWERBLOSSOMSTHROUGHWHATSEEMSTOBEACONCRETESURFACE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "ESTONIA", "AESTONI", "ASINTOE", "ETAOINSHRDLU", "SNOWFALL", "VIC",
    "BITCOIN", "SATOSHI", "NAKAMOTO", "GENESIS", "CHANCELLOR", "BAILOUT",
    "GSMG", "GSMGIO", "FIVEBTC", "CHOICE", "DELUSION", "ANOMALY", "EQUATION",
    "REMAINDER", "SOURCECODES", "PRIMEBASICS", "DISSEMINATION", "CONCORDANTLY",
    "ERGO", "IRREVOCABLY", "WAKEUPYOU", "STRATEGICPOSITION", "BUDDHIST",
]
# Deduplicate orders
orders = {}
for kw in keywords:
    if 3 <= len(kw) <= 60:
        for variant, s in [(kw, kw), (kw+"_REV", kw[::-1])]:
            o = tuple(key_to_order(s))
            if o not in orders:
                orders[o] = variant
            # Also inverted permutation!
            inv_o = [0]*len(o)
            for idx, val in enumerate(o): inv_o[val] = idx
            inv_t = tuple(inv_o)
            if inv_t not in orders:
                orders[inv_t] = variant + "_INV"

# Add all identity/reverse orders for widths 3..35
for w in range(3, 36):
    t1 = tuple(range(w))
    t2 = tuple(range(w-1, -1, -1))
    orders.setdefault(t1, f"ID_{w}")
    orders.setdefault(t2, f"REV_{w}")

print(f"\nTotal órdenes de transposición únicos: {len(orders)}")

# 1. Single transposition scan on FAED and DBBI (both normal and reversed!)
for name, target in [("faed", faed), ("faed_rev", faed[::-1]), ("dbbi", dbbi), ("dbbi_rev", dbbi[::-1])]:
    hits = []
    for o, lbl in orders.items():
        if len(o) >= len(target) // 2:
            continue
        dec = col_transpose_dec(target, o)
        z = markov1_z(dec)
        hits.append((z, lbl, len(o)))
    hits.sort(reverse=True)
    print(f"\n=== SINGLE COL-TRANS TOP 8 en {name} (base z={markov1_z(target):+.2f}) ===")
    for z, lbl, w in hits[:8]:
        print(f"  z={z:+6.2f} | W={w:2d} | {lbl}")

# 2. Double transposition scan on FAED using top-30 core puzzle keywords!
core_kws = [
    "CAUSALITY", "THEMATRIXHASYOU", "THESEEDISPLANTED", "MATRIXSUMLIST",
    "THISPASSWORD", "ENTER", "SALPHASEION", "YINYANG", "YELLOWBLUEPRIMES",
    "CIAOBELLAO", "HASHTHETEXT", "FUBCDORA", "SADBOARD", "HALFANDBETTERHALF",
    "ORACLE", "ARCHITECT", "SHABEF", "ANSTOO", "ONEFORONEFOURFORONE",
    "2357", "479484", "610876654997879", "8108108736759668", "14", "13", "7",
    "ESTONIA", "GENESIS", "BITCOIN", "GSMGIO",
]
core_orders = [(tuple(key_to_order(k)), k) for k in core_kws if len(k) >= 3]
print(f"\n=== DOUBLE COL-TRANS SCAN en FAED ({len(core_orders)**2} pares) ===")
dhits = []
for o1, k1 in core_orders:
    d1 = col_transpose_dec(faed, o1)
    for o2, k2 in core_orders:
        d2 = col_transpose_dec(d1, o2)
        z = markov1_z(d2)
        if z > 3.2:
            dhits.append((z, k1, k2))
dhits.sort(reverse=True)
print(f"Pares con z > 3.2: {len(dhits)}")
for z, k1, k2 in dhits[:10]:
    print(f"  z={z:+6.2f} | {k1} -> {k2}")
