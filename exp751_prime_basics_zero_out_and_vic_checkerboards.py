#!/usr/bin/env python3
"""
Exp 751: The Prime Basics Partition (b,c,e,g vs a,d,f,h,i), Zero-Out (OP_0),
and VIC Straddling Checkerboards on dbbi (91) & faed (570).

Mathematical Discovery:
- In dbbi (91 symbols): 61 primes (PRIME #18!), 30 non-primes (2*3*5). 91 = 7*13.
- In faed (570 symbols): 277 primes (PRIME #59!), 293 non-primes (PRIME #62!). 293 - 277 = 16 (AES block size).
- The prime basics: b=2, c=3, e=5, g=7.
- Zeroed out / OP_0: 0x00 / o (which is missing from both dbbi and faed!).

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B
- Targets: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt
"""

import os
import sys
import base64
import hashlib
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 751: PARTICIÓN DE PRIMOS BÁSICOS, ZERO-OUT (OP_0) Y VIC CHECKERBOARDS")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and len(res_p2["pt"]) == 648, f"Control P2 falló: {res_p2}"
print(f"  [*] Control P2 PASS: {len(res_p2['pt'])} bytes recuperados.")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"Control P32 falló: {res_p32}"
print(f"  [*] Control P32 PASS: {len(res_p32['pt'])} bytes recuperados.")
print("  [*] CONTROLES POSITIVOS: 2/2 PASS.")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS AUTÉNTICOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Cargando Candados Auténticos...")
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)

# ---------------------------------------------------------------------------
# 3. CONSTRUCCIÓN DE CANDIDATOS: ZERO-OUT Y PARTICIÓN DE PRIMOS
# ---------------------------------------------------------------------------
print("\n[+] 3. Construyendo Transformaciones Matemáticas de dbbi y faed...")

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

import json
with open(os.path.join(BASE_DIR, "naddiseo_audit/salphaseion.ipynb")) as f:
    nb = json.load(f)
faed = ""
for cell in nb["cells"]:
    src = "".join(cell.get("source", []))
    if "faed" in src:
        lines = [l for l in src.split("\n") if l.strip().startswith(">")]
        faed = lines[2].replace(">", "").replace(" ", "").strip()
        break

primes = {"b", "c", "e", "g"}
non_primes = {"a", "d", "f", "h", "i"}

cands = set()

# A. Bitmasks binarios (1=primo, 0=no primo) y complementos (0=primo, 1=no primo)
def pack_bitmask(bitstr):
    results = []
    # 8-bit MSB first
    pad8 = (8 - len(bitstr) % 8) % 8
    b8_1 = bitstr + "0" * pad8
    bytes8_1 = bytes([int(b8_1[i:i+8], 2) for i in range(0, len(b8_1), 8)])
    results.append(bytes8_1)
    b8_2 = "0" * pad8 + bitstr
    bytes8_2 = bytes([int(b8_2[i:i+8], 2) for i in range(0, len(b8_2), 8)])
    results.append(bytes8_2)
    # 7-bit ASCII
    pad7 = (7 - len(bitstr) % 7) % 7
    b7 = bitstr + "0" * pad7
    bytes7 = bytes([int(b7[i:i+7], 2) for i in range(0, len(b7), 7)])
    results.append(bytes7)
    return results

dbbi_mask = "".join("1" if ch in primes else "0" for ch in dbbi)
dbbi_mask_inv = "".join("0" if ch in primes else "1" for ch in dbbi)
faed_mask = "".join("1" if ch in primes else "0" for ch in faed)
faed_mask_inv = "".join("0" if ch in primes else "1" for ch in faed)

for m in [dbbi_mask, dbbi_mask_inv]:
    cands.add(m)
    cands.add(hashlib.sha256(m.encode()).hexdigest())
    for b in pack_bitmask(m):
        cands.add(b.hex())
        cands.add(hashlib.sha256(b).hexdigest())
        try:
            cands.add(b.decode('latin1'))
        except:
            pass

for m in [faed_mask[:128], faed_mask_inv[:128]]: # sub-blocks
    cands.add(m)
    cands.add(hashlib.sha256(m.encode()).hexdigest())

# B. Zero-out strings (reemplazando primos por '0' o no-primos por '0')
# 1. Primos reemplazados por 0:
dbbi_zero_primes = "".join("0" if ch in primes else ch for ch in dbbi)
dbbi_zero_nonprimes = "".join("0" if ch in non_primes else ch for ch in dbbi)
faed_zero_primes = "".join("0" if ch in primes else ch for ch in faed)
faed_zero_nonprimes = "".join("0" if ch in non_primes else ch for ch in faed)

for s in [dbbi_zero_primes, dbbi_zero_nonprimes, faed_zero_primes, faed_zero_nonprimes]:
    cands.add(s)
    cands.add(hashlib.sha256(s.encode()).hexdigest())
    # As decimal translation (a-i -> 1-9, 0 -> 0)
    mapping = {ch: str(ord(ch) - ord('a') + 1) for ch in 'abcdefghi'}
    mapping['0'] = '0'
    dec_s = "".join(mapping.get(c, '0') for c in s)
    cands.add(dec_s)
    cands.add(hashlib.sha256(dec_s.encode()).hexdigest())

# C. Extracción pura de sub-secuencias (solo primos / solo no-primos)
dbbi_only_primes = "".join(ch for ch in dbbi if ch in primes)
dbbi_only_nonprimes = "".join(ch for ch in dbbi if ch in non_primes)
cands.add(dbbi_only_primes)
cands.add(hashlib.sha256(dbbi_only_primes.encode()).hexdigest())
cands.add(dbbi_only_nonprimes)
cands.add(hashlib.sha256(dbbi_only_nonprimes.encode()).hexdigest())

# D. VIC Straddling Checkerboard Decodes sobre dbbi (usando palabras clave británicas/génesis)
def build_straddling_checkerboard(keyword, alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ./", markers=(1, 4)):
    # Simple Straddling Checkerboard builder
    key_clean = ""
    for ch in keyword.upper():
        if ch in alphabet and ch not in key_clean:
            key_clean += ch
    rem = [ch for ch in alphabet if ch not in key_clean]
    full_alpha = key_clean + "".join(rem)
    
    # 3 rows: top (8 chars, 2 empty slots at markers), row1 (10 chars), row2 (10 chars)
    m1, m2 = sorted(markers)
    top_row = {}
    alpha_idx = 0
    for col in range(10):
        if col in (m1, m2):
            continue
        if alpha_idx < len(full_alpha):
            top_row[col] = full_alpha[alpha_idx]
            alpha_idx += 1
            
    row1 = {}
    for col in range(10):
        if alpha_idx < len(full_alpha):
            row1[col] = full_alpha[alpha_idx]
            alpha_idx += 1
            
    row2 = {}
    for col in range(10):
        if alpha_idx < len(full_alpha):
            row2[col] = full_alpha[alpha_idx]
            alpha_idx += 1
            
    return top_row, row1, row2, m1, m2

def decode_checkerboard(digits, top_row, row1, row2, m1, m2):
    res = []
    i = 0
    while i < len(digits):
        d = int(digits[i])
        if d == m1:
            if i + 1 < len(digits):
                d2 = int(digits[i+1])
                res.append(row1.get(d2, '?'))
                i += 2
            else:
                break
        elif d == m2:
            if i + 1 < len(digits):
                d2 = int(digits[i+1])
                res.append(row2.get(d2, '?'))
                i += 2
            else:
                break
        else:
            res.append(top_row.get(d, '?'))
            i += 1
    return "".join(res)

# Evaluate checkerboards with different keywords and marker pairs
dbbi_digits = "".join(str(ord(ch) - ord('a') + 1) for ch in dbbi)
keywords = [
    "FUBCDORA", "ALISTAIR", "DARLING", "CHANCELLOR", "THETIMES",
    "BAILOUT", "GORDONBROWN", "MERVYNKING", "MATRIXSUMLIST",
    "THEMATRIXHASYOU", "SALVATION", "YINYANG"
]
marker_pairs = [(1, 4), (2, 5), (3, 7), (1, 8), (2, 7)]

for kw in keywords:
    for m1, m2 in marker_pairs:
        top_row, row1, row2, m1, m2 = build_straddling_checkerboard(kw, markers=(m1, m2))
        dec = decode_checkerboard(dbbi_digits, top_row, row1, row2, m1, m2)
        dec_clean = dec.replace('?', '')
        if len(dec_clean) >= 20:
            cands.add(dec_clean.lower())
            cands.add(dec_clean)
            cands.add(hashlib.sha256(dec_clean.lower().encode()).hexdigest())

candidatos_passwords = list(cands)
print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_passwords)}")

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO CONTRA salph_inner, p32_trailing Y cosmic
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico Integral (EVP sha256 + md5)...")

targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

hits = []
total_evals = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name}...")
    for pw in candidatos_passwords:
        pw_b = pw.encode("latin1", errors="ignore")
        for kdf in ["sha256", "md5"]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "password": pw[:60],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n[HIT] Candado: {c_name} | Password: {pw[:50]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals}")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if len(hits) == 0:
    print("\n[+] Conclusión Exp 751: 0 hits directos. Las decodificaciones de Straddling Checkerboard y bitmasks de primos básicos de dbbi/faed no abren directamente salph_inner, p32_trailing o cosmic bajo EVP sha256/md5.")
