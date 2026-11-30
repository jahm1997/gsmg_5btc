#!/usr/bin/env python3
"""
Exp 756: Deciphering dbbi (91 chars) and faed (570 chars) via Zero-Out Masks,
Reverse Bit/Byte Inversion, and 9-Digit Straddling Checkerboards.

Hypothesis:
Before evaluating the wrapping 'shabef ourfirsthintisyourlastcommand', the two undecoded
soup blocks dbbi (91) and faed (570) hold the cryptographic ingredients (yellowblueprimes and yinyang).
We evaluate:
1. Reverse bit / reverse byte inversion (the Master Hint method: bit_reverse(byte) + byte_reverse).
2. The 9-digit Straddling Checkerboard (VIC) with British / Genesis keywords (Alistair Darling, Chancellor).
3. The Prime / Non-Prime binary partition ({b,c,e,g}=1, {a,d,f,h,i}=0) in 7-bit and 8-bit modes.
4. Zero-out decimal-to-hex transformations on dbbi, faed, faed_50 (excess 50 BTC), and faed_tail32.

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
print("EXPERIMENTO 756: DECIFRADO DE dbbi (91) Y faed (570) VÍA ZERO-OUT Y VIC")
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

assert len(dbbi) == 91, f"dbbi len err: {len(dbbi)}"
assert len(faed) == 570, f"faed len err: {len(faed)}"

print(f"\n[+] Bloques cargados: dbbi={len(dbbi)}B, faed={len(faed)}B, agda={len(agda)}B, cfob={len(cfob)}B")

# ---------------------------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS DESDE dbbi Y faed
# ---------------------------------------------------------------------------
print("\n[+] 2. Decodificando dbbi y faed bajo transformaciones criptográficas...")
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

# --- MÉTODO 1: BIT-REVERSAL Y BYTE-REVERSAL (EL MÉTODO DEL MASTER HINT) ---
print("  -> Aplicando Reversión de Bits y Bytes (Método Master Hint)...")
def reverse_bits_in_byte(b):
    return int(f"{b:08b}"[::-1], 2)

# dbbi como bytes crudos (a=1..i=9 y a=0..i=8)
for offset in [0, 1]:
    b_seq = bytes((ord(c) - ord('a') + offset) for c in dbbi)
    # Reverse bits
    b_rev_bits = bytes(reverse_bits_in_byte(b) for b in b_seq)
    # Reverse whole sequence
    b_master = b_rev_bits[::-1]
    agregar(b_master)
    agregar(hashlib.sha256(b_master).digest())
    agregar(hashlib.sha256(b_master).hexdigest().encode("ascii"))

# faed como bytes crudos
for offset in [0, 1]:
    b_seq_f = bytes((ord(c) - ord('a') + offset) for c in faed)
    b_rev_bits_f = bytes(reverse_bits_in_byte(b) for b in b_seq_f)
    b_master_f = b_rev_bits_f[::-1]
    agregar(b_master_f[:32])
    agregar(b_master_f[-32:])
    agregar(hashlib.sha256(b_master_f).digest())

# --- MÉTODO 2: PRIMOS COMO 1 Y NO-PRIMOS COMO 0 (BITSTREAM) ---
print("  -> Decodificando Bitstreams de Primos vs No-Primos...")
primes = set("bceg")

# dbbi: 91 bits -> 13 chunks de 7 bits
bits_dbbi_1 = "".join("1" if c in primes else "0" for c in dbbi)
bits_dbbi_0 = "".join("0" if c in primes else "1" for c in dbbi)

for bits in [bits_dbbi_1, bits_dbbi_0, bits_dbbi_1[::-1], bits_dbbi_0[::-1]]:
    # 7-bit ASCII (13 caracteres)
    chars_7 = bytes(int(bits[i*7:(i+1)*7], 2) for i in range(13))
    agregar(chars_7)
    agregar(hashlib.sha256(chars_7).digest())
    # 8-bit bytes (11 bytes)
    chars_8 = bytes(int(bits[i*8:(i+1)*8], 2) for i in range(11))
    agregar(chars_8)
    agregar(hashlib.sha256(chars_8).digest())

# faed: 570 bits -> 71 bytes de 8 bits (71 * 8 = 568 bits + 2 bits)
bits_faed_1 = "".join("1" if c in primes else "0" for c in faed)
bits_faed_0 = "".join("0" if c in primes else "1" for c in faed)

for bits in [bits_faed_1, bits_faed_0, bits_faed_1[::-1], bits_faed_0[::-1]]:
    bytes_f = bytes(int(bits[i*8:(i+1)*8], 2) for i in range(71))
    agregar(bytes_f[:32])
    agregar(bytes_f[-32:])
    agregar(hashlib.sha256(bytes_f).digest())
    agregar(hashlib.sha256(bytes_f).hexdigest().encode("ascii"))

# --- MÉTODO 3: DECIMAL-TO-HEX CON ZERO-OUT DE NO-PRIMOS ---
print("  -> Aplicando Zero-Out Decimal-to-Hex sobre dbbi y faed...")
primes_map = {'b': '2', 'c': '3', 'e': '5', 'g': '7'}

# dbbi zero out
dbbi_zo = "".join(primes_map.get(c, "0") for c in dbbi)
val_dbbi_zo = int(dbbi_zo)
h_dbbi_zo = hex(val_dbbi_zo)[2:]
if len(h_dbbi_zo) % 2 != 0:
    h_dbbi_zo = "0" + h_dbbi_zo
b_dzo = bytes.fromhex(h_dbbi_zo)
agregar(b_dzo)
agregar(hashlib.sha256(b_dzo).digest())
agregar(hashlib.sha256(b_dzo).hexdigest().encode("ascii"))

# faed_tail32 zero out
faed_tail32 = faed[-32:]
f32_zo = "".join(primes_map.get(c, "0") for c in faed_tail32)
val_f32 = int(f32_zo)
hf32 = hex(val_f32)[2:]
if len(hf32) % 2 != 0:
    hf32 = "0" + hf32
b_f32 = bytes.fromhex(hf32)
agregar(b_f32)
agregar(hashlib.sha256(b_f32).digest())

# faed_50 (exceso de 50 BTC sobre el límite Satoshi 520) zero out
faed_50 = faed[520:]
f50_zo = "".join(primes_map.get(c, "0") for c in faed_50)
val_f50 = int(f50_zo)
hf50 = hex(val_f50)[2:]
if len(hf50) % 2 != 0:
    hf50 = "0" + hf50
b_f50 = bytes.fromhex(hf50)
agregar(b_f50)
agregar(hashlib.sha256(b_f50).digest())

# --- MÉTODO 4: CHECKERBOARD VIC DE 9 DÍGITOS CON ALISTAIR DARLING & BRITISH GENESIS ---
print("  -> Decodificando con Straddling Checkerboard de 9 Dígitos...")
def build_9digit_checkerboard(keyword, escape_digits=(2, 6)):
    # 9 digits: 1..9
    # Row 0: 7 letters (9 - 2 escapes)
    # Row 1: 9 letters (prefix = escape_digits[0])
    # Row 2: 9 letters (prefix = escape_digits[1])
    alphabet = []
    seen = set()
    for ch in keyword.upper():
        if ch.isalpha() and ch not in seen:
            seen.add(ch)
            alphabet.append(ch)
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ.":
        if ch not in seen:
            seen.add(ch)
            alphabet.append(ch)
    
    e1, e2 = escape_digits
    available_r0 = [d for d in range(1, 10) if d not in (e1, e2)]
    
    digit_to_char = {}
    # Row 0
    for i, d in enumerate(available_r0):
        if i < len(alphabet):
            digit_to_char[str(d)] = alphabet[i]
    # Row 1
    for i, d in enumerate(range(1, 10)):
        idx = len(available_r0) + i
        if idx < len(alphabet):
            digit_to_char[f"{e1}{d}"] = alphabet[idx]
    # Row 2
    for i, d in enumerate(range(1, 10)):
        idx = len(available_r0) + 9 + i
        if idx < len(alphabet):
            digit_to_char[f"{e2}{d}"] = alphabet[idx]
            
    return digit_to_char

keywords = [
    "ALISTAIRDARLING", "DARLING", "CHANCELLOR", "THETIMES",
    "BAILOUT", "FUBCDORA", "MATRIXSUMLIST", "SALVATION", "YINYANG"
]

map_num = {c: str(ord(c) - ord('a') + 1) for c in "abcdefghi"}
dbbi_digits = "".join(map_num[c] for c in dbbi)
faed_digits = "".join(map_num[c] for c in faed)

for kw in keywords:
    for escapes in [(2, 6), (1, 4), (3, 7), (2, 5), (4, 8)]:
        ck = build_9digit_checkerboard(kw, escapes)
        # Decodificar dbbi
        decoded_dbbi = []
        i = 0
        while i < len(dbbi_digits):
            d1 = dbbi_digits[i]
            if d1 in [str(e) for e in escapes] and i + 1 < len(dbbi_digits):
                d2 = dbbi_digits[i+1]
                decoded_dbbi.append(ck.get(f"{d1}{d2}", "?"))
                i += 2
            else:
                decoded_dbbi.append(ck.get(d1, "?"))
                i += 1
        s_dbbi = "".join(decoded_dbbi).replace("?", "")
        if len(s_dbbi) >= 8:
            agregar(s_dbbi.encode("ascii"))
            agregar(hashlib.sha256(s_dbbi.encode("ascii")).digest())
            
        # Decodificar faed_tail32
        f32_digits = "".join(map_num[c] for c in faed_tail32)
        decoded_f32 = []
        i = 0
        while i < len(f32_digits):
            d1 = f32_digits[i]
            if d1 in [str(e) for e in escapes] and i + 1 < len(f32_digits):
                d2 = f32_digits[i+1]
                decoded_f32.append(ck.get(f"{d1}{d2}", "?"))
                i += 2
            else:
                decoded_f32.append(ck.get(d1, "?"))
                i += 1
        s_f32 = "".join(decoded_f32).replace("?", "")
        if len(s_f32) >= 6:
            agregar(s_f32.encode("ascii"))
            agregar(hashlib.sha256(s_f32.encode("ascii")).digest())

# --- MÉTODO 5: CONCATENACIÓN DE INGREDIENTES DERIVADOS CON LA RECETA CÓSMICA ---
print("  -> Ensamblando ingredientes derivados en la Receta Cósmica...")
ybp = b"479484"
msl = b"6108766549978798108108736759668"
lw = b"reinserting the prime basics"
lw_clean = b"reinsertingtheprimebasics"

for derived_yin in [b_dzo, b_f32, b_f50, chars_7, chars_8]:
    # Passphrase cósmica con yinyang derivado
    p1 = ybp + msl + lw_clean + derived_yin
    agregar(p1)
    agregar(hashlib.sha256(p1).digest())
    p2 = ybp + b" " + msl + b" " + lw + b" " + derived_yin
    agregar(p2)
    agregar(hashlib.sha256(p2).digest())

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
# 5. BARRIDO CRIPTOGRÁFICO EVP (sha256 + md5)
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
print(f"BALANCE FINAL EXPERIMENTO 756:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
