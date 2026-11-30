#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 160b: Búsqueda exhaustiva sin paradas en falsos positivos.
Exige:
- Ratio imprimible >= 0.70
- O si empieza por 5, K, L: exige que los primeros 51 bytes sean Base58 válidos.
Evalúa toda la cuadrícula de combinaciones del libro "Cosmic Duality" contra Cosmic y Salphaseion.
"""
import base64
import hashlib
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        # Criterio estricto anti falsos positivos
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

book_strings = [
    "Cosmic Duality", "cosmic duality", "cosmicduality",
    "Cosmic Duality: Mysteries of the Unknown", "Mysteries of the Unknown",
    "Time-Life Books", "Time Life", "1991", "Cosmic Duality 1991",
    "080947535X", "9780809475353", "0809475368", "9780809475360",
    "90025983", "BL65.C8 C67 1991",
    "The Primal Division", "The Constant Struggle", "Forces in the Balance",
    "The Shadow Side", "Dance of the Opposites", "Cosmic Order", "Light and Darkness",
    "The Great Divide", "Dualism", "Zoroaster", "Manichaeism", "Yin and Yang"
]

yellowblue_cands = [
    "51923711131723", "23711131723519", "23571113171923",
    "100", "2476", "7624", "yellowblueprimes"
]
matrix_cands = [
    "6108766549978798108108736759668", "matrixsumlist"
]
archichoice_cands = [
    "theone", "ciaobella", "lastwordsbeforearchichoice"
]

print(f"[*] Evaluando cuadrícula completa de Receta Cósmica x Metadatos del Libro...")
total_combos = 0
hits = 0

for yb in yellowblue_cands:
    for ms in matrix_cands:
        for ac in archichoice_cands:
            for yy in book_strings:
                total_combos += 1
                for sep in ["", " "]:
                    combo = f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}"
                    h = hashlib.sha256(combo.encode()).hexdigest()
                    if test_pw(h, f"Cosmic_Recipe: {combo[:40]}"):
                        hits += 1
                        break
                    
                    h_indiv = hashlib.sha256(
                        hashlib.sha256(yb.encode()).digest() +
                        hashlib.sha256(ms.encode()).digest() +
                        hashlib.sha256(ac.encode()).digest() +
                        hashlib.sha256(yy.encode()).digest()
                    ).hexdigest()
                    if test_pw(h_indiv, f"Cosmic_Recipe_Indiv: {yy}"):
                        hits += 1
                        break

print(f"[+] Fin Experimento 160b. Combinaciones probadas: {total_combos}. Hits reales: {hits}")
