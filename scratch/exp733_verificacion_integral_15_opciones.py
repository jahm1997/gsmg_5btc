#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 733: VERIFICACIÓN INTEGRAL DE LAS 15 OPCIONES ESTRATÉGICAS (/strict-compliance)
Protocolo de Razonamiento Profundo por Rebote Neuronal de 3er Orden.

Árbol de Evaluación:
1. Neerlandés Teológico (Aanstoot, Steen des aanstoots, Sion, Hoeksteen).
2. La Piedra Angular bíblica y masónica (De Hoeksteen, The Cornerstone, Keystone).
3. Selector Bilingüe Ans Too <-> Aanstoot <-> Ans to 0.
4. Psicodelia y Espiritualidad Holandesa (#66976: Geestverruimend, Wederhelft).
5. Simetría de Dos Pasos de Terminal (Comando -> ENTER -> Respuesta) en Línea 1 y Línea 2.
6. Hash256 Canónico de Bitcoin (Doble SHA-256 en Cascada) en Hex y Binario.
7. Hash #225 Oficial de SoWut (22/04/2019) y Variantes.
8. Comandos de Consola OpenSSL Reales de Fases 1 a 3.2.
9. Cifrado VIC de faed (436 tokens) bajo tableros canónicos M91.
10. Cola de 32 caracteres de faed (4.6 sigma: ibibbib, dcba, 4321).
11. Triángulo Superior T13=91 de dbbi y las 12 celdas de color Génesis.
12. Firma 1-888-666-91 en posiciones primas pi(91)=24.
13. Desbloqueo Directo de YinYang desde salph_inner (#39237).
14. Clave Maestra de Pareja (Half and Better Half / De Wederhelft).
15. Ensayo 'The Unity of Opposites' del libro Cosmic Duality (pág. 10).

Controles Positivos Obligatorios:
- ct_phase2.txt ("causality") -> 648B ASCII (100% PASS)
- ct_phase32.txt ("jacquefresco...") -> 2422B ASCII (100% PASS)
"""

import base64
import hashlib
import os
import sys
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    h_cls = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(out) < key_len + iv_len:
        if prev:
            prev = h_cls(prev + password + salt).digest()
        else:
            prev = h_cls(password + salt).digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

def load_b64_cipher(rel_path):
    p = os.path.join(BASE_DIR, rel_path)
    with open(p, "rb") as f:
        raw = base64.b64decode(b"".join(f.read().split()))
    return raw[8:16], raw[16:]

# ==============================================================================
# FASE 0: VERIFICACIÓN ESTRICTA DE CONTROLES POSITIVOS
# ==============================================================================
print("[*] Paso 0: Verificando Controles Positivos (/strict-compliance)...")
salt_p2, ct_p2 = load_b64_cipher("ct_phase2.txt")
k2, iv2 = evp_bytes(hashlib.sha256(b"causality").hexdigest().encode("ascii"), salt_p2, "sha256")
pt2 = AES.new(k2, AES.MODE_CBC, iv2).decrypt(ct_p2)
pad2 = pt2[-1]
pt2_unp = pt2[:-pad2] if 1 <= pad2 <= 16 and pt2[-pad2:] == bytes([pad2]) * pad2 else b""
assert len(pt2_unp) == 648, f"Control positivo Fase 2 falló: len={len(pt2_unp)}"

salt_p32, ct_p32 = load_b64_cipher("ct_phase32.txt")
pw32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
k32, iv32 = evp_bytes(pw32, salt_p32, "sha256")
pt32 = AES.new(k32, AES.MODE_CBC, iv32).decrypt(ct_p32)
pad32 = pt32[-1]
pt32_unp = pt32[:-pad32] if 1 <= pad32 <= 16 and pt32[-pad32:] == bytes([pad32]) * pad32 else b""
assert len(pt32_unp) == 2422, f"Control positivo Fase 3.2 falló: len={len(pt32_unp)}"
print("  [+] Controles Positivos PASS 2/2 (Fase 2: 648B, Fase 3.2: 2422B).")

# ==============================================================================
# FASE 1: CARGA DE ORÁCULOS AUTÉNTICOS DEL AUTOR
# ==============================================================================
salt_salph, ct_salph = load_b64_cipher("ct_salphaseion.txt")
salt_p32trail, ct_p32trail = load_b64_cipher("ct_p32_trailing.txt")
salt_cosmic, ct_cosmic = load_b64_cipher("ct_cosmic.txt")

# Partición exacta de salph_inner (32B Línea 1, 48B Línea 2)
ct_salph_line1 = ct_salph[:32]
ct_salph_line2 = ct_salph[32:]

targets = [
    ("salph_full", salt_salph, ct_salph),
    ("salph_line1", salt_salph, ct_salph_line1),
    ("salph_line2", salt_salph, ct_salph_line2),
    ("p32_trailing", salt_p32trail, ct_p32trail),
    ("cosmic", salt_cosmic, ct_cosmic),
]

# ==============================================================================
# FASE 2: CONSTRUCCIÓN SISTEMÁTICA DE LAS 15 OPCIONES ESTRATÉGICAS
# ==============================================================================
raw_seeds = set()

# --- CUADRANTE I: LA VÍA NEERLANDESA Y LA PIEDRA DE SION ---
# Opción 1: Steen des aanstoots / Aanstoot / Rots der ergernis (Romanos 9:33)
raw_seeds.update([
    "aanstoot", "steendesaanstoots", "steen des aanstoots", "steen_des_aanstoots",
    "rotsderergernis", "rots der ergernis", "struikelblok", "salvation",
    "salvationofzion", "salvation of zion", "zion", "sion", "in sion", "insion",
    "steendesaanstootsinsion", "steen des aanstoots in sion"
])

# Opción 2: De Hoeksteen / The Cornerstone (Salmo 118:22 / Hechos 4:11)
raw_seeds.update([
    "hoeksteen", "dehoeksteen", "de hoeksteen", "cornerstone", "thecornerstone",
    "the cornerstone", "keystone", "thekeystone", "the keystone", "keymaker",
    "hoofd des hoeks", "hoofddeshoeks", "head of the corner", "uiterstehoeksteen"
])

# Opción 3: El Doble Sentido Fonético Ans Too <-> Aanstoot
raw_seeds.update([
    "anstoo", "ans too", "ans_too", "ans2", "ans 2", "secondanswer", "second answer",
    "answertoo", "answer too", "answer2", "answer 2",
    "ansto0", "ans to 0", "ansto_0", "ans to o", "ansto o"
])

# Opción 4: Conceptos Holandeses de Jrk (#66976)
raw_seeds.update([
    "geestverruimend", "geest verruimend", "geestverruiming",
    "wederhelft", "de wederhelft", "dewederhelft", "mijnwederhelft",
    "wedergeboorte", "verlossing", "tweedekans", "tweede kans", "bevrijding"
])

# --- CUADRANTE II: TERMINAL INTERACTIVA Y BITCOIN HASH256 ---
# Opción 5: Simetría de Dos Pasos (Comando -> ENTER -> Respuesta)
commands_p0 = [
    "theseedisplanted", "the seed is planted", "choice", "the choice is yours",
    "thechoiceisyours", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "hashthetext", "hash the text", "ourfirsthintisyourlastcommand",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
]
answers_p0 = [
    "matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword",
    "ciaobellao", "theproblemischoice", "theone", "yinyang", "aanstoot",
    "steendesaanstoots", "hoeksteen"
]

enters = ["", " ", "\n", "\r\n", "enter", "ENTER"]
for cmd in commands_p0[:6]:
    for ans in answers_p0[:6]:
        for ent in enters:
            raw_seeds.add(f"{cmd}{ent}{ans}")
            raw_seeds.add(f"{ans}{ent}{cmd}")

# Opción 6 & 7: Hash256 Canónico de Bitcoin (Doble SHA-256) y Hash #225
raw_seeds.update([
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "OP_HASH256", "OP_SHA256", "OP_HASH160", "p2sh32", "hash256", "shabef",
    "shabef our first hint is your last command", "shabefourfirsthintisyourlastcommand",
    "shabef anstoo", "shabefanstoo"
])

# Opción 8: Comandos de Terminal de Fase 3.2
raw_seeds.update([
    "openssl enc -aes-256-cbc -d -a",
    "openssl enc -aes-256-cbc -d -a -in ct_phase32.txt",
    "openssl enc -aes-256-cbc -d -a -in ct_salphaseion.txt",
    "echo -n GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe | sha256sum",
    "echo -n GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe | sha256sum | awk '{print $1}'"
])

# --- CUADRANTE III: ESTRUCTURA VIC DE FAED, COLA 32 Y TRIÁNGULO T13=91 ---
# Opción 9: Tablero VIC de M91 y Palabras Clave
raw_seeds.update([
    "FUBCDORACLETHINGKYMVPS", "fubcdoraclethingkymvps",
    "FUBCDORA.LETHINGKYMVPS.JQZXW", "fubcdora.lethingkymvps.jqzxw",
    "INCASEYOUMANAGETOCRACKTHIS", "incaseyoumanagetocrackthis",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF", "theprivatekeysbelongtohalfandbetterhalf",
    "ANDTHEYALSONEEDFUNDSTOLIVE", "andtheyalsoneedfundstolive"
])

# Opción 10: Cola de 32 chars de faed (4.6 sigma) y cuenta regresiva
raw_seeds.update([
    "bccahhbiibibbibdcbahaidhfahiihic", "ibibbib", "dcba", "4321", "dcba4321",
    "ibibbibdcba", "546", "6x91"
])

# Opción 11 & 12: Triángulo T13=91 de dbbi y Firma 1-888-666-91
raw_seeds.update([
    "ahhhfffia", "188866691", "1-888-666-91",
    "gebcgc", "bbiehf", "geegfb", "behbci", # Colores de dbbi
    "111101110011110110010010", "f73d92", "16203154", "11110", "101010", "42"
])

# --- CUADRANTE IV: DESBLOQUEO DE YINYANG (#39237), HALF/BETTER HALF Y COSMIC DUALITY PÁG. 10 ---
# Opción 13: Recetas de 3 ingredientes pre-YinYang
yb_list = ["111101110011110110010010", "f73d92", "16203154", "11110", "101010", "42"]
ms_list = ["6108766549978798108108736759668", "6509", "matrixsumlist"]
ac_list = ["ciaobellao", "theone", "theproblemischoice", "lastwordsbeforearchichoice"]

for yb in yb_list[:3]:
    for ms in ms_list[:2]:
        for ac in ac_list[:2]:
            for sep in ["", " "]:
                raw_seeds.add(f"{yb}{sep}{ms}{sep}{ac}")
                raw_seeds.add(f"{ac}{sep}{ms}{sep}{yb}")

# Opción 14: Half and Better Half
raw_seeds.update([
    "half", "betterhalf", "better half", "halfandbetterhalf", "half and better half",
    "half_and_better_half", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
])

# Opción 15: The Unity of Opposites (Libro Cosmic Duality, pág. 10)
raw_seeds.update([
    "the unity of opposites", "theunityofopposites", "The Unity of Opposites",
    "forces combine and intertwine", "forcescombineandintertwine",
    "light confronts darkness", "lightconfrontsdarkness",
    "genders commingle", "genderscommingle",
    "death dances with life", "deathdanceswithlife",
    "dualities as old as time", "the battle of the sexes",
    "the primal division", "the shadow side", "dance of the opposites",
    "in the beginning god created the heaven and the earth",
    "light reveals darkness", "morning ends the night"
])

print(f"[*] Total de semillas únicas generadas para las 15 opciones: {len(raw_seeds)}")

# ==============================================================================
# FASE 3: DERIVACIONES CRIPTOGRÁFICAS EXHAUSTIVAS
# ==============================================================================
passwords_to_test = set()

for s in raw_seeds:
    b_utf8 = s.encode("utf-8", errors="ignore")
    # 1. Plano UTF-8
    passwords_to_test.add(b_utf8)
    passwords_to_test.add(s.upper().encode("utf-8", errors="ignore"))
    # 2. SHA-256 Hex (minúsculas y mayúsculas)
    h_sha = hashlib.sha256(b_utf8).hexdigest()
    passwords_to_test.add(h_sha.lower().encode("ascii"))
    passwords_to_test.add(h_sha.upper().encode("ascii"))
    # 3. SHA-256 Raw (32 bytes)
    h_raw = hashlib.sha256(b_utf8).digest()
    passwords_to_test.add(h_raw)
    # 4. Doble SHA-256 (Hash256 canónico de Bitcoin) Hex
    h_dsha = hashlib.sha256(h_raw).hexdigest()
    passwords_to_test.add(h_dsha.lower().encode("ascii"))
    passwords_to_test.add(h_dsha.upper().encode("ascii"))
    # 5. Doble SHA-256 Raw (32 bytes)
    passwords_to_test.add(hashlib.sha256(h_raw).digest())
    # 6. sha256(sha256_hex)
    h_from_hex = hashlib.sha256(h_sha.encode("ascii")).hexdigest()
    passwords_to_test.add(h_from_hex.lower().encode("ascii"))

print(f"[*] Total de contraseñas derivadas únicas a evaluar: {len(passwords_to_test)}")

# ==============================================================================
# FASE 4: EVALUACIÓN SISTEMÁTICA CON ORÁCULO DETERMINISTA
# ==============================================================================
B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")
hits_total = 0

for tname, salt, ct in targets:
    print(f"[*] Evaluando oráculo: {tname} (CT len = {len(ct)} B)...")
    t_hits = 0
    for pw in passwords_to_test:
        for md in ("sha256", "md5"):
            try:
                k, iv = evp_bytes(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unp = pt[:-pad]
                    pr = sum(1 for c in unp if 32 <= c <= 126 or c in (9, 10, 13)) / max(1, len(unp))
                    
                    is_wif = False
                    if len(unp) >= 51 and unp[0:1] in (b"5", b"K", b"L"):
                        if all(c in B58_CHARS for c in unp[:51]):
                            is_wif = True
                            
                    if pr >= 0.70 or is_wif:
                        print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! 🎉🎉🎉")
                        print(f"Password ({len(pw)}B): {pw[:80]}")
                        print(f"Ratio imprimible: {pr:.2f} | Es WIF: {is_wif}")
                        print(f"Texto ({len(unp)}B): {unp[:120]}")
                        hits_total += 1
                        t_hits += 1
            except Exception:
                pass
    print(f"    -> Oráculo {tname}: {t_hits} hits reales.")

print(f"\n=======================================================")
print(f"FIN EXP 733. Hits totales confirmados: {hits_total}")
print(f"=======================================================")
