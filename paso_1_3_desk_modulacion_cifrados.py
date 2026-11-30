# -*- coding: utf-8 -*-
"""
Paso 1.3: Modulación con DESK y Claves Contextuales (Vigenère / Beaufort)
========================================================================
Entrada:
  tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA" (64 caracteres)
Objetivo:
  Descifrar tail_64 con las claves deterministas del reto:
  - DESK, YOUWON, VIC, FUBCDORA.LETHI, THEMATRIXHASYOU, CAUSALITY
  Bajo:
  1. Vigenère estándar: (C - K) mod 26
  2. Beaufort clásico:  (K - C) mod 26
  3. Vigenère aditivo:  (C + K) mod 26
  Evaluar:
  - Índice de Coincidencia (IC)
  - Palabras legibles en inglés y palabras BIP39
  - Evaluación SECP256K1 contra HALF / LUCY
  - Evaluación AES contra ct_p32_trailing.txt
"""

import sys, os, hashlib, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import check_secp256k1_privkey, SECP_N, evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]

tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

keys = [
    "DESK",
    "YOUWON",
    "VIC",
    "FUBCDORA.LETHI".replace(".", ""),  # FUBCDORALETHI
    "THEMATRIXHASYOU",
    "CAUSALITY",
    "MATRIXSUMLIST",
    "TERMINAL",
    "HALF",
    "BETTERHALF"
]

def vigenere_sub(ct, key):
    res = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(c) - ord('A') - (ord(k) - ord('A'))) % 26
        res.append(chr(ord('A') + v))
    return "".join(res)

def vigenere_add(ct, key):
    res = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(c) - ord('A') + (ord(k) - ord('A'))) % 26
        res.append(chr(ord('A') + v))
    return "".join(res)

def beaufort(ct, key):
    res = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(k) - ord('A') - (ord(c) - ord('A'))) % 26
        res.append(chr(ord('A') + v))
    return "".join(res)

def calcular_ic(text):
    n = len(text)
    if n <= 1: return 0.0
    freqs = {}
    for c in text:
        freqs[c] = freqs.get(c, 0) + 1
    num = sum(f * (f - 1) for f in freqs.values())
    return num / (n * (n - 1))

palabras_clave = ["THE", "AND", "KEY", "KEYS", "HALF", "BITCOIN", "WALLET", "SEED", "PRIVATE", "FUNDS"]

decodificaciones = []

for k in keys:
    for mode_name, fn in [("vigenere_sub", vigenere_sub), ("beaufort", beaufort), ("vigenere_add", vigenere_add)]:
        pt = fn(tail_64, k)
        ic = calcular_ic(pt)
        hits_palabras = [w for w in palabras_clave if w in pt]
        decodificaciones.append({
            "key": k,
            "mode": mode_name,
            "plaintext": pt,
            "ic": round(ic, 5),
            "words_found": hits_palabras
        })

# Probar contra SECP256K1 y contra ct_p32_trailing
hits_secp = []
hits_aes = []

for item in decodificaciones:
    pt = item["plaintext"]
    
    # 1. Probar como clave secp directa (SHA256 del texto decodificado)
    sha_pt = hashlib.sha256(pt.encode('ascii')).digest()
    hit, addr = check_secp256k1_privkey(sha_pt)
    if hit:
        hits_secp.append((item["key"], item["mode"], addr, "sha256"))
    
    # Probar mitades de 32 bytes
    h1 = pt[:32].encode('ascii')
    h2 = pt[32:].encode('ascii')
    hit1, addr1 = check_secp256k1_privkey(h1)
    if hit1: hits_secp.append((item["key"], item["mode"], addr1, "half1_raw"))
    hit2, addr2 = check_secp256k1_privkey(h2)
    if hit2: hits_secp.append((item["key"], item["mode"], addr2, "half2_raw"))

    # 2. Probar contra AES ct_p32_trailing
    for md in ["sha256", "md5"]:
        res = evaluar_candidato_aes(ct_p32, pt.encode('utf-8'), md=md)
        if res and (res.get("secp256k1_match") or res.get("racha", 0) >= 20):
            hits_aes.append((item["key"], item["mode"], md, res))

output_data = {
    "paso": "1.3",
    "descripcion": "Modulación con DESK y Claves Contextuales (Vigenère / Beaufort)",
    "total_decodificaciones": len(decodificaciones),
    "hits_secp": hits_secp,
    "hits_aes": hits_aes,
    "muestras_alta_coincidencia": sorted(decodificaciones, key=lambda x: x["ic"], reverse=True)[:10]
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_1_3_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 1.3 completado. Total transformaciones evaluadas: {len(decodificaciones)}")
print(f"    - Hits SECP: {len(hits_secp)} | Hits AES: {len(hits_aes)}")
print("\nTop 5 transformaciones con mayor Índice de Coincidencia (IC):")
for item in output_data["muestras_alta_coincidencia"][:5]:
    print(f"  - Key: {item['key']:<16} | Modo: {item['mode']:<12} | IC: {item['ic']:.5f} | Words: {item['words_found']} | PT: {item['plaintext'][:36]}...")
