"""
Exp 534: Auditoria Profunda (/strict-compliance - Seccion 11):
Parte 1 - Separacion de Primos {b,c,e,g}={2,3,5,7} vs No-Primos {a,d,f,h,i}={1,4,6,8,9} y "amigos cercanos":
  1A) En dbbi (91 = 61 primos + 30 no-primos) y faed (570 = 277 primos + 293 no-primos):
      - Los 4 primos {b,c,e,g} tienen exactamente 4 simbolos (2 bits por simbolo = Base-4!).
        Probamos las 4! = 24 permutaciones de {b,c,e,g} -> {00, 01, 10, 11} en bits de 8 y 7 bits (offset 0..7)
        para leer ASCII directo desde los 61 primos de dbbi y los 277 primos de faed!
      - Tambien los 30 no-primos de dbbi y 293 no-primos de faed en dec -> hex -> ascii y A1Z26.
  1B) "Zeroed out" como DELIMITADOR ('0' separa numeros decimales -> bytes ASCII 32..126 o A1Z26 1..26):
      - Evaluamos todos los 32 subconjuntos de no-primos {1,4,6,8,9} -> '0' y los 16 subconjuntos de primos {2,3,5,7} -> '0'
        (ademas de pares/impares y vecinos p+/-1={1,4,6,8}) interpretando los bloques entre '0's como enteros ASCII/A1Z26.
  1C) Muros C04, C06, C10 y vecinos de los primos en dbbi (7x13).

Parte 2 - Opcion 2 (Tablero 14x14 + matrixsumlist + ciaobellao + yinyang + yellowblueprimes + Fases 1-3.2):
  2A) Operador YinYang (inversion de bits, complemento a 9/255, reverso, mitad-y-mitad, XOR con 0x5f3759df)
      aplicado sobre los valores de Fase 1..3.2 y los ingredientes de #8446 (yellowblueprimes, matrixsumlist, ciaobellao).
  2B) Reinsertar los "prime basics" {2, 3, 5, 7} en el tablero 14x14 (filas/columnas primas {2,3,5,7,11,13},
      celdas primas de la espiral) y en matrixsumlist / M91 / F1..F32.
"""

import base64
import hashlib
import itertools
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")

ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]

PRIMES_CH = "bceg"
NONPRIMES_CH = "adfhi"
TRANS_DEC = str.maketrans("abcdefghio", "1234567890")

candidatos_aes = set()

# ==============================================================================
# PARTE 1A: LOS 4 PRIMOS {b,c,e,g} COMO BASE-4 (2 BITS/SIMBOLO) EN dbbi Y faed
# ==============================================================================
print("\n" + "="*88)
print("1A. SEPARACION PRIMOS {b,c,e,g} (BASE-4 / 2 BITS) VS NO-PRIMOS {a,d,f,h,i}")
print("="*88)

def ascii_metrics(bs: bytes):
    mr = cur = alnum = 0
    for b in bs:
        if 32 <= b <= 126:
            cur += 1
            if cur > mr: mr = cur
        else:
            cur = 0
        if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122):
            alnum += 1
    return mr, alnum / max(1, len(bs))

best_b4 = []
for name, seq in [("dbbi", dbbi), ("faed", faed)]:
    p_only = "".join(c for c in seq if c in PRIMES_CH)
    np_only = "".join(c for c in seq if c in NONPRIMES_CH)
    print(f"  {name}: primos={len(p_only)} chars | no-primos={len(np_only)} chars")
    print(f"    p_only[:45]  = '{p_only[:45]}'")
    print(f"    np_only[:45] = '{np_only[:45]}'")

    # 24 permutaciones de {b,c,e,g} -> {00,01,10,11}
    for perm in itertools.permutations(["00", "01", "10", "11"]):
        pmap = dict(zip(PRIMES_CH, perm))
        bits = "".join(pmap[c] for c in p_only)
        for width in (8, 7):
            for off in range(width):
                b_sub = bits[off:]
                bs = bytes(int(b_sub[i:i+width], 2) for i in range(0, len(b_sub) - width + 1, width))
                if len(bs) >= 8:
                    mr, rat = ascii_metrics(bs)
                    if (width == 8 and mr >= 8) or (width == 7 and mr >= 10) or rat >= 0.70:
                        best_b4.append((rat, mr, name, width, off, perm, bs))
                        candidatos_aes.add(bs.decode("latin1"))

    # Tambien dec -> hex -> ascii sobre p_only y np_only
    for sub_lbl, sub_s in [("primes_only", p_only), ("nonprimes_only", np_only)]:
        ds = sub_s.translate(TRANS_DEC)
        val = int(ds, 10)
        hx = hex(val)[2:]
        if len(hx) % 2: hx = "0" + hx
        bs = bytes.fromhex(hx)
        mr, rat = ascii_metrics(bs)
        print(f"    {name} {sub_lbl:14s} dec->ascii: run={mr}/{len(bs)} (alnum={rat:.2f}) -> {repr(bs[:40])}")
        candidatos_aes.add(bs.decode("latin1"))

best_b4.sort(key=lambda x: (x[0], x[1]), reverse=True)
print(f"Top Base-4 (2 bits por primo {{b,c,e,g}}): {len(best_b4)} sobre umbral")
for rat, mr, name, w, off, perm, bs in best_b4[:8]:
    print(f"  [{name} {w}b off={off} {''.join(perm)}] alnum={rat:.2f} run={mr}/{len(bs)} -> {repr(bs[:45])}")

# ==============================================================================
# PARTE 1B: "ZEROED OUT" COMO DELIMITADOR (ASCII DECIMAL O A1Z26 ENTRE CEROS '0')
# ==============================================================================
print("\n" + "="*88)
print("1B. ZEROED OUT COMO DELIMITADOR ('0' SEPARA BYTES ASCII 32..126 O A1Z26 1..26)")
print("="*88)

delim_hits = []
for name, seq in [("dbbi", dbbi), ("faed", faed)]:
    # Todos los subconjuntos no vacios de {a,d,f,h,i} (31) + {b,c,e,g} (15) + vecinos {a,d,f,h} y gemelos {c,e,g}
    subsets = []
    for r in range(1, 6):
        for comb in itertools.combinations(NONPRIMES_CH, r):
            subsets.append("".join(comb))
    for r in range(1, 5):
        for comb in itertools.combinations(PRIMES_CH, r):
            subsets.append("".join(comb))
    for zset in subsets:
        # Reemplazar zset por '0' y hacer split('0')
        ds = "".join("0" if c in zset else str(ord(c) - ord('a') + 1) for c in seq)
        parts = [p for p in ds.split("0") if p]
        if len(parts) < 6:
            continue
        vals = [int(p) for p in parts]
        # Modo 1: todos caen en ASCII imprimible (32..126) o al menos >= 85%
        ascii_ok = sum(1 for v in vals if 32 <= v <= 126) / len(vals)
        a1z26_ok = sum(1 for v in vals if 1 <= v <= 26) / len(vals)
        if ascii_ok >= 0.80:
            s_out = "".join(chr(v) if 32 <= v <= 126 else "?" for v in vals)
            delim_hits.append((ascii_ok, "ASCII", name, zset, len(vals), s_out[:60]))
            candidatos_aes.add(s_out)
        if a1z26_ok >= 0.85:
            s_out = "".join(chr(v + 96) if 1 <= v <= 26 else "?" for v in vals)
            delim_hits.append((a1z26_ok, "A1Z26", name, zset, len(vals), s_out[:60]))
            candidatos_aes.add(s_out)

delim_hits.sort(key=lambda x: x[0], reverse=True)
print(f"Delimitadores '0' con >=80% ASCII o >=85% A1Z26: {len(delim_hits)}")
for score, mode, name, zset, nvals, preview in delim_hits[:10]:
    print(f"  [{name} | {mode:5s} | zero='{zset:5s}'] match={score:.2f} (n={nvals:3d}) -> '{preview}'")

# ==============================================================================
# PARTE 2: OPCION 2 (TABLERO 14x14 + YINYANG + YELLOWBLUEPRIMES + MATRIXSUMLIST + CIAOBELLAO)
# ==============================================================================
print("\n" + "="*88)
print("2. OPCION 2: TABLERO 14x14 + OPERADOR YINYANG + INGREDIENTES #8446 + FASES 1-3.2")
print("="*88)

GRID_14x14 = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,1,0],
    [0,1,0,1,1,1,1,1,1,1,0,0,1,0],
    [0,1,0,1,0,0,0,0,0,1,0,0,1,0],
    [0,1,0,1,0,1,1,1,0,1,0,0,1,0],
    [0,1,0,1,0,1,0,1,0,1,0,0,1,0],
    [0,1,0,1,0,1,0,0,0,1,0,0,1,0],
    [0,1,0,1,0,1,1,1,1,1,0,0,1,0],
    [0,1,0,1,0,0,0,0,0,0,0,0,1,0],
    [0,1,0,1,1,1,1,1,1,1,1,1,1,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,1],
]

# Sumas de filas y cols del tablero, y solo en indices primos {2, 3, 5, 7, 11, 13} (1-based y 0-based)
row_sums = [sum(r) for r in GRID_14x14]
col_sums = [sum(GRID_14x14[r][c] for r in range(14)) for c in range(14)]
prime_idx_0 = [2, 3, 5, 7, 11, 13]
prime_idx_1 = [1, 2, 4, 6, 10, 12] # 1-based primes 2,3,5,7,11,13

for idx_name, pidx in [("p0", prime_idx_0), ("p1", prime_idx_1)]:
    msl_p = "".join(str(row_sums[i]) for i in pidx) + "".join(str(col_sums[i]) for i in pidx)
    candidatos_aes.add(msl_p)
    candidatos_aes.add("228769" + msl_p + "ciaobellao")
    candidatos_aes.add("997" + msl_p + "ciaobellao")

# Operador YinYang (inversion de bits ~b & 0xff, reverse, swap mitades) sobre los ingredientes reales
ing_real = {
    "ybp": ["228769", "997", "228", "769", "yellowblueprimes", "23314712777179103151167191"],
    "msl": ["6108766549978798108108736759668", "matrixsumlist"],
    "lwb": ["ciaobellao", "lastwordsbeforearchichoice"],
    "yy":  ["0x5f3759df", "1597463007", "5f3759df", "yinyang", "yingyang", "42"],
}

def yinyang_transforms(s: str):
    out = [s, s[::-1]]
    mid = len(s) // 2
    out.append(s[mid:] + s[:mid])
    # Bitwise invert each byte (mask 0x7f / 0xff) and reverse (exacto metodo del log 8446!)
    b = s.encode("utf-8")
    inv_rev = bytes((~x & 0xff) for x in b)[::-1]
    out.append(inv_rev.decode("latin1"))
    return out

# Combinar las 4 ranuras con variantes YinYang + Fases 1-3.2
base_combos = [
    "9976108766549978798108108736759668ciaobellao",
    "2287696108766549978798108108736759668ciaobellao",
    "6108766549978798108108736759668ciaobellao",
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
    "theflowerblossomsthroughwhatseemstobeaconcretesurfacecausalityjacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
]
for bc in base_combos:
    for tr in yinyang_transforms(bc):
        candidatos_aes.add(tr)

for a in ing_real["ybp"]:
    for b in ing_real["msl"]:
        for c in ing_real["lwb"]:
            for d in ing_real["yy"]:
                for sep in ("", " ", "\n"):
                    s = sep.join([a, b, c, d])
                    candidatos_aes.add(s)
                    candidatos_aes.add(s[::-1])

# Evaluacion AES-256-CBC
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

print(f"\n=== RESULTADOS EXP 534 (PRIMOS BASE-4 + DELIMITADOR '0' + OPCION 2 YINYANG/TABLERO) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
