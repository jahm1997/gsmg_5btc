#!/usr/bin/env python3
"""
Exp 755: Satoshi's August 25, 2010 Commit 4bd188c4 ("misc changes"), CVE-2010-5137,
MAX_SCRIPT_ELEMENT_SIZE (520 vs faed=570 -> 50 BTC), and BIP-347 (OP_CAT Revival).

Context:
- The user highlighted:
  1. "volver al codigo base y pasar bits a 0... donde el autor fue colaborador... este op__0 o 0x00 tiene un secreto"
  2. Complete list of disabled opcodes by Satoshi: OP_CAT, OP_SUBSTR, OP_LEFT, OP_RIGHT, OP_INVERT, OP_AND, OP_OR, OP_XOR, OP_2MUL, OP_2DIV, OP_MUL, OP_DIV, OP_MOD, OP_LSHIFT, OP_RSHIFT.
  3. Key data on OP_CAT: BIP-347 debate to reactivate it safely.
- Exact Historical Commit:
  - Commit Hash: 4bd188c4383d6e614e18f79dc337fbabe8464c82
  - Date: August 25, 2010
  - Commit Msg: "misc changes"
  - Vulnerability: CVE-2010-5137 (OP_LSHIFT / OP_CAT + OP_DUP exponential stack blowup)
  - Limit introduced: MAX_SCRIPT_ELEMENT_SIZE = 520 bytes.
  - Soup token faed length: 570 bytes -> 570 - 520 = 50 (exact Bitcoin Genesis block reward!).

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Targets: ct_salphaseion.txt (80B), ct_p32_trailing.txt (80B), ct_cosmic.txt (1328B).
- Evaluates EVP (sha256, md5) and PBKDF2 (10000 iterations).
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 755: COMMIT SATOSHI 4bd188c4 ('misc changes'), CVE-2010-5137 Y BIP-347")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

# Control P2: sha256("causality").hexdigest()
pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT" and len(res_p2["pt"]) == 648, "FALLO CONTROL P2"
print(f"  [CONTROL P2 PASS] Len: {len(res_p2['pt'])}B | Tipo: {res_p2['tipo']}")

# Control P32: sha256("jacquefresco...").hexdigest()
pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, "FALLO CONTROL P32"
print(f"  [CONTROL P32 PASS] Len: {len(res_p32['pt'])}B | Tipo: {res_p32['tipo']}")
print("[+] CONTROLES POSITIVOS: 2/2 PASS 100% OK.")

# ---------------------------------------------------------------------------
# 2. GENERACIÓN DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Ensamblando Candidatos del Commit Satoshi 2010 y Desactivación de Opcodes...")

candidatos_set = set()

def agregar(b_val):
    if not b_val:
        return
    candidatos_set.add(b_val)
    try:
        candidatos_set.add(b_val.hex().encode("ascii"))
    except:
        pass
    try:
        s = b_val.decode("ascii")
        if s.isprintable() and len(s) > 0:
            candidatos_set.add(s.encode("ascii"))
            candidatos_set.add(s.lower().encode("ascii"))
            candidatos_set.add(s.upper().encode("ascii"))
    except:
        pass

# 1. Elementos del commit 4bd188c4
commit_hash = b"4bd188c4383d6e614e18f79dc337fbabe8464c82"
commit_hash_short = b"4bd188c4"
commit_bytes = bytes.fromhex("4bd188c4383d6e614e18f79dc337fbabe8464c82")
msg_misc = b"misc changes"
msg_misc_clean = b"miscchanges"
cve_id = b"CVE-2010-5137"
cve_clean = b"cve20105137"
cve_num = b"2010-5137"
date_commit = b"2010-08-25"
date_commit_clean = b"20100825"
date_commit_text = b"August 25, 2010"

for elem in [commit_hash, commit_hash_short, commit_bytes, msg_misc, msg_misc_clean, cve_id, cve_clean, cve_num, date_commit, date_commit_clean, date_commit_text]:
    agregar(elem)
    agregar(hashlib.sha256(elem).digest())
    agregar(hashlib.sha256(elem).hexdigest().encode("ascii"))
    agregar(hashlib.sha256(hashlib.sha256(elem).digest()).digest())

# 2. BIP-347 y OP_CAT
bip_terms = [
    b"BIP-347", b"bip-347", b"BIP347", b"bip347",
    b"OP_CAT", b"op_cat", b"OPCAT", b"opcat",
    b"OP_SUCCESS126", b"op_success126", b"0x7e", b"126",
    b"MAX_SCRIPT_ELEMENT_SIZE", b"520", b"520 bytes",
    b"570", b"50", b"50 BTC", b"5000000000"
]
for bt in bip_terms:
    agregar(bt)
    agregar(hashlib.sha256(bt).digest())
    agregar(hashlib.sha256(bt).hexdigest().encode("ascii"))

# 3. Intersección con la Sopa SalPhaseIon (thispassword, hint, anstoo, salvation)
thispassword = b"thispassword"
salvation = b"salvation"
anstoo = b"anstoo"
hint_raw = b"ourfirsthintisyourlastcommand"
ybp = b"479484"

soup_anchors = [
    thispassword,
    hint_raw,
    b"fourfirsthintisyourlastcommand",
    anstoo,
    b"enter",
    salvation,
    b"yinyang",
    ybp,
    b"matrixsumlist",
    b"6108766549978798108108736759668",
    b"reinserting the prime basics",
    b"reinsertingtheprimebasics",
    b"ciaobellao",
    b"Alistair Darling",
    b"alistair darling"
]

for sa in soup_anchors:
    # Concatenaciones con commit y OP_CAT
    agregar(commit_hash + b" " + sa)
    agregar(commit_hash + sa)
    agregar(sa + b" " + commit_hash)
    agregar(sa + commit_hash)
    agregar(msg_misc + b" " + sa)
    agregar(sa + b" " + msg_misc)
    agregar(cve_id + b" " + sa)
    agregar(sa + b" " + cve_id)
    agregar(b"OP_CAT " + sa)
    agregar(sa + b" OP_CAT")
    agregar(b"BIP-347 " + sa)
    agregar(sa + b" BIP-347")

# 4. Los 15 opcodes desactivados concatenados o en array
opcodes_list = b"OP_CAT OP_SUBSTR OP_LEFT OP_RIGHT OP_INVERT OP_AND OP_OR OP_XOR OP_2MUL OP_2DIV OP_MUL OP_DIV OP_MOD OP_LSHIFT OP_RSHIFT"
opcodes_clean = b"OP_CATOP_SUBSTROP_LEFTOP_RIGHTOP_INVERTOP_ANDOP_OROP_XOROP_2MULOP_2DIVOP_MULOP_DIVOP_MODOP_LSHIFTOP_RSHIFT"
opcodes_hex = bytes([0x7e, 0x7f, 0x80, 0x81, 0x83, 0x84, 0x85, 0x86, 0x8d, 0x8e, 0x95, 0x96, 0x97, 0x98, 0x99])

agregar(opcodes_list)
agregar(opcodes_clean)
agregar(opcodes_hex)
agregar(hashlib.sha256(opcodes_list).digest())
agregar(hashlib.sha256(opcodes_clean).digest())
agregar(hashlib.sha256(opcodes_hex).digest())

# 5. La diferencia 570 - 520 = 50 aplicada a la sopa:
# ¿Los primeros 520 caracteres de faed? ¿Los últimos 50 caracteres de faed?
with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r") as f:
    raw_soup = f.read().strip()

# faed está entre matrixsumlist y 'z'
faed_start = raw_soup.find("faed")
z_pos = raw_soup.find("z", faed_start)
faed_str = raw_soup[faed_start:z_pos]
faed_bytes = faed_str.encode("ascii")

print(f"  [+] faed extraído: len={len(faed_bytes)}")
assert len(faed_bytes) == 570, f"Error longitud faed: {len(faed_bytes)}"

# 520 bytes (límite de Satoshi) y 50 bytes (exceso)
faed_520 = faed_bytes[:520]
faed_50 = faed_bytes[520:]
agregar(faed_520)
agregar(faed_50)
agregar(hashlib.sha256(faed_520).digest())
agregar(hashlib.sha256(faed_520).hexdigest().encode("ascii"))
agregar(hashlib.sha256(faed_50).digest())
agregar(hashlib.sha256(faed_50).hexdigest().encode("ascii"))

# Combinaciones de faed_50 (los 50 caracteres excedentes del límite Satoshi)
for sa in [thispassword, salvation, anstoo, hint_raw, ybp]:
    agregar(faed_50 + sa)
    agregar(sa + faed_50)
    agregar(hashlib.sha256(faed_50 + sa).digest())
    agregar(hashlib.sha256(sa + faed_50).digest())

candidatos_finales = sorted(list(candidatos_set))
print(f"[+] Total de candidatos únicos ensamblados: {len(candidatos_finales)}")

# ---------------------------------------------------------------------------
# 3. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO EVP (sha256 + md5)
# ---------------------------------------------------------------------------
print("\n[+] 3. Ejecutando Barrido Criptográfico EVP (sha256 + md5)...")
hits_evp = []
total_evp = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name}...")
    for pw_b in candidatos_finales:
        for kdf in ["sha256", "md5"]:
            total_evp += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits_evp.append({
                    "candado": c_name,
                    "password": pw_b[:40],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n[EVP HIT] {c_name} | {pw_b[:40]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

print(f"[+] Evaluaciones EVP completadas: {total_evp} | Hits: {len(hits_evp)}")

# ---------------------------------------------------------------------------
# 5. BARRIDO CRIPTOGRÁFICO PBKDF2 (10,000 iteraciones)
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico PBKDF2 (10,000 iteraciones)...")
hits_pbkdf2 = []
total_pbkdf2 = 0

for c_name, ct_bytes in targets:
    salt = ct_bytes[8:16]
    ciphertext = ct_bytes[16:]
    print(f"  -> PBKDF2 sobre {c_name}...")
    for pw_b in candidatos_finales:
        derived = hashlib.pbkdf2_hmac("sha256", pw_b, salt, 10000, 48)
        key = derived[:32]
        iv = derived[32:48]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        total_pbkdf2 += 1
        
        pad_len = pt[-1]
        if 1 <= pad_len <= 16:
            if pt[-pad_len:] == bytes([pad_len]) * pad_len:
                unpadded = pt[:-pad_len]
                racha = gsmg_oracle.racha_imprimible(unpadded)
                if racha >= 16:
                    hits_pbkdf2.append((c_name, pw_b, unpadded, racha))
                    print(f"\n[PBKDF2 HIT] {c_name} | {pw_b[:40]} | Racha: {racha} | Preview: {unpadded[:64]}")

print(f"[+] Evaluaciones PBKDF2 completadas: {total_pbkdf2} | Hits: {len(hits_pbkdf2)}")

# ---------------------------------------------------------------------------
# 6. BALANCE FINAL
# ---------------------------------------------------------------------------
total_operaciones = total_evp + total_pbkdf2
print("\n" + "=" * 80)
print(f"BALANCE FINAL EXPERIMENTO 755:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
