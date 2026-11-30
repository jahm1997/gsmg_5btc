#!/usr/bin/env python3
"""
Paso 4.42: Criptoanálisis de la Tubería Terminal de SalPhaseIon:
Las Directivas ourfirsthintisyourlastcommand, anstoo (Respuestas Canónicas 1, 2, 3.2, 42 y Ajedrez),
el Operador shabef y la Desencriptación de la Cápsula.
Protocolo estricto: /strict-compliance (Modo Cognitivo de 3.er Orden).
"""

import sys
import os
import json
import base64
import hashlib
import time
from pathlib import Path

# Criptografía
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

# =============================================================================
# 0. CONFIGURACIÓN Y CONSTANTES
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent

HALF_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
HALF_HASH160 = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"

LUCY_ADDR = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
LUCY_HASH160 = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

def hash160(data: bytes) -> bytes:
    h_sha = hashlib.sha256(data).digest()
    h_rip = hashlib.new("ripemd160", h_sha).digest()
    return h_rip

def check_secp256k1_privkey(k_bytes: bytes):
    if len(k_bytes) != 32:
        return False, None
    k_int = int.from_bytes(k_bytes, "big")
    if k_int <= 0 or k_int >= 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141:
        return False, None
    try:
        sk = ecdsa.SigningKey.from_secret_exponent(k_int, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        # Compressed
        x = vk.pubkey.point.x()
        y = vk.pubkey.point.y()
        prefix = b"\x02" if (y % 2 == 0) else b"\x03"
        pub_c = prefix + x.to_bytes(32, "big")
        h160_c = hash160(pub_c).hex()
        if h160_c == HALF_HASH160:
            return True, "HALF"
        if h160_c == LUCY_HASH160:
            return True, "LUCY"
        # Uncompressed
        pub_u = b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")
        h160_u = hash160(pub_u).hex()
        if h160_u == HALF_HASH160:
            return True, "HALF"
        if h160_u == LUCY_HASH160:
            return True, "LUCY"
    except Exception:
        pass
    return False, None

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

# =============================================================================
# 1. CARGA DE RECURSOS Y CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. CARGA DE RECURSOS Y CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados activos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Hashes canónicos históricos de Fase 1, Fase 2 y Fase 3.2
h_p1 = hashlib.sha256(b"theflowerblossomsthroughwhatseemstobeaconcretesurface").hexdigest()
h_p2 = hashlib.sha256(b"causality").hexdigest()
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest()

assert h_p1 == "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
assert h_p2 == "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"
assert h_p32 == "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
print(f"  [CONTROL 3] Hashes canónicos de Fases 1, 2 y 3.2 verificados al 100%:")
print(f"              - Phase 1: {h_p1[:16]}...")
print(f"              - Phase 2: {h_p2[:16]}...")
print(f"              - Phase 3.2: {h_p32[:16]}...")

# Control 4: Anatomía del envoltorio terminal de sopa_salphaseion_cruda.txt
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    raw_soup = f.read().strip()

assert "shabefourfirsthintisyourlastcommand" in raw_soup
assert "shabefanstoo" in raw_soup
assert "abbaabababbabbbaabbbabaaabbaabababbbaaba" in raw_soup

# Decodificación de abba2 (40 bits) a b'enter'
abba2_bits = "".join('0' if c == 'a' else '1' for c in "abbaabababbabbbaabbbabaaabbaabababbbaaba")
abba2_bytes = bytes([int(abba2_bits[i:i+8], 2) for i in range(0, 40, 8)])
assert abba2_bytes == b"enter"
print(f"  [CONTROL 4] Envoltorio terminal y operador 'enter' (40 bits) verificados al 100%")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: TUBERÍA TERMINAL DE SALPHASEION
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: TUBERÍA TERMINAL Y DIRECTIVAS SHABEF")
print("=" * 80)

candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

# --- A. Candidatos para "ourfirsthintisyourlastcommand" ---
first_hints = [
    "ourfirsthintisyourlastcommand",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplantedwhenoppositesattract",
    "theflowerblossoms",
    "thispassword",
    "firsthint",
    "lastcommand",
    h_p1,
    h_p1.upper(),
]

# --- B. Candidatos para "anstoo" (Respuestas Canónicas del Puzzle) ---
ans_candidates = [
    # 1. Directas
    "anstoo", "ans too", "answertoo", "answer too",
    "ans2", "ans 2", "answer2", "answer 2",
    
    # 2. Respuestas canónicas de las fases
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    h_p2, h_p2.upper(),
    h_p32, h_p32.upper(),
    
    # 3. Respuesta de ajedrez (Phase 3)
    "Rc6", "Rc6#", "Rg6c6", "Rg6-c6",
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
    
    # 4. Respuesta universal (índice 42 en dbbi con r - c = 3)
    "42", "fourtytwo", "fortytwo",
    
    # 5. Respuestas de salvación y cósmicas
    "salvation", "yinyang", "ciaobellao", "bellaciao",
    "matrixsumlist", "lastwordsbeforearchichoice",
    "salapjgs", "sorertci"
]

for fh in first_hints:
    add_cand(fh)
    add_cand(fh.upper())

for a in ans_candidates:
    add_cand(a)
    add_cand(a.upper())

print(f"Candidatos raíz individuales: {len(candidatos_base)}")

# --- C. Combinaciones Interactivas y Multi-Línea (Part 1 + \n + Part 2) ---
delimitadores_cmd = ["\n", "\r\n", " ", "", "_", ":", "\nenter\n", "\renter\r"]

for fh in first_hints:
    for a in ans_candidates:
        for delim in delimitadores_cmd:
            # Línea 1 + salto + Línea 2
            add_cand(f"{fh}{delim}{a}")
            add_cand(f"{a}{delim}{fh}")
            
            # Con prefijo shabef
            add_cand(f"shabef {fh}{delim}shabef {a}")
            add_cand(f"shabef {a}{delim}shabef {fh}")
            add_cand(f"shabef{fh}{delim}shabef{a}")
            
            # Mayúsculas
            add_cand(f"{fh.upper()}{delim}{a.upper()}")
            add_cand(f"{a.upper()}{delim}{fh.upper()}")

print(f"Candidatos tras combinaciones interactivas terminales: {len(candidatos_base)}")

# --- D. Fusión Algebraica de Hashes de Comandos ---
hashes_h1 = [
    hashlib.sha256(b"ourfirsthintisyourlastcommand").digest(),
    hashlib.sha256(b"theflowerblossomsthroughwhatseemstobeaconcretesurface").digest(),
    hashlib.sha256(b"thispassword").digest(),
]

hashes_h2 = [
    hashlib.sha256(b"anstoo").digest(),
    hashlib.sha256(b"causality").digest(),
    hashlib.sha256(b"yinyang").digest(),
    hashlib.sha256(b"salvation").digest(),
    hashlib.sha256(b"42").digest(),
    hashlib.sha256(b"Rc6").digest(),
]

for b1 in hashes_h1:
    for b2 in hashes_h2:
        # XOR de 32 bytes
        bx = bytes([x ^ y for x, y in zip(b1, b2)])
        evaluar_secp(bx, "XOR(H1, H2)")
        evaluar_secp(bx[::-1], "XOR(H1, H2)_LE")
        add_cand(bx.hex())
        add_cand(bx.hex().upper())
        
        # Concatenación de 64 bytes (Part 1 + Part 2)
        b64 = b1 + b2
        evaluar_secp(b64[:32], "Concat(H1, H2)_Part1")
        evaluar_secp(b64[32:], "Concat(H1, H2)_Part2")
        add_cand(b64.hex())
        add_cand(hashlib.sha256(b64).hexdigest())

print(f"Total candidatos base consolidados para evaluación: {len(candidatos_base)}")
print(f"Total evaluaciones directas SECP realizadas en preparación: {len(secp_vistos)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA BAJO LA LEY UNIVERSAL SHABEF
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP BAJO LA LEY UNIVERSAL SHABEF")
print("=" * 80)

t0 = time.time()
hits_salph = []
hits_p32 = []
hits_cosmic = []
total_evaluaciones_openssl = 0

cand_list = sorted(list(candidatos_base))
n_cands = len(cand_list)

for i, cand in enumerate(cand_list):
    b_cand = cand.encode("utf-8") if isinstance(cand, str) else cand
    h_sha = hashlib.sha256(b_cand).hexdigest()
    
    variantes_pass = [
        h_sha.lower().encode("ascii"),
        h_sha.upper().encode("ascii"),
        hashlib.sha256(b_cand).digest(),
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().lower().encode("ascii"),
        b_cand
    ]
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar en ct_salphaseion (96B)
            res = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res and res["valid_pad"] and res["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res["racha"], res["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION!!!] cand='{cand[:30]}' md={md} racha={res['racha']}")
                print(f"    Plaintext: {res['pt_unpadded']}")
            
            # 2. Probar en ct_p32_trailing (96B)
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext: {res_trail['pt_unpadded']}")
            
            # Evaluar SECP en los 64 bytes planos de p32_trailing si descifra
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 3. Probar en ct_cosmic (1344B)
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_unpadded'][:80]}")

    if (i + 1) % 500 == 0 or (i + 1) == n_cands:
        elapsed = time.time() - t0
        rate = total_evaluaciones_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {i+1}/{n_cands} ({((i+1)/n_cands)*100:.1f}%) | OpenSSL ops: {total_evaluaciones_openssl} | Vel: {rate:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

t_total = time.time() - t0

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.42",
    "descripcion": "Criptoanálisis de la Tubería Terminal de SalPhaseIon, Directivas shabef y anstoo",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_42_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_42_results.json'}")
