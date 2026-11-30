# -*- coding: utf-8 -*-
"""
Experimento Forense: Modulación Romana de tail_64 (CIV = 104, XC = 90, DESK)
=============================================================================
Entrada:
  tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA" (64 caracteres)

Hipótesis del Descubrimiento Romano:
  1. VIC al revés es CIV = 104 en números romanos (C=100, IV=4).
  2. 104 es el número sagrado del reto (worth hundred four, 104 bits de matrixsumlist, 104 primos de faed, celda 104 #FEFEFE/DESK).
  3. tail_64 comienza con XC = 90 en números romanos (índices 0..90 de los 91 caracteres).
  4. Evaluación de claves deterministas:
     - CIV, VIC, DESK, CIVDESK, DESKCIV, XC, CIVXC, HUNDREDFOUR, WORTHHUNDREDFOUR
  5. Cifrados evaluados:
     - Vigenère estándar ((C - K) mod 26)
     - Beaufort clásico ((K - C) mod 26)
     - Aditivo ((C + K) mod 26)
     - Autokey con semillas CIV y DESK
  6. Oráculos:
     - Detección de palabras inglesas y diccionario BIP39
     - SECP256K1 para HALF (1GSMG1...) y LUCY (17ucy1...)
     - ct_p32_trailing.txt (bóveda de 64 bytes de claves)
     - ct_salphaseion.txt (80B)
"""

import sys, os, hashlib, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]

tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

keys = [
    "CIV",
    "VIC",
    "DESK",
    "CIVDESK",
    "DESKCIV",
    "XC",
    "CIVXC",
    "XCCIV",
    "HUNDREDFOUR",
    "WORTHHUNDREDFOUR",
    "ONEFORONEFOURFORONE",
    "HALFINNEY",
    "FRANFINNEY"
]

def vigenere_sub(ct, key):
    return "".join(chr(ord('A') + (ord(c) - ord('A') - (ord(key[i % len(key)]) - ord('A'))) % 26) for i, c in enumerate(ct))

def vigenere_add(ct, key):
    return "".join(chr(ord('A') + (ord(c) - ord('A') + (ord(key[i % len(key)]) - ord('A'))) % 26) for i, c in enumerate(ct))

def beaufort(ct, key):
    return "".join(chr(ord('A') + (ord(key[i % len(key)]) - ord('A') - (ord(c) - ord('A'))) % 26) for i, c in enumerate(ct))

def autokey_vigenere(ct, seed):
    pt = []
    stream = list(seed)
    for i, c in enumerate(ct):
        k = stream[i]
        p = chr(ord('A') + (ord(c) - ord('A') - (ord(k) - ord('A'))) % 26)
        pt.append(p)
        stream.append(p)
    return "".join(pt)

def autokey_beaufort(ct, seed):
    pt = []
    stream = list(seed)
    for i, c in enumerate(ct):
        k = stream[i]
        p = chr(ord('A') + (ord(k) - ord('A') - (ord(c) - ord('A'))) % 26)
        pt.append(p)
        stream.append(p)
    return "".join(pt)

def calc_ic(s):
    n = len(s)
    if n <= 1: return 0.0
    freqs = {}
    for c in s: freqs[c] = freqs.get(c, 0) + 1
    return sum(f * (f - 1) for f in freqs.values()) / (n * (n - 1))

words_target = ["THE", "AND", "HALF", "LUCY", "KEY", "KEYS", "SEED", "BITCOIN", "PRIVATE", "FUNDS", "FINNEY", "DESK", "LIVE", "YOU", "WON"]

resultados = []

for k in keys:
    for mode, fn in [("vig_sub", vigenere_sub), ("vig_add", vigenere_add), ("beaufort", beaufort)]:
        pt = fn(tail_64, k)
        ic_val = calc_ic(pt)
        found = [w for w in words_target if w in pt]
        resultados.append({
            "key": k,
            "mode": mode,
            "pt": pt,
            "ic": round(ic_val, 5),
            "words": found
        })

# Autokeys
for s in ["CIV", "VIC", "DESK", "XC"]:
    for mode, fn in [("autokey_vig", autokey_vigenere), ("autokey_beau", autokey_beaufort)]:
        pt = fn(tail_64, s)
        ic_val = calc_ic(pt)
        found = [w for w in words_target if w in pt]
        resultados.append({
            "key": s,
            "mode": mode,
            "pt": pt,
            "ic": round(ic_val, 5),
            "words": found
        })

print(f"[+] Total transformaciones evaluadas: {len(resultados)}")

# Evaluación de oráculos
hits_secp = []
hits_p32 = []
hits_salph = []

for r in resultados:
    pt_str = r["pt"]
    pt_bytes = pt_str.encode('ascii')
    
    # 1. Chequeo SECP256K1
    # Mitades de 32 bytes
    h1 = pt_bytes[:32]
    h2 = pt_bytes[32:]
    hit1, addr1 = check_secp256k1_privkey(h1)
    if hit1: hits_secp.append((r["key"], r["mode"], "half1", addr1))
    hit2, addr2 = check_secp256k1_privkey(h2)
    if hit2: hits_secp.append((r["key"], r["mode"], "half2", addr2))
    
    # SHA-256 de todo el texto
    sha_pt = hashlib.sha256(pt_bytes).digest()
    hit_sha, addr_sha = check_secp256k1_privkey(sha_pt)
    if hit_sha: hits_secp.append((r["key"], r["mode"], "sha256_full", addr_sha))

    # 2. Chequeo AES ct_p32_trailing
    for md in ["sha256", "md5"]:
        res_p32 = evaluar_candidato_aes(ct_p32, pt_bytes, md=md)
        if res_p32 and (res_p32.get("secp256k1_match") or res_p32.get("racha", 0) >= 20):
            hits_p32.append((r["key"], r["mode"], md, res_p32))
        res_salph = evaluar_candidato_aes(ct_salph, pt_bytes, md=md)
        if res_salph and (res_salph.get("secp256k1_match") or res_salph.get("racha", 0) >= 20):
            hits_salph.append((r["key"], r["mode"], md, res_salph))

output_data = {
    "experimento": "roman_civ104_tail64",
    "total_transformaciones": len(resultados),
    "hits_secp": hits_secp,
    "hits_p32": hits_p32,
    "hits_salph": hits_salph,
    "top_ic": sorted(resultados, key=lambda x: x["ic"], reverse=True)[:10],
    "con_palabras": [r for r in resultados if r["words"]]
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "exp_roman_civ_desk_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Evaluación completada. Hits SECP: {len(hits_secp)} | Hits p32: {len(hits_p32)} | Hits salph: {len(hits_salph)}")
print("\nTransformaciones con palabras clave encontradas:")
for item in output_data["con_palabras"]:
    print(f"  - Key: {item['key']:<12} | Modo: {item['mode']:<14} | Palabras: {item['words']} | PT: {item['pt'][:36]}...")

print("\nTop 5 con mayor IC:")
for item in output_data["top_ic"][:5]:
    print(f"  - Key: {item['key']:<12} | Modo: {item['mode']:<14} | IC: {item['ic']:.5f} | PT: {item['pt'][:36]}...")
