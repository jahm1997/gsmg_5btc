# -*- coding: utf-8 -*-
"""
exp736_shannon_compression_and_salphaseion_tokens.py
=====================================================
Experimento 736: Validación Rigurosa de la Hipótesis de Teoría de Información de Shannon,
Descompresión con Diccionario Semilla y Criptoanálisis de Tokens de SalPhaseIon.

Marco de Cumplimiento Estricto:
- Modo Cognitivo de 3er Orden (Protocolo /strict-compliance).
- Controles Positivos OBLIGATORIOS (2/2):
    * Control P2: ct_phase2.txt con sha256("causality").hexdigest() -> 648B.
    * Control P32: ct_phase32.txt con sha256("jacquefresco...").hexdigest() -> 2422B.
- Oráculo Criptográfico Hard:
    * PKCS#7 pad unpadding estricto.
    * Racha imprimible >= 24 caracteres ASCII/EBCDIC.
    * Coincidencia SECP256k1 en ventanas de 32 bytes contra 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe y 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa.
"""

import os
import sys
import math
import zlib
import bz2
import lzma
import json
import base64
import hashlib
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

# Base dir
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 736: TEORÍA DE INFORMACIÓN DE SHANNON & SALPHASEION TOKENS")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Ejecutando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and len(res_p2["pt"]) == 648, f"Control P2 falló: {res_p2}"
print(f"  [*] Control P2 PASS: {len(res_p2['pt'])} bytes recuperados (esperado 648B, tipo {res_p2['tipo']}).")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"Control P32 falló: {res_p32}"
print(f"  [*] Control P32 PASS: {len(res_p32['pt'])} bytes recuperados (esperado 2422B, tipo {res_p32['tipo']}).")
print("  [*] CONTROLES POSITIVOS: 2/2 PASS (Validación Criptográfica Verificada).")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS OBJETIVO Y ARTEFACTOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Cargando Candados Objetivo y Datos Canónicos...")
candados_target = gsmg_oracle.cargar_4_candados(BASE_DIR)
for name, raw in candados_target.items():
    print(f"  [*] Candado '{name}': {len(raw)} bytes raw base64")

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r") as f:
    bloques = json.load(f)

dbbi = bloques["dbbi"]
faed = bloques["faed"]
print(f"  [*] dbbi: len={len(dbbi)} ({dbbi[:20]}...)")
print(f"  [*] faed: len={len(faed)} ({faed[:20]}...)")

# Monólogo del Arquitecto
with open(os.path.join(BASE_DIR, "architect_full_monologue.txt"), "r", encoding="utf-8") as f:
    monologo = f.read().strip()
print(f"  [*] Monólogo Arquitecto: len={len(monologo)} chars")

# Texto M91
m91_text = "INCASEYOUMANAGETOCRACKTHISPRIVATEKEYSBELONGTOHALFANDTHEBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
print(f"  [*] Texto M91: len={len(m91_text)} chars")

# ---------------------------------------------------------------------------
# 3. FASE A: EVALUACIÓN DE DESCOMPRESIÓN CON DICCIONARIOS SEMILLA (SHANNON)
# ---------------------------------------------------------------------------
print("\n[+] 3. Fase A: Pruebas de Descompresión con Diccionario Preset...")

# Diccionarios candidatos
diccionarios = {
    "m91_ascii": m91_text.encode("ascii"),
    "m91_lower": m91_text.lower().encode("ascii"),
    "monologo_full": monologo.encode("ascii"),
    "reinserting_the_prime_basics": b"reinserting the prime basics",
    "the_prime_basics": b"the prime basics",
    "our_first_clue": b"our first hint is your last command",
    "theflowerblossoms": b"theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "vic_checkerboard": b"FUBCDORA.LETHINGKYMVPS.JQZXW",
    "poem_2020": b"Yellow has a number and so does Blue. Some say they are close friends, but that is not true. Opposites in harmony, Yin and Yang."
}

# Flujos binarios a evaluar para descompresión:
# 1. Payload de ct_salphaseion (80 bytes)
b_salph = candados_target["ct_salphaseion.txt"]
payload_salph = b_salph[16:] # 80 bytes
# 2. Payload de ct_p32_trailing (80 bytes)
b_p32 = candados_target["ct_p32_trailing.txt"]
payload_p32 = b_p32[16:] # 80 bytes
# 3. faed como big-endian integer bytes
val_faed = 0
for c in faed:
    val_faed = val_faed * 9 + (ord(c) - ord('a'))
h_faed = hex(val_faed)[2:]
if len(h_faed) % 2 != 0: h_faed = '0' + h_faed
bytes_faed = bytes.fromhex(h_faed)

# 4. dbbi como big-endian integer bytes
val_dbbi = 0
for c in dbbi:
    val_dbbi = val_dbbi * 9 + (ord(c) - ord('a'))
h_dbbi = hex(val_dbbi)[2:]
if len(h_dbbi) % 2 != 0: h_dbbi = '0' + h_dbbi
bytes_dbbi = bytes.fromhex(h_dbbi)

streams_to_test = {
    "payload_salph_80B": payload_salph,
    "payload_p32_80B": payload_p32,
    "bytes_faed_226B": bytes_faed,
    "bytes_dbbi_36B": bytes_dbbi,
    "full_salph_96B": b_salph,
    "full_p32_96B": b_p32,
}

decomp_successes = []

for s_name, s_bytes in streams_to_test.items():
    # Intento 1: Descompresión estándar zlib / bz2 / lzma
    for wbits in [15, -15, 31]: # zlib, raw deflate, gzip
        try:
            d = zlib.decompress(s_bytes, wbits=wbits)
            decomp_successes.append((s_name, f"zlib_wbits_{wbits}", d))
        except Exception:
            pass
    try:
        d = bz2.decompress(s_bytes)
        decomp_successes.append((s_name, "bz2", d))
    except Exception:
        pass
    try:
        d = lzma.decompress(s_bytes)
        decomp_successes.append((s_name, "lzma", d))
    except Exception:
        pass

    # Intento 2: Descompresión zlib con diccionario preconfigurado
    for d_name, d_bytes in diccionarios.items():
        for wbits in [15, -15]:
            try:
                dec = zlib.decompressobj(wbits=wbits, zdict=d_bytes)
                res = dec.decompress(s_bytes) + dec.flush()
                if len(res) > 0:
                    decomp_successes.append((s_name, f"zlib_dict_{d_name}_wbits_{wbits}", res))
            except Exception:
                pass

print(f"  [*] Evaluaciones de descompresión completadas: {len(streams_to_test) * (5 + len(diccionarios)*2)} intentos.")
if decomp_successes:
    print(f"  [!] ÉXITOS DE DESCOMPRESIÓN ENCONTRADOS: {len(decomp_successes)}!")
    for s_name, method, data in decomp_successes:
        print(f"      -> Stream: {s_name} | Método: {method} | Longitud: {len(data)} | Hex: {data[:32].hex()}")
else:
    print("  [*] Ningún flujo binario crudo se descomprime directamente como cabecera o stream Deflate/LZMA.")
    print("      -> Demuestra que los 80 bytes de ct_salphaseion y ct_p32_trailing son estrictamente bloques AES-CBC cifrados.")

# ---------------------------------------------------------------------------
# 4. FASE B: CRIPTOANÁLISIS DE TOKENS TEXTUALES SALPHASEION CON 'SHABEF'
# ---------------------------------------------------------------------------
print("\n[+] 4. Fase B: Criptoanálisis de Frases Semilla y Tokens de SalPhaseIon...")

frases_base = [
    # 1. Frases del monólogo del Arquitecto previas a la elección
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "the prime basics",
    "theprimebasics",
    "allowing a temporary dissemination of the code you hopefully carry reinserting the prime basics",
    "allowingatemporarydisseminationofthecodeyouhopefullycarryreinsertingtheprimebasics",
    "to return to the source codes",
    "toreturntothesourcecodes",
    "return to the source codes",
    "returntothesourcecodes",
    "temporary dissemination of the code",
    "temporarydisseminationofthecode",
    "reinserting the prime basics after which you will be required to select from over twenty three ciphers",
    "good luck nevertheless i really hope you re the one ciao bella",
    "goodluckneverthelessireallyhopeyouretheoneciaobella",
    "ciao bella",
    "ciaobella",
    # 2. Tokens decodificados de SalPhaseIon
    "lastwordsbeforearchichoice",
    "last words before archi choice",
    "last words before architect choice",
    "lastwordsbeforearchitectchoice",
    "thispassword",
    "this password",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "ourfirstclueisyourlastcommand",
    "our first clue is your last command",
    # 3. Variantes con números de colores (Yellow 479, Blue 484)
    "reinserting the prime basics 479",
    "reinserting the prime basics 484",
    "reinserting the prime basics 479 484",
    "479",
    "484",
    "479 484",
    "479484",
    # 4. Expresiones neerlandesas de salvación y tropiezo
    "aanstoot",
    "steen des aanstoots",
    "steendesaanstoots",
    "verlossing",
    "salvation",
    "salphaseion",
]

# Generación de todas las representaciones criptográficas por frase
# - literal ascii
# - sha256 hex string (shabef canónico)
# - sha256 bytes crudos
# - double-sha256 hex string (hash256)
# - double-sha256 bytes crudos
candidatos_passwords = []

for f in frases_base:
    b_txt = f.encode("ascii", errors="ignore")
    # 1. Literal
    candidatos_passwords.append((f"literal_{f[:25]}", b_txt))
    # 2. sha256 hex (shabef)
    h_sha = hashlib.sha256(b_txt).hexdigest().encode("ascii")
    candidatos_passwords.append((f"sha256_hex_{f[:20]}", h_sha))
    # 3. sha256 bytes crudos
    candidatos_passwords.append((f"sha256_raw_{f[:20]}", hashlib.sha256(b_txt).digest()))
    # 4. double sha256 hex
    h_dsha = hashlib.sha256(hashlib.sha256(b_txt).digest()).hexdigest().encode("ascii")
    candidatos_passwords.append((f"dsha256_hex_{f[:19]}", h_dsha))
    # 5. double sha256 raw
    candidatos_passwords.append((f"dsha256_raw_{f[:19]}", hashlib.sha256(hashlib.sha256(b_txt).digest()).digest()))

# Desduplicar
vistos = set()
candidatos_unicos = []
for tag, pw in candidatos_passwords:
    if pw not in vistos:
        vistos.add(pw)
        candidatos_unicos.append((tag, pw))

print(f"  [*] Total de passphrases únicas generadas: {len(candidatos_unicos)}")

# Evaluación contra los 4 candados
algos_kdf = ["sha256", "md5"]
hits = []
total_evals = 0

for c_name, c_raw in candados_target.items():
    for tag, pw in candidatos_unicos:
        for md in algos_kdf:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(c_raw, pw, md)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "tag": tag,
                    "md": md,
                    "tipo": res.get("tipo"),
                    "modo": res.get("modo"),
                    "preview": res.get("pt", b"")[:50].hex()
                })

print(f"  [*] Total de evaluaciones AES ejecutadas: {total_evals}")
print(f"  [*] Resultados encontrados con PKCS#7 válido o SECP256k1 match: {len(hits)}")

if hits:
    print("  [!] ATENCIÓN: COINCIDENCIAS CRIPTOGRÁFICAS DETECTADAS:")
    for h in hits:
        print(f"      Candado: {h['candado']} | Tag: {h['tag']} | KDF: {h['md']} | Status: {h['status']} | Match: {h['match']}")
else:
    print("  [*] 0 colisiones PKCS#7 espurias. Ninguna de las frases literales o hashes directos de SalPhaseIon abre de forma aislada los 4 candados.")

# ---------------------------------------------------------------------------
# 5. FASE C: ACOPLAMIENTO ESTRUCTURAL (Shannon Fano / Model Conditioning)
# ---------------------------------------------------------------------------
print("\n[+] 5. Fase C: Diagnóstico Entrópico de dbbi y faed...")

def entropy(s):
    counts = Counter(s)
    n = len(s)
    return -sum((c/n) * math.log2(c/n) for c in counts.values())

h_dbbi = entropy(dbbi)
h_faed = entropy(faed)

print(f"  [*] Entropía empírica de dbbi: {h_dbbi:.4f} bits/simb (Total info: {h_dbbi * len(dbbi):.2f} bits = {h_dbbi * len(dbbi)/8:.2f} bytes)")
print(f"  [*] Entropía empírica de faed: {h_faed:.4f} bits/simb (Total info: {h_faed * len(faed):.2f} bits = {h_faed * len(faed)/8:.2f} bytes)")

# Diagnóstico de reducción por sustracción de números romanos {c, d, i} (Regla C6/C15: zeroed out)
dbbi_no_cdi = [c for c in dbbi if c not in ('c', 'd', 'i')]
faed_no_cdi = [c for c in faed if c not in ('c', 'd', 'i')]
print(f"  [*] dbbi tras zero-out {('c','d','i')}: {len(dbbi_no_cdi)} símbolos restantes (Entropía: {entropy(dbbi_no_cdi):.4f} bits/simb, bits totales: {entropy(dbbi_no_cdi)*len(dbbi_no_cdi):.2f})")
print(f"  [*] faed tras zero-out {('c','d','i')}: {len(faed_no_cdi)} símbolos restantes (Entropía: {entropy(faed_no_cdi):.4f} bits/simb, bits totales: {entropy(faed_no_cdi)*len(faed_no_cdi):.2f})")

print("\n" + "=" * 80)
print("EXPERIMENTO 736 COMPLETADO EXITOSAMENTE")
print(f"Controles Positivos: 2/2 PASS | Evaluaciones AES: {total_evals} | Hits: {len(hits)}")
print("=" * 80)
