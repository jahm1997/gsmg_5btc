#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EVALUACIÓN DE CANDIDATOS DE LA MÁSCARA MATRIXSUMLIST Y FILTRADO 56/35 Y 18/6 EN ORÁCULOS AES
=============================================================================================
Candidatos evaluados:
1. Cadena de 56 caracteres conservados: dbibbhcbihaeihbggeegehhefbadhbefcbbfccbfbegcbdbfbfigbeea
2. Cadena de 35 caracteres eliminados:  bfcbegbbeegebbbbhhbffdcgegeecifgebe
3. Cadena de 18 caracteres supervivientes: bbbaegbhhfffccecia
4. Cadena de 6 caracteres discordantes:    bbgheb
5. Variantes con valores numéricos {95, 32, 127, 210, 56, 35, 6}
6. Integración en Cosmic Duality
"""

import json
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fname):
    with open(f"{BASE_DIR}/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_oracle_hit(cand, label=""):
    if not cand: return False
    cand_bytes = cand.encode('utf-8', errors='ignore') if isinstance(cand, str) else cand
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    printable = sum(1 for b in plain if 32 <= b <= 126 or b in (10, 13)) / len(plain)
                    if printable > 0.65:
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain[:100]} 🔥🔥🔥")
                        return True
            except: pass
    return False

cands_direct = [
    # Cadenas de caracteres
    "dbibbhcbihaeihbggeegehhefbadhbefcbbfccbfbegcbdbfbfigbeea", # 56
    "bfcbegbbeegebbbbhhbffdcgegeecifgebe",                      # 35
    "bbbaegbhhfffccecia",                                       # 18
    "bbgheb",                                                   # 6
    
    # Numéricas
    "95", "32", "9532", "3295",
    "yellow6blue35", "blue35yellow6",
    "yellow32blue95", "blue95yellow32",
    "3556", "5635",
    
    # Inversiones H8
    "bbbaegbhhfffccecia"[::-1],
    "dbibbhcbihaeihbggeegehhefbadhbefcbbfccbfbegcbdbfbfigbeea"[::-1]
]

hits = 0
print(f"Probando {len(cands_direct)} candidatos directos en los 4 oráculos...")
for c in cands_direct:
    if test_oracle_hit(c, f"Direct: {c[:20]}"): hits += 1
    if test_oracle_hit(hashlib.sha256(c.encode()).hexdigest(), f"SHA256: {c[:20]}"): hits += 1

# En Cosmic Duality
MAT_SUM = "6108766549978798108108736759668"
ARCHI = "lastwordsbeforearchichoice"
YY_LIST = ["yinyang", "cosmicduality", "95", "32", "127"]

print("Probando combinaciones en Cosmic Duality...")
for ybp in ["bbbaegbhhfffccecia", "bbgheb", "95", "32", "56", "35", "356", "635"]:
    for yy in YY_LIST:
        for sep in ["", " ", ".", "\n"]:
            p = f"{ybp}{sep}{MAT_SUM}{sep}{ARCHI}{sep}{yy}"
            if test_oracle_hit(p, f"Cosmic: ybp={ybp[:10]}, yy={yy}"): hits += 1
            h_p = hashlib.sha256(p.encode()).hexdigest()
            if test_oracle_hit(h_p, f"Cosmic SHA256"): hits += 1

print(f"Pruebas finalizadas. Total hits: {hits}")

