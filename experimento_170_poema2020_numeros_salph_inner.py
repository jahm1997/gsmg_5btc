#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 170: El Poema Canónico 2020 ('Roses are White...'), sus Valores Numéricos Exactos (95, 15, 479, 484)
y la Síntaxis 'shabef four first hint is your last command ... shabef anstoo' sobre salph_inner.

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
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

# 1. Los Componentes del Poema Oficial 2020
poem_lines = [
    "Roses are White but often Red.",
    "roses are white but often red",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "yellow has a number and so does blue",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "beware that the rabbits nest may contain a whole lot more",
    "rabbits nest",
    "rabbitsnest",
    "Hush hush.",
    "hush hush",
    "hushhush",
]

# 2. Los Valores Numéricos Descifrados del Poema:
# White = 95 celdas cero de Génesis
# Red = 15 px (la línea roja inferior #ed1c24 de 15 px) o 101 celdas (1s)
# Yellow = 479 (suma de primos amarillos)
# Blue = 484 (suma de primos azules)
# Four = 4 (la palabra inicial descubierta en la sopa)
num_values = [
    "95", "15", "479", "484", "4", "963", "101",
    "95 15 479 484", "95_15_479_484", "9515479484",
    "479 484", "479_484", "479484",
    "4 479 484", "4_479_484", "4479484",
    "95 479 484", "95_479_484", "95479484",
    "15 479 484", "15_479_484", "15479484",
    "white95red15yellow479blue484",
    "yellow479blue484",
]

# 3. your last command
last_cmds = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "matrixsumlist",
    "thispassword",
]

# 4. anstoo (respuesta también / respuesta 2)
ans_list = [
    "ciaobellao",
    "theone",
    "lastwordsbeforearchichoice",
    "thispassword",
    "halfandbetterhalf",
    "salvation",
    "SalPhaseIon",
    "cosmicduality",
    "",
]

# Generación de candidatos combinatorios
candidates = set()

# A) Poema y números directos
for p in poem_lines + num_values:
    candidates.add(p)
    candidates.add(p.lower())
    candidates.add(p.upper())
    candidates.add(p.replace(" ", ""))

# B) Combinaciones: [HINT] [CMD] [ANS]
for h in num_values[:15] + poem_lines[:6]:
    for cmd in last_cmds[:4]:
        for ans in ans_list[:4]:
            for sep in ["", " ", "_", "\n"]:
                # Caso 1: h + cmd
                candidates.add(f"{h}{sep}{cmd}")
                candidates.add(f"{cmd}{sep}{h}")
                # Caso 2: h + cmd + ans
                if ans:
                    candidates.add(f"{h}{sep}{cmd}{sep}{ans}")
                    candidates.add(f"{cmd}{sep}{h}{sep}{ans}")

# C) Aplicación del operador 'shabef' (SHA-256 Before):
# sha256(hint) + sha256(cmd), sha256(hint) + cmd, etc.
shabef_candidates = set()
for h in ["479484", "479_484", "4479484", "9515479484", "yellowhasanumberandsodoesblue", "rosesarewhitebutoftenred"]:
    h_sha = hashlib.sha256(h.encode("utf-8")).hexdigest()
    for cmd in ["89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", "HASHTHETEXT", "hashthetext", "thispassword"]:
        cmd_sha = hashlib.sha256(cmd.encode("utf-8")).hexdigest()
        for ans in ["ciaobellao", "thispassword", ""]:
            ans_sha = hashlib.sha256(ans.encode("utf-8")).hexdigest() if ans else ""
            for sep in ["", "\n", " ", "_"]:
                shabef_candidates.add(f"{h_sha}{sep}{cmd}")
                shabef_candidates.add(f"{h_sha}{sep}{cmd_sha}")
                shabef_candidates.add(f"{h}{sep}{cmd_sha}")
                if ans:
                    shabef_candidates.add(f"{h_sha}{sep}{cmd}{sep}{ans_sha}")
                    shabef_candidates.add(f"{h_sha}{sep}{cmd_sha}{sep}{ans_sha}")
                    shabef_candidates.add(f"{h}{sep}{cmd}{sep}{ans_sha}")

candidates.update(shabef_candidates)

# D) Modos criptográficos (raw, sha256_hex, sha256_upper, md5)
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

print(f"Total candidatos evaluados en Exp 170: {len(final_candidates)}")

total_ops = 0
hits = []

for oname, (salt, ct) in oracles_80b.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in final_candidates:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops += 1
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
                        hits.append((oname, md, cand, clean))
            except Exception:
                pass

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas en Exp 170: {total_ops}")
print(f"Total aciertos: {len(hits)}")
if not hits:
    print("Ninguna combinación del Poema 2020 / sintaxis shabef abrió los oráculos.")

