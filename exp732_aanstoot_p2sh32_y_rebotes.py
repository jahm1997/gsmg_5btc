#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 732: REBOTES NEURONALES COGNITIVOS DE 3ER ORDEN (/strict-compliance)
Inspirado en la conexión neerlandesa (Aanstoot / Steen des aanstoots / Salvación),
el estándar Bitcoin P2SH32 / Hash256 (doble SHA-256), y la simetría interactiva de la terminal.

Evalúa:
1. Neerlandés teológico: aanstoot, steen des aanstoots, verlossing, hoeksteen, etc.
2. Bitcoin Scripting: OP_HASH256, hash256(preimage), P2SH32, ScriptPubKey.
3. Simetría de Terminal: Command + Enter + AnsToo (Línea 1 + Línea 2 de salph_inner).
4. Doble hashing SHA-256 (Hash256 canónico de Bitcoin) en hex y binario crudo.
5. Fusión con los ingredientes deterministas conocidos (yellowblueprimes, matrixsumlist, archichoice).

Controles positivos obligatorios: ct_phase2.txt (causality) y ct_phase32.txt (jacquefresco...).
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

# Controles positivos
print("[*] Verificando Controles Positivos...")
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
print("  [+] Controles Positivos PASS (Fase 2: 648B, Fase 3.2: 2422B).")

# Oráculos auténticos
salt_salph, ct_salph = load_b64_cipher("ct_salphaseion.txt")
salt_p32trail, ct_p32trail = load_b64_cipher("ct_p32_trailing.txt")
salt_cosmic, ct_cosmic = load_b64_cipher("ct_cosmic.txt")

# Desglose de salph_inner en Línea 1 (32B) y Línea 2 (48B)
ct_salph_line1 = ct_salph[:32]
ct_salph_line2 = ct_salph[32:]

targets = [
    ("salph_full", salt_salph, ct_salph),
    ("salph_line1", salt_salph, ct_salph_line1),
    ("salph_line2", salt_salph, ct_salph_line2),
    ("p32_trailing", salt_p32trail, ct_p32trail),
    ("cosmic", salt_cosmic, ct_cosmic),
]

# Construcción del Espacio de Candidatos por Rebote Neuronal
raw_words = set()

# 1. Neerlandés Teológico y Bíblico (Aanstoot / Salvación)
dutch_words = [
    "aanstoot", "steendesaanstoots", "steen des aanstoots", "struikelblok",
    "rotsderergernis", "rots der ergernis", "verlossing", "heil", "redding",
    "wedergeboorte", "genade", "hetgeloof", "geloof", "salvation", "salphaseion",
    "salphation", "salph", "wederhelft", "de wederhelft", "dewederhelft",
    "geestverruimend", "geest verruimend", "tweedekans", "tweede kans",
    "hoeksteen", "de hoeksteen", "dehoeksteen", "keystone", "the keystone", "thekeystone"
]
raw_words.update(dutch_words)

# 2. Bitcoin Scripting, Hash256 y P2SH32
bitcoin_words = [
    "OP_HASH256", "OP_SHA256", "OP_HASH160", "OP_EQUAL", "OP_EQUALVERIFY",
    "OP_CHECKSIG", "hash256", "sha256", "p2sh", "p2sh32", "p2pkh", "redeemscript",
    "scriptpubkey", "collision", "collisionattack", "80bit", "80bits", "256bit",
    "double sha256", "doublesha256", "shabef", "anstoo", "shabefanstoo"
]
raw_words.update(bitcoin_words)

# 3. La Terminal Interactiva: Comandos y Respuestas
first_hints = [
    "theseedisplanted", "the seed is planted", "choice", "the choice is yours",
    "thechoiceisyours", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "hashthetext", "hash the text", "ourfirsthintisyourlastcommand",
    "our first hint is your last command", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
]
answers = [
    "ans", "anstoo", "ans too", "ans2", "ans 2", "secondanswer", "second answer",
    "ciaobellao", "ciao bella o", "theproblemischoice", "the problem is choice",
    "theone", "the one", "matrixsumlist", "enter", "thispassword",
    "halfandbetterhalf", "half and better half"
]
raw_words.update(first_hints)
raw_words.update(answers)

# Combinaciones de comando + enter + ans
enters = ["", " ", "\n", "\r\n", "enter", "ENTER"]
for fh in first_hints[:6]:
    for ans in answers[:8]:
        for ent in enters:
            combo = f"{fh}{ent}{ans}"
            raw_words.add(combo)
            combo_rev = f"{ans}{ent}{fh}"
            raw_words.add(combo_rev)

# Combinaciones de 3 ingredientes pre-YinYang fusionadas con Aanstoot / AnsToo
yb_cands = ["111101110011110110010010", "f73d92", "16203154", "51923711131723", "11110", "101010", "42"]
ms_cands = ["6108766549978798108108736759668", "6509", "matrixsumlist"]
ac_cands = ["ciaobellao", "theone", "theproblemischoice", "lastwordsbeforearchichoice"]
du_anchors = ["aanstoot", "steendesaanstoots", "anstoo", "ans2", "salvation"]

for yb in yb_cands[:4]:
    for ms in ms_cands[:2]:
        for ac in ac_cands[:2]:
            for du in du_anchors:
                for sep in ["", " "]:
                    raw_words.add(f"{yb}{sep}{ms}{sep}{ac}{sep}{du}")
                    raw_words.add(f"{du}{sep}{yb}{sep}{ms}{sep}{ac}")

print(f"[*] Total de cadenas semilla generadas: {len(raw_words)}")

# Generar variantes de transformación criptográfica (plano, upper, sha256_hex, double_sha256_hex, raw_sha, raw_dsha)
passwords_to_test = set()

for w in raw_words:
    b_utf8 = w.encode("utf-8", errors="ignore")
    # 1. Plano
    passwords_to_test.add(b_utf8)
    passwords_to_test.add(w.upper().encode("utf-8", errors="ignore"))
    # 2. SHA-256 Hex (minúsculas y mayúsculas)
    h_sha = hashlib.sha256(b_utf8).hexdigest()
    passwords_to_test.add(h_sha.lower().encode("ascii"))
    passwords_to_test.add(h_sha.upper().encode("ascii"))
    # 3. SHA-256 Binario Crudo (32 bytes)
    h_sha_raw = hashlib.sha256(b_utf8).digest()
    passwords_to_test.add(h_sha_raw)
    # 4. Doble SHA-256 (Hash256 de Bitcoin) Hex
    h_dsha = hashlib.sha256(h_sha_raw).hexdigest()
    passwords_to_test.add(h_dsha.lower().encode("ascii"))
    passwords_to_test.add(h_dsha.upper().encode("ascii"))
    # 5. Doble SHA-256 Binario Crudo
    passwords_to_test.add(hashlib.sha256(h_sha_raw).digest())
    # 6. Doble SHA-256 desde string hex: sha256(sha256_hex)
    h_from_hex = hashlib.sha256(h_sha.encode("ascii")).hexdigest()
    passwords_to_test.add(h_from_hex.lower().encode("ascii"))

print(f"[*] Total de contraseñas derivadas únicas a evaluar: {len(passwords_to_test)}")

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")
hits = 0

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
                        hits += 1
                        t_hits += 1
            except Exception:
                pass
    print(f"    -> Oráculo {tname}: {t_hits} hits reales.")

print(f"\n=======================================================")
print(f"FIN EXP 732. Hits totales confirmados: {hits}")
print(f"=======================================================")
