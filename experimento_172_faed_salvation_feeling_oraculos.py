#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 172: La Pista Canónica del Sentimiento de Salvación ('Feeling of the Phase's Name'),
Modularidad de faed (570 = 6 x 91 + 24) y Evaluación Exhaustiva contra salph_inner y p32_trailing.

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

oracles_80b = {
    "salph_inner (80B)": (salph_salt, salph_ct),
    "p32_trailing (80B)": (p32_salt, p32_ct),
}

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# 1. Cargar bloques
salph = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))
faed = salph["faed"]
dbbi = salph["dbbi"]
assert len(faed) == 570
assert len(dbbi) == 91

m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# 2. Catálogo de Salvación y Sentimiento del Nombre de la Fase
salvation_terms = [
    # Cita textual del creador
    "salvation",
    "salphation",
    "SalPhaseIon",
    "salphaseion",
    "SALPHASEION",
    "SALVATION",
    "feeling of the phases name",
    "feelingofthephasesname",
    "feeling of salvation",
    "feelingofsalvation",
    "the feeling of salvation",
    "thefeelingofsalvation",
    "breaking salphation should give the feeling of the phases name",
    "breakingsalphationshouldgivethefeelingofthephasesname",
    "give the feeling of the phases name",
    "givethefeelingofthephasesname",
    # Términos semánticos afines
    "redemption",
    "deliverance",
    "liberation",
    "sanctuary",
    "eternal life",
    "eternallife",
    "peace",
    "freedom",
    "grace",
    "mercy",
    "saved",
    "haven",
    "nirvana",
    "resurrection",
    "cosmic salvation",
    "cosmicsalvation",
    "cosmic duality",
    "cosmicduality",
    "CosmicDuality",
    "duality",
]

# 3. Transformaciones modulares de faed (570 chars)
# Relación fundamental: 570 = 6 * 91 + 24
dbbi_rep = (dbbi * 7)[:len(faed)]
m91_rep = (m91.lower() * 7)[:len(faed)]

diff_dbbi_m91 = []
for cd, cm in zip(dbbi, m91):
    diff_dbbi_m91.append(chr(ord('a') + ((ord(cd) - ord('a') - (ord(cm) - ord('A'))) % 26)))
diff_91_rep = ("".join(diff_dbbi_m91) * 7)[:len(faed)]

transformed_strings = []

# A) faed operado con dbbi
v_sub_dbbi = "".join(chr((ord(f) - ord('a') - (ord(d) - ord('a'))) % 26 + ord('a')) for f, d in zip(faed, dbbi_rep))
b_sub_dbbi = "".join(chr((ord(d) - ord('a') - (ord(f) - ord('a'))) % 26 + ord('a')) for f, d in zip(faed, dbbi_rep))
transformed_strings.extend([v_sub_dbbi, b_sub_dbbi])

# B) faed operado con M91
v_sub_m91 = "".join(chr((ord(f) - ord('a') - (ord(m) - ord('a'))) % 26 + ord('a')) for f, m in zip(faed, m91_rep))
b_sub_m91 = "".join(chr((ord(m) - ord('a') - (ord(f) - ord('a'))) % 26 + ord('a')) for f, m in zip(faed, m91_rep))
transformed_strings.extend([v_sub_m91, b_sub_m91])

# C) faed operado con diff_91
v_sub_diff = "".join(chr((ord(f) - ord('a') - (ord(d) - ord('a'))) % 26 + ord('a')) for f, d in zip(faed, diff_91_rep))
b_sub_diff = "".join(chr((ord(d) - ord('a') - (ord(f) - ord('a'))) % 26 + ord('a')) for f, d in zip(faed, diff_91_rep))
transformed_strings.extend([v_sub_diff, b_sub_diff])

# D) faed operado con claves de salvación
for st in ["salvation", "salphation", "salphaseion", "cosmicduality"]:
    st_rep = (st * (570 // len(st) + 1))[:570]
    v_st = "".join(chr((ord(f) - ord('a') - (ord(s) - ord('a'))) % 26 + ord('a')) for f, s in zip(faed, st_rep))
    b_st = "".join(chr((ord(s) - ord('a') - (ord(f) - ord('a'))) % 26 + ord('a')) for f, s in zip(faed, st_rep))
    transformed_strings.extend([v_st, b_st])

# 4. Generación de Passphrases
candidates = set()

# Términos de salvación directos
for t in salvation_terms:
    candidates.add(t)
    candidates.add(t.lower())
    candidates.add(t.upper())
    candidates.add(t.replace(" ", ""))

# Cruces de salvación con los mandatos del puzzle
for st in salvation_terms[:15]:
    for kw in ["thispassword", "479484", "matrixsumlist", "ciaobellao", "enter", "yinyang"]:
        candidates.add(f"{st}{kw}")
        candidates.add(f"{kw}{st}")
        candidates.add(f"{st}_{kw}")
        candidates.add(f"{st}\n{kw}")
        candidates.add(hashlib.sha256(f"{st}{kw}".encode()).hexdigest())

# Fragmentos de las transformaciones modulares de faed
for ts in transformed_strings:
    # Inicio, final y subcadenas clave
    candidates.add(ts[:32])
    candidates.add(ts[:64])
    candidates.add(ts[-24:]) # El residuo exacto de 24 caracteres!
    candidates.add(ts[-32:])
    candidates.add(ts[-64:])
    # Hash completo
    candidates.add(hashlib.sha256(ts.encode()).hexdigest())
    candidates.add(hashlib.sha256(ts[:64].encode()).hexdigest())
    candidates.add(hashlib.sha256(ts[-24:].encode()).hexdigest())

# Cruce especial del residuo de 24 caracteres (570 % 91 = 24)
residuo_24 = v_sub_dbbi[-24:] # "fahtadawazzduhvafzdhezbb"
candidates.add(residuo_24)
candidates.add(residuo_24.upper())
candidates.add(hashlib.sha256(residuo_24.encode()).hexdigest())
for kw in ["thispassword", "479484", "ciaobellao"]:
    candidates.add(f"{residuo_24}{kw}")
    candidates.add(f"{kw}{residuo_24}")
    candidates.add(hashlib.sha256(f"{residuo_24}{kw}".encode()).hexdigest())

# Formatos criptográficos: raw, sha256_hex, sha256_upper, md5
final_candidates = set()
for c in candidates:
    final_candidates.add(c)
    final_candidates.add(c.lower())
    final_candidates.add(c.upper())
    b = c.encode("utf-8")
    h256 = hashlib.sha256(b).hexdigest()
    final_candidates.add(h256)
    final_candidates.add(h256.upper())
    h_md5 = hashlib.md5(b).hexdigest()
    final_candidates.add(h_md5)

print(f"Total candidatos evaluados en Exp 172: {len(final_candidates)}")

total_ops_80b = 0
hits_80b = []

for oname, (salt, ct) in oracles_80b.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in final_candidates:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops_80b += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT CONFIRMADO EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits_80b.append((oname, md, cand, clean))
            except Exception:
                pass

# Prueba Cósmica
print(f"\n--- Probando candidatos como 'yinyang' en Receta Cósmica ---")
msl_val = "6108766549978798108108736759668"
lwbac_val = "ciaobellao"

yinyang_sample = [c for c in candidates if len(c) in (24, 32, 64)][:25]
cosmic_ops = 0
cosmic_hits = []

for yy in yinyang_sample:
    for ybp in ["479484", "963"]:
        for sep in ["", "_"]:
            combo = f"{ybp}{sep}{msl_val}{sep}{lwbac_val}{sep}{yy}"
            for p_cos in [combo, hashlib.sha256(combo.encode()).hexdigest()]:
                p_b = p_cos.encode("utf-8")
                for md in ("sha256", "md5"):
                    cosmic_ops += 1
                    try:
                        k, iv = openssl_kdf(p_b, cosmic_salt, md=md)
                        cipher = AES.new(k, AES.MODE_CBC, iv)
                        pt = cipher.decrypt(cosmic_ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                            clean = pt[:-pad]
                            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                            ratio = printable / len(clean) if clean else 0
                            if ratio >= 0.70:
                                print(f"\n[★★★ HIT CÓSMICO ★★★]")
                                print(f"Combo: {combo[:60]}... | KDF: {md}")
                                print(f"Plaintext ({len(clean)}B): {clean[:100]}")
                                cosmic_hits.append((md, combo, clean))
                    except Exception:
                        pass

print(f"\n==========================================")
print(f"Total operaciones 80B evaluadas en Exp 172: {total_ops_80b} | Hits: {len(hits_80b)}")
print(f"Total operaciones Cósmicas evaluadas: {cosmic_ops} | Hits: {len(cosmic_hits)}")
if not hits_80b and not cosmic_hits:
    print("Ninguna combinación de salvación / faed abrió los oráculos.")

