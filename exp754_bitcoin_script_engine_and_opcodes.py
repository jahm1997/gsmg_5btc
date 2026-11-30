#!/usr/bin/env python3
"""
Exp 754: Bitcoin Script Execution Engine Simulation & Satoshi's Disabled Opcodes on the SalPhaseIon Soup.

Hypothesis:
The SalPhaseIon soup tokens and the master directives ("our first hint is your last command",
"shabef", "anstoo", "thispassword", "enter") define a Bitcoin Script execution stream.
In Bitcoin v0.1 (script.cpp), Satoshi implemented:
  - Splice ops: OP_CAT (0x7e), OP_SUBSTR (0x7f), OP_LEFT (0x80), OP_RIGHT (0x81), OP_SIZE (0x82)
  - Bitwise ops: OP_INVERT (0x83), OP_AND (0x84), OP_OR (0x85), OP_XOR (0x86) with MakeSameSize zero-padding
  - Shift ops: OP_LSHIFT (0x98), OP_RSHIFT (0x99)
  - Crypto ops: OP_SHA256 (0xa8), OP_HASH256 (0xaa - double SHA256), OP_HASH160 (0xa9)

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
print("EXPERIMENTO 754: MOTOR DE EJECUCIÓN BITCOIN SCRIPT v0.1 Y OPCODES DESACTIVADOS")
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
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"FALLO CONTROL P32: {res_p32}"
print(f"  [CONTROL P32 PASS] Len: {len(res_p32['pt'])}B | Tipo: {res_p32['tipo']}")
print("[+] CONTROLES POSITIVOS: 2/2 PASS 100% OK.")

# ---------------------------------------------------------------------------
# 2. IMPLEMENTACIÓN FORMAL DEL MOTOR BITCOIN SCRIPT v0.1
# ---------------------------------------------------------------------------
def make_same_size(vch1: bytes, vch2: bytes) -> tuple:
    """Implementa MakeSameSize de script.cpp (líneas 26-32): rellena con 0x00 al final."""
    max_len = max(len(vch1), len(vch2))
    return vch1.ljust(max_len, b"\x00"), vch2.ljust(max_len, b"\x00")

def op_cat(x1: bytes, x2: bytes) -> bytes:
    """OP_CAT: concatena x1 + x2."""
    return x1 + x2

def op_substr(vch: bytes, begin: int, size: int) -> bytes:
    """OP_SUBSTR de script.cpp (líneas 392-409)."""
    if begin < 0 or size < 0:
        return b""
    end = min(len(vch), begin + size)
    begin = min(len(vch), begin)
    return vch[begin:end]

def op_left(vch: bytes, size: int) -> bytes:
    """OP_LEFT de script.cpp (líneas 412-429)."""
    if size < 0:
        return b""
    return vch[:min(len(vch), size)]

def op_right(vch: bytes, size: int) -> bytes:
    """OP_RIGHT de script.cpp (líneas 412-429)."""
    if size < 0:
        return b""
    return vch[-min(len(vch), size):]

def op_invert(vch: bytes) -> bytes:
    """OP_INVERT de script.cpp (líneas 446-455)."""
    return bytes((~b) & 0xFF for b in vch)

def op_and(x1: bytes, x2: bytes) -> bytes:
    """OP_AND de script.cpp (líneas 458-475)."""
    v1, v2 = make_same_size(x1, x2)
    return bytes(a & b for a, b in zip(v1, v2))

def op_or(x1: bytes, x2: bytes) -> bytes:
    """OP_OR de script.cpp (líneas 458-475)."""
    v1, v2 = make_same_size(x1, x2)
    return bytes(a | b for a, b in zip(v1, v2))

def op_xor(x1: bytes, x2: bytes) -> bytes:
    """OP_XOR de script.cpp (líneas 458-475)."""
    v1, v2 = make_same_size(x1, x2)
    return bytes(a ^ b for a, b in zip(v1, v2))

def op_lshift_bytes(vch: bytes, n: int) -> bytes:
    """Desplazamiento a la izquierda a nivel de bytes."""
    int_val = int.from_bytes(vch, byteorder="big")
    shifted = int_val << n
    out_len = (shifted.bit_length() + 7) // 8 or 1
    return shifted.to_bytes(max(len(vch), out_len), byteorder="big")

def op_rshift_bytes(vch: bytes, n: int) -> bytes:
    """Desplazamiento a la derecha a nivel de bytes."""
    int_val = int.from_bytes(vch, byteorder="big")
    shifted = int_val >> n
    out_len = (shifted.bit_length() + 7) // 8 or 1
    return shifted.to_bytes(out_len, byteorder="big")

def op_sha256(vch: bytes) -> bytes:
    return hashlib.sha256(vch).digest()

def op_hash256(vch: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(vch).digest()).digest()

def op_hash160(vch: bytes) -> bytes:
    h = hashlib.sha256(vch).digest()
    r = hashlib.new("ripemd160")
    r.update(h)
    return r.digest()

# ---------------------------------------------------------------------------
# 3. GENERACIÓN EXHAUSTIVA DE CANDIDATOS MEDIANTE EL MOTOR DE SCRIPT
# ---------------------------------------------------------------------------
print("\n[+] 2. Ensamblando Candidatos con el Motor de Script v0.1 y Opcodes Desactivados...")

candidatos_set = set()

def agregar(b_val):
    if not b_val:
        return
    # Directo como bytes
    candidatos_set.add(b_val)
    # Hex string
    try:
        candidatos_set.add(b_val.hex().encode("ascii"))
    except:
        pass
    # String decodificado si es ASCII válido
    try:
        s = b_val.decode("ascii")
        if s.isprintable() and len(s) > 0:
            candidatos_set.add(s.encode("ascii"))
            candidatos_set.add(s.lower().encode("ascii"))
            candidatos_set.add(s.upper().encode("ascii"))
    except:
        pass

# Elementos canónicos de la sopa
cfob_raw = b"cfobfdhgdobdgooiigdocdaoofidh" # 29
thispassword = b"thispassword" # 12
hint_raw = b"ourfirsthintisyourlastcommand" # 29
four_hint = b"fourfirsthintisyourlastcommand" # 30
anstoo = b"anstoo"
enter_str = b"enter"
matrixsumlist = b"matrixsumlist"
matrixsumlist_num = b"6108766549978798108108736759668"
ybp = b"479484"
lastwords = b"reinserting the prime basics"
lastwords_clean = b"reinsertingtheprimebasics"
ciaobellao = b"ciaobellao"
salvation = b"salvation"
flower = b"theflowerblossomsthroughwhatseemstobeaconcretesurface"
causality = b"causality"
jacque = b"jacquefresco-thevenusproject-thebestthatmoneycantbuy-beyondpoliticsandwar"

# Substrings de hint
sub_firsthint = b"ourfirsthint"
sub_lastcommand = b"yourlastcommand"
sub_first = b"firsthint"
sub_last = b"lastcommand"

# Palabras Genesis / British / Satoshi
darling = b"Alistair Darling"
darling_lower = b"alistair darling"
darling_clean = b"alistairdarling"
chancellor = b"Chancellor on brink of second bailout for banks"
chancellor_short = b"Chancellor on brink of second bailout"
nov08_pubkey_hex = b"0x31D18A083F381B4BDE37B649AACF8CD0AFD88C53A3587ECDB7FAF23D449C800AF1CE516199390BFE42991F10E7F5340F2A63449F0B639A7115C667E5D7B051D404"
nov08_pubkey_bytes = bytes.fromhex("31D18A083F381B4BDE37B649AACF8CD0AFD88C53A3587ECDB7FAF23D449C800AF1CE516199390BFE42991F10E7F5340F2A63449F0B639A7115C667E5D7B051D404")
nov08_genesis_hash = bytes.fromhex("000006b15d1327d67e971d1de9116bd60a3a01556c91b6ebaa416ebc0cfaa646")
nov08_merkle = bytes.fromhex("769a5e93fac273fd825da42d39ead975b5d712b2d50953f35a4fdebdec8083e3")
genesis_script_sig_nov08 = b"247422313"

# --- BATERÍA 1: OP_CAT (Concatenación Segura BIP-347) ---
print("  -> Generando combinaciones OP_CAT...")
soup_tokens = [thispassword, hint_raw, four_hint, anstoo, enter_str, ybp, matrixsumlist, matrixsumlist_num, lastwords_clean, ciaobellao, salvation]

for t1 in soup_tokens:
    for t2 in soup_tokens:
        if t1 != t2:
            cat1 = op_cat(t1, t2)
            agregar(cat1)
            agregar(op_sha256(cat1))
            agregar(op_hash256(cat1))
            for sep in [b"", b" ", b"\n", b"\x00"]:
                cat_sep = t1 + sep + t2
                agregar(cat_sep)
                agregar(op_sha256(cat_sep))

# Triple y Cuádruple OP_CAT (Cosmic Duality)
cat_cosmic_1 = op_cat(op_cat(op_cat(ybp, matrixsumlist_num), lastwords_clean), salvation)
agregar(cat_cosmic_1)
agregar(op_sha256(cat_cosmic_1))
agregar(op_hash256(cat_cosmic_1))

cat_cosmic_2 = op_cat(op_cat(op_cat(ybp, matrixsumlist), lastwords_clean), salvation)
agregar(cat_cosmic_2)
agregar(op_sha256(cat_cosmic_2))

cat_cosmic_3 = op_cat(op_cat(op_cat(ybp, matrixsumlist_num), ciaobellao), salvation)
agregar(cat_cosmic_3)
agregar(op_sha256(cat_cosmic_3))

# --- BATERÍA 2: OP_XOR & OP_INVERT (Lógica de Bits con MakeSameSize) ---
print("  -> Generando operaciones OP_XOR, OP_AND, OP_OR, OP_INVERT...")
xor_cfob_hint = op_xor(cfob_raw, hint_raw)
agregar(xor_cfob_hint)
agregar(op_sha256(xor_cfob_hint))
agregar(op_hash256(xor_cfob_hint))

xor_this_ans = op_xor(thispassword, anstoo)
agregar(xor_this_ans)
agregar(op_sha256(xor_this_ans))

xor_this_enter = op_xor(thispassword, enter_str)
agregar(xor_this_enter)
agregar(op_sha256(xor_this_enter))

# XOR entre hashes SHA256 (shabef hint ^ shabef anstoo)
h_hint = op_sha256(hint_raw)
h_ans = op_sha256(anstoo)
h_four = op_sha256(four_hint)
h_this = op_sha256(thispassword)

xor_h_hint_ans = op_xor(h_hint, h_ans)
agregar(xor_h_hint_ans)
agregar(op_sha256(xor_h_hint_ans))

xor_h_four_ans = op_xor(h_four, h_ans)
agregar(xor_h_four_ans)
agregar(op_sha256(xor_h_four_ans))

xor_h_this_hint = op_xor(h_this, h_hint)
agregar(xor_h_this_hint)
agregar(op_sha256(xor_h_this_hint))

# OP_INVERT
inv_cfob = op_invert(cfob_raw)
agregar(inv_cfob)
agregar(op_sha256(inv_cfob))

inv_hint = op_invert(hint_raw)
agregar(inv_hint)
agregar(op_sha256(inv_hint))

inv_xor = op_invert(xor_cfob_hint)
agregar(inv_xor)
agregar(op_sha256(inv_xor))

# --- BATERÍA 3: OP_SUBSTR, OP_LEFT, OP_RIGHT ---
print("  -> Generando cortes OP_SUBSTR, OP_LEFT, OP_RIGHT...")
for size in [4, 8, 12, 16, 20, 24, 28]:
    agregar(op_left(hint_raw, size))
    agregar(op_right(hint_raw, size))
    agregar(op_left(cfob_raw, size))
    agregar(op_right(cfob_raw, size))
    agregar(op_left(xor_cfob_hint, size))
    agregar(op_right(xor_cfob_hint, size))

# Substr específicos por índices de ceros de cfob: [2, 9, 13, 14, 19, 23, 24]
zero_indices = [2, 9, 13, 14, 19, 23, 24]
for idx in zero_indices:
    agregar(op_substr(hint_raw, idx, 7))
    agregar(op_substr(hint_raw, idx, 12))
    agregar(op_substr(cfob_raw, idx, 7))

# --- BATERÍA 4: OP_LSHIFT & OP_RSHIFT ---
print("  -> Generando desplazamientos OP_LSHIFT y OP_RSHIFT...")
for shift in [1, 2, 3, 4, 8]:
    agregar(op_lshift_bytes(cfob_raw[:16], shift))
    agregar(op_rshift_bytes(cfob_raw[:16], shift))
    agregar(op_lshift_bytes(hint_raw[:16], shift))
    agregar(op_rshift_bytes(hint_raw[:16], shift))
    agregar(op_lshift_bytes(xor_cfob_hint[:16], shift))
    agregar(op_rshift_bytes(xor_cfob_hint[:16], shift))

# --- BATERÍA 5: EL CÓDIGO BASE ORIGINAL NOVIEMBRE 2008 & ALISTAIR DARLING ---
print("  -> Integrando elementos del código base nov08 y Alistair Darling...")
agregar(darling)
agregar(darling_lower)
agregar(darling_clean)
agregar(op_sha256(darling))
agregar(op_sha256(darling_clean))
agregar(nov08_pubkey_hex)
agregar(nov08_pubkey_bytes)
agregar(nov08_genesis_hash)
agregar(nov08_merkle)
agregar(genesis_script_sig_nov08)

# Combinaciones de Alistair Darling con opcodes y soup
agregar(op_cat(darling_clean, thispassword))
agregar(op_cat(darling_clean, salvation))
agregar(op_cat(darling_clean, ybp))
agregar(op_xor(darling_clean, thispassword))
agregar(op_xor(darling_clean, anstoo))

# Convertir a lista limpia de candidatos en bytes
candidatos_finales = sorted(list(candidatos_set))
print(f"[+] Total de candidatos únicos ensamblados: {len(candidatos_finales)}")

# ---------------------------------------------------------------------------
# 4. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

# ---------------------------------------------------------------------------
# 5. BARRIDO CRIPTOGRÁFICO OPENSSL EVP (sha256, md5)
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
# 6. BARRIDO CRIPTOGRÁFICO PBKDF2 (10,000 iteraciones)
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
# 7. BALANCE FINAL
# ---------------------------------------------------------------------------
total_operaciones = total_evp + total_pbkdf2
print("\n" + "=" * 80)
print(f"BALANCE FINAL EXPERIMENTO 754:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
