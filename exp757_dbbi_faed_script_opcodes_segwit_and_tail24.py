#!/usr/bin/env python3
"""
Exp 757: Deciphering dbbi (91) and faed (570) via Bitcoin Script Opcodes,
SegWit OP_0 (0x00), BIP-347 OP_CAT, and Tail-24 Genesis Symmetries.

Hypothesis:
Building on user directives:
1. Satoshi's disabled opcodes (OP_CAT, OP_SUBSTR, OP_LEFT, OP_RIGHT, OP_INVERT,
   OP_AND, OP_OR, OP_XOR, OP_LSHIFT, OP_RSHIFT) with Satoshi's exact MakeSameSize
   padding (padding with 0x00, the literal "zero out").
2. SegWit OP_0 (0x00) witness program patterns: 0x00 0x14 <hash160> and 0x00 0x20 <sha256>.
3. The 24-char symmetry: faed = 6 * 91 + 24, where tail_24 ('ibibbibdcbahaidhfahiihic')
   couples with the 24 Genesis URL characters ('gsmg.io/theseedisplanted') and the 24 colored cells.
4. British Genesis titular connection (Alistair Darling / The Times 03/Jan/2009).
5. Double shabef = OP_HASH256 (sha256(sha256(...))) raw bytes and hex representations.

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
print("EXPERIMENTO 757: DECIFRADO DE dbbi Y faed CON MOTOR BITCOIN SCRIPT, SEGWIT Y TAIL-24")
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
# 2. CARGA DE BLOQUES CRÍTICOS DE LA SOPA
# ---------------------------------------------------------------------------
with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
dbbi = part0[:91]
matrixsumlist_bin = part0[91:91+104]
faed = part0[91+104:91+104+570]
agda = parts[1]
cfob = parts[2]

m91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

def c2i(c): return ord(c.lower()) - ord('a')
def i2c(i): return chr((i % 26) + ord('a'))

# Yin y Yang canónicos
p_dbbi = "".join(i2c(c2i(d) - c2i(m)) for d, m in zip(dbbi, m91))
assert p_dbbi[21:27] == "youwon"
tail_64_dbbi = p_dbbi[27:]
assert len(tail_64_dbbi) == 64

p_faed = "".join(i2c(c2i(f) + c2i(m91[i % 91])) for i, f in enumerate(faed))
assert p_faed[90:97] == "goodesk"
tail_64_faed = p_faed[-64:]

# 24 de cola de faed (570 = 6*91 + 24)
tail_24 = faed[546:]
assert len(tail_24) == 24
url_24 = "gsmg.io/theseedisplanted"

print(f"\n[+] Bloques cargados con éxito:")
print(f"    dbbi: {len(dbbi)}B | faed: {len(faed)}B | tail_64_dbbi: {len(tail_64_dbbi)}B | tail_24: {len(tail_24)}B")

# ---------------------------------------------------------------------------
# 3. MOTOR BITCOIN SCRIPT v0.1 Y OPCODES DE SATOSHI
# ---------------------------------------------------------------------------
def make_same_size(vch1: bytes, vch2: bytes) -> tuple:
    """Implementa MakeSameSize de script.cpp de Satoshi: zero out con 0x00 al final."""
    max_len = max(len(vch1), len(vch2))
    return vch1.ljust(max_len, b"\x00"), vch2.ljust(max_len, b"\x00")

def op_cat(x1: bytes, x2: bytes) -> bytes: return x1 + x2
def op_invert(vch: bytes) -> bytes: return bytes((~b) & 0xFF for b in vch)

def op_and(x1: bytes, x2: bytes) -> bytes:
    v1, v2 = make_same_size(x1, x2)
    return bytes(a & b for a, b in zip(v1, v2))

def op_or(x1: bytes, x2: bytes) -> bytes:
    v1, v2 = make_same_size(x1, x2)
    return bytes(a | b for a, b in zip(v1, v2))

def op_xor(x1: bytes, x2: bytes) -> bytes:
    v1, v2 = make_same_size(x1, x2)
    return bytes(a ^ b for a, b in zip(v1, v2))

def op_hash256(vch: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(vch).digest()).digest()

def op_hash160(vch: bytes) -> bytes:
    h = hashlib.sha256(vch).digest()
    r = hashlib.new("ripemd160")
    r.update(h)
    return r.digest()

# ---------------------------------------------------------------------------
# 4. GENERACIÓN QUIRÚRGICA DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Ensamblando candidatos criptográficos...")
candidatos_set = set()

def agregar(b_val):
    if not b_val:
        return
    candidatos_set.add(b_val)
    # Hex
    try:
        h = b_val.hex().encode("ascii")
        candidatos_set.add(h)
    except:
        pass
    # Printable strings
    try:
        s = b_val.decode("ascii")
        if s.isprintable() and len(s) > 0:
            candidatos_set.add(s.encode("ascii"))
            candidatos_set.add(s.lower().encode("ascii"))
            candidatos_set.add(s.upper().encode("ascii"))
    except:
        pass
    # OP_HASH256 (doble shabef)
    try:
        d_hash = op_hash256(b_val)
        candidatos_set.add(d_hash)
        candidatos_set.add(d_hash.hex().encode("ascii"))
    except:
        pass
    # OP_HASH160
    try:
        h160 = op_hash160(b_val)
        candidatos_set.add(h160)
        candidatos_set.add(h160.hex().encode("ascii"))
    except:
        pass
    # SegWit v0 witness programs
    try:
        # P2WPKH: 0x00 0x14 <20 bytes>
        if len(b_val) == 20:
            candidatos_set.add(b"\x00\x14" + b_val)
        # P2WSH: 0x00 0x20 <32 bytes>
        if len(b_val) == 32:
            candidatos_set.add(b"\x00\x20" + b_val)
        # Prepend OP_0 (0x00)
        candidatos_set.add(b"\x00" + b_val)
    except:
        pass

# --- CATEGORÍA 1: OPCODES ENTRE dbbi Y faed ---
print("  -> Evaluando Opcodes Satoshi entre dbbi (91) y faed (570)...")
b_dbbi = dbbi.encode("ascii")
b_faed = faed.encode("ascii")
b_faed50 = faed[520:].encode("ascii")
b_faed520 = faed[:520].encode("ascii")
b_m91 = m91.encode("ascii")

# OP_CAT
agregar(op_cat(b_dbbi, b_faed))
agregar(op_cat(b_faed, b_dbbi))
agregar(op_cat(b_dbbi, b_faed50))
agregar(op_cat(b_faed50, b_dbbi))

# Bitwise con MakeSameSize zero-out padding
agregar(op_xor(b_dbbi, b_faed))
agregar(op_and(b_dbbi, b_faed))
agregar(op_or(b_dbbi, b_faed))

agregar(op_xor(b_dbbi, b_faed[:91]))
agregar(op_and(b_dbbi, b_faed[:91]))
agregar(op_or(b_dbbi, b_faed[:91]))

agregar(op_xor(b_dbbi, b_faed50))
agregar(op_and(b_dbbi, b_faed50))
agregar(op_or(b_dbbi, b_faed50))

# OP_INVERT
agregar(op_invert(b_dbbi))
agregar(op_invert(b_faed50))
agregar(op_invert(b_faed[:32]))
agregar(op_invert(b_faed[-32:]))

# --- CATEGORÍA 2: PAREJA POLAR tail_64 Y yang_64 (64 BYTES) ---
print("  -> Evaluando Opcodes sobre la pareja polar tail_64 (Yin) y yang_64 (Yang)...")
b_t64 = tail_64_dbbi.encode("ascii")
b_y64 = tail_64_faed.encode("ascii")

agregar(op_cat(b_t64, b_y64))
agregar(op_cat(b_y64, b_t64))
agregar(op_xor(b_t64, b_y64))
agregar(op_and(b_t64, b_y64))
agregar(op_or(b_t64, b_y64))

# Bisección de 32 bytes (Half y Better Half)
agregar(b_t64[:32])
agregar(b_t64[32:])
agregar(b_y64[:32])
agregar(b_y64[32:])
agregar(op_xor(b_t64[:32], b_t64[32:]))
agregar(op_xor(b_y64[:32], b_y64[32:]))
agregar(op_xor(b_t64[:32], b_y64[:32:]))
agregar(op_xor(b_t64[32:], b_y64[32:]))

# --- CATEGORÍA 3: SIMETRÍA tail_24 Y GENESIS URL_24 ---
print("  -> Evaluando Simetría de 24 caracteres (tail_24 vs url_24)...")
b_t24 = tail_24.encode("ascii")
b_u24 = url_24.encode("ascii")

agregar(op_cat(b_t24, b_u24))
agregar(op_cat(b_u24, b_t24))
agregar(op_xor(b_t24, b_u24))
agregar(op_and(b_t24, b_u24))
agregar(op_or(b_t24, b_u24))

# Resta y suma modular 26
diff_sub24 = "".join(chr((ord(c1) - ord(c2)) % 26 + ord('a')) for c1, c2 in zip(tail_24, url_24))
diff_add24 = "".join(chr((ord(c1) - ord('a') + ord(c2) - ord('a')) % 26 + ord('a')) for c1, c2 in zip(tail_24, url_24))
agregar(diff_sub24.encode("ascii"))
agregar(diff_add24.encode("ascii"))

# Máscara de los 24 colores Génesis (15 azul = 1, 9 amarillo = 0)
# Indices amarillo (1-based): [5, 9, 10, 15, 18, 19, 21, 22, 24]
yellow_set = {5, 9, 10, 15, 18, 19, 21, 22, 24}
color_bits = "".join("0" if (i+1) in yellow_set else "1" for i in range(24))
b_colors = bytes(int(color_bits[i*8:(i+1)*8], 2) for i in range(3))
agregar(b_colors)
agregar(op_xor(b_t24[:3], b_colors))
agregar(op_xor(b_u24[:3], b_colors))

# --- CATEGORÍA 4: ALISTAIR DARLING Y EL BLOQUE GÉNESIS BRITÁNICO ---
print("  -> Evaluando Claves Británicas del Bloque Génesis (Alistair Darling)...")
british_keys = [
    b"ALISTAIRDARLING",
    b"Alistair Darling",
    b"CHANCELLOR",
    b"Chancellor on brink of second bailout for banks",
    b"The Times 03/Jan/2009",
    b"The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    b"BAILOUT",
    b"SECOND BAILOUT"
]

for bk in british_keys:
    agregar(bk)
    agregar(op_xor(b_dbbi, bk))
    agregar(op_xor(b_t24, bk))
    agregar(op_xor(b_t64, bk))
    agregar(op_cat(bk, b_dbbi[:16]))
    agregar(op_cat(bk, b_t64[:16]))

# --- CATEGORÍA 5: ENSAMBLAJE DE RECETA CÓSMICA CON INGREDIENTES DERIVADOS ---
print("  -> Ensamblando Receta Cósmica de 4 Ingredientes con Candidatos Derivados...")
ybp = b"479484"
msl = b"6108766549978798108108736759668"
lw = b"reinserting the prime basics"
lw_clean = b"reinsertingtheprimebasics"

for derived_yin in [b_t64, b_y64, diff_sub24.encode("ascii"), diff_add24.encode("ascii"), b_faed50]:
    p1 = ybp + msl + lw_clean + derived_yin
    agregar(p1)
    p2 = ybp + b" " + msl + b" " + lw + b" " + derived_yin
    agregar(p2)

candidatos_finales = sorted(list(candidatos_set))
print(f"[+] Total de candidatos únicos ensamblados: {len(candidatos_finales)}")

# ---------------------------------------------------------------------------
# 5. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

# ---------------------------------------------------------------------------
# 6. BARRIDO CRIPTOGRÁFICO OPENSSL EVP (sha256 + md5)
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
# 7. BARRIDO CRIPTOGRÁFICO PBKDF2 (10,000 iteraciones)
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
# 8. BALANCE FINAL
# ---------------------------------------------------------------------------
total_operaciones = total_evp + total_pbkdf2
print("\n" + "=" * 80)
print(f"BALANCE FINAL EXPERIMENTO 757:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
