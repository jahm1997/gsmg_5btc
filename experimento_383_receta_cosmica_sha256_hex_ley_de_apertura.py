#!/usr/bin/env python3
"""
Experimento 383 — Aplicación de la LEY DE APERTURA CANÓNICA a la Receta Cósmica sobre ct_cosmic.txt.

LA LEY DE APERTURA DE GSMG (Comprobada en Fases 1, 2, 3 y 3.2):
En todas las fases sin excepción, la clave pasada a openssl no es el texto plano crudo,
sino su HASH SHA-256 en formato hexadecimal (64 caracteres en minúsculas):
- Fase 1: openssl ... -k hex(sha256("theflowerblossoms..."))
- Fase 2: openssl ... -k hex(sha256("causality"))
- Fase 3.2: openssl ... -k hex(sha256("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"))
           = 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c

En experimentos anteriores de la Receta Cósmica, se probó mayoritariamente el texto crudo.
Este script evalúa sistemáticamente la Ley de Apertura canónica:
  PW = hex(sha256(yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang))
sobre ct_cosmic.txt con KDFs sha256 y md5.
"""

import sys
import base64
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

raw_cosmic = open("puzzles/gsmg_5btc/ct_cosmic.txt", "rb").read().strip()
blob_cosmic = base64.b64decode(raw_cosmic) if not raw_cosmic.startswith(b"Salted__") else raw_cosmic
salt_cosmic = blob_cosmic[8:16]
ct_cosmic = blob_cosmic[16:]
assert salt_cosmic.hex() == "2d3f6fe06dc950e6"

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    dg = hashlib.md5 if md == 'md5' else hashlib.sha256
    d = b''; d_i = b''
    while len(d) < 48:
        h = dg()
        if d_i: h.update(d_i)
        h.update(pw); h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

# 1. Ingredientes de 2019
ybps = ["479484", "484479", "157143", "143157", "159", "24", "157", "143", ""]
matrixsumlist = "6108766549978798108108736759668"
lastwords = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "theone",
    "the one",
    "worthhundredfourtyoftheinvestment",
    "hundredfourty",
    "140",
    "momentoftruth"
]
yinyangs = ["8686", "86", "172", "yinyang", "yin yang", ""]
seps = ["", " ", "_"]

print("=" * 80)
print("EXPERIMENTO 383 — RECETA CÓSMICA CON LEY DE APERTURA CANÓNICA (HEX SHA-256)")
print("=" * 80)

total = 0
pkcs_events = 0
found_hit = False

for ybp in ybps:
    for lw in lastwords:
        for yy in yinyangs:
            for sep in seps:
                components = [ybp, matrixsumlist, lw, yy] if ybp else [matrixsumlist, lw, yy]
                if not yy:
                    components = components[:-1]
                cand_plain = sep.join(components)
                
                # Probar 3 formatos de PW para OpenSSL:
                # 1. hex(sha256(cand_plain)) -> 64 chars hex (LA LEY DE FASE 1, 2, 3.2)
                h_hex = hashlib.sha256(cand_plain.encode('utf-8')).hexdigest().encode('ascii')
                # 2. sha256 raw bytes (32 bytes)
                h_raw = hashlib.sha256(cand_plain.encode('utf-8')).digest()
                # 3. cand_plain crudo (como control)
                raw_plain = cand_plain.encode('utf-8')
                
                for pw_candidate, pw_desc in [(h_hex, "SHA256_HEX"), (h_raw, "SHA256_RAW"), (raw_plain, "PLAIN")]:
                    for md in ('sha256', 'md5'):
                        total += 1
                        k, iv = evp_kdf(pw_candidate, salt_cosmic, md)
                        cipher = AES.new(k, AES.MODE_CBC, iv)
                        pt = cipher.decrypt(ct_cosmic)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                            pkcs_events += 1
                            pt_clean = pt[:-pad]
                            streak = 0; max_s = 0
                            for b in pt_clean:
                                if 32 <= b <= 126 or b in (9, 10, 13):
                                    streak += 1
                                    if streak > max_s: max_s = streak
                                else: streak = 0
                            if max_s >= 24:
                                print(f"\n🔥🔥🔥 ¡¡¡JACKPOT TOTAL EN CT_COSMIC CON LEY DE APERTURA!!! 🔥🔥🔥")
                                print(f"Formato: {pw_desc} | KDF: {md}")
                                print(f"Cadena base: {cand_plain!r}")
                                print(f"PW probada: {pw_candidate!r}")
                                print(f"Plaintext (200B): {pt_clean[:200]!r}")
                                found_hit = True
                                break
                    if found_hit: break
                if found_hit: break
            if found_hit: break
        if found_hit: break
    if found_hit: break

print(f"\nOperaciones evaluadas: {total:,}")
print(f"Eventos estocásticos PKCS#7: {pkcs_events}")
print(f"Hits reales: {found_hit}")
print("=" * 80)

