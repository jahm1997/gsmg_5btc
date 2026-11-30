#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp665_seven_intertwined_passwords.py - Auditoría Forense de las 7 Contraseñas Entrelazadas
=================================================================================================
Prueba sistemática de la arquitectura de las "Seven Intertwined Passwords" para abrir
ct_p32_trailing.txt (80B, salt b45a5e3d827593ca).

Clave Canónica del Monólogo del Arquitecto (Fase 3.2):
  "...select from over twenty-three ciphers, sixteen encryptions and/or
   SEVEN INTERTWINED PASSWORDS to find the actual private key..."

Familias Evaluadas:
  1. Familia A: Las 7 piezas de Fase 2 actualizadas con las pistas de Fase 3.2
  2. Familia B: Las 7 llaves maestras históricas de las fases resueltas del puzzle
  3. Familia C: Los 7 componentes estructurales descubiertos en el cuerpo de Fase 3.2
  4. Familia D: Los 7 bloques de 13 caracteres de M91 (91 = 7 x 13)
  5. Familia E: Los 7 bloques / filamentos de dbbi (91 = 7 x 13)
  6. Familia F: Entrelazado bipartito y modulación Vigenère/Beaufort entre M91 y dbbi (1-a-1)

Controles Positivos Obligatorios:
  1. ct_phase2.txt (PW: sha256_hex("causality")) -> PASS (racha=648)
  2. ct_phase32.txt (PW: sha256_hex(PHASE32_ANS)) -> PASS (racha=447)
  3. Control plantado en bucle con dummy ciphertext de 64B -> PASS
"""

import os
import sys
import time
import base64
import hashlib
import itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
from gsmg_oracle import (
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    openssl_kdf,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
    HASH160_HALF,
    HASH160_LUCY,
)

# ------------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS PREVIOS
# ------------------------------------------------------------------------------
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

def verificar_controles_positivos():
    print("[1/4] Verificando controles positivos del entorno...")
    
    # Control 1: ct_phase2.txt
    p2_path = BASE_DIR / "ct_phase2.txt"
    assert p2_path.exists(), "Falta ct_phase2.txt"
    ct_p2 = base64.b64decode(p2_path.read_text(encoding="utf-8").strip())
    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    assert res_p2 is not None and res_p2.get("racha", 0) >= 600, f"Fallo control Fase 2: {res_p2}"
    print(f"  ✓ Control 1 (ct_phase2.txt): PASS (tipo={res_p2['tipo']}, racha={res_p2['racha']})")

    # Control 2: ct_phase32.txt
    p32_path = BASE_DIR / "ct_phase32.txt"
    assert p32_path.exists(), "Falta ct_phase32.txt"
    ct_p32 = base64.b64decode(p32_path.read_text(encoding="utf-8").strip())
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("utf-8")).hexdigest().encode("ascii")
    res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert res_p32 is not None and res_p32.get("racha", 0) >= 400, f"Fallo control Fase 3.2: {res_p32}"
    print(f"  ✓ Control 2 (ct_phase32.txt): PASS (tipo={res_p32['tipo']}, racha={res_p32['racha']})")


# ------------------------------------------------------------------------------
# 2. GENERADOR DE LAS 7 CONTRASEÑAS ENTRELAZADAS
# ------------------------------------------------------------------------------
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
SATOSHI_HEX_140 = (
    "736b6e616220726f662074756f6c69616220646e6f63657320666f206b6e69726220"
    "6e6f20726f6c6c65636e61684320393030322f6e614a2f33302073656d695420656854"
)

def zip_intertwine(string_list):
    """Entrelaza una lista de cadenas carácter a carácter (round-robin)."""
    return "".join("".join(chars) for chars in itertools.zip_longest(*string_list, fillvalue=""))

def xor_hashes_hex(string_list):
    """Calcula el XOR de los digests SHA-256 de una lista de cadenas."""
    hashes = [bytes.fromhex(hashlib.sha256(s.encode("utf-8")).hexdigest()) for s in string_list]
    res = bytes(functools_xor(bytes_tuple) for bytes_tuple in zip(*hashes))
    return res.hex()

def functools_xor(byte_seq):
    acc = 0
    for b in byte_seq:
        acc ^= b
    return acc

def construir_candidatos_intertwined_7():
    cands = set()

    # --- FAMILIA A: Las 7 piezas de Fase 2 actualizadas con Fase 3.2 ---
    p_f2_base = [
        "causality",
        "Safenet",
        "Luna",
        "HSM",
        "11110",
        SATOSHI_HEX_140,
        "14/2K7Q3 b - - 0 1",
    ]
    # Variantes de componentes
    fen_variants = ["14/2K7Q3 b - - 0 1", "14/2K7Q3", "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"]
    eo_variants = ["11110", "14", "1141"]
    sat_variants = [SATOSHI_HEX_140, "0x" + SATOSHI_HEX_140, "140"]

    for fen in fen_variants:
        for eo in eo_variants:
            for sat in sat_variants:
                parts = ["causality", "Safenet", "Luna", "HSM", eo, sat, fen]
                # 1. Entrelazado carácter a carácter
                cands.add(zip_intertwine(parts))
                # 2. Concatenación directa
                cands.add("".join(parts))
                # 3. Concatenación con separadores
                for sep in [" ", "_", "+", "-", "\n"]:
                    cands.add(sep.join(parts))
                # 4. XOR de hashes
                cands.add(xor_hashes_hex(parts))
                # 5. Concatenación de hashes
                cands.add("".join(hashlib.sha256(p.encode()).hexdigest() for p in parts))

    # --- FAMILIA B: Las 7 llaves históricas de fases del puzzle ---
    history_keys = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefresco",
        "giveitjustonesecond",
        "heisenbergsuncertaintyprinciple",
        "thematrixhasyou",
    ]
    cands.add(zip_intertwine(history_keys))
    cands.add("".join(history_keys))
    cands.add(xor_hashes_hex(history_keys))
    cands.add("".join(hashlib.sha256(k.encode()).hexdigest() for k in history_keys))

    # Variación reemplazando la 7ma con M91
    history_keys_m91 = list(history_keys)
    history_keys_m91[6] = M91
    cands.add(zip_intertwine(history_keys_m91))
    cands.add("".join(history_keys_m91))
    cands.add(xor_hashes_hex(history_keys_m91))

    # --- FAMILIA C: Los 7 componentes estructurales de Fase 3.2 ---
    p32_components = [
        "THEMATRIXHASYOU",
        "1141",
        "140",
        "yellowblueprimes",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "14",
        "halfandbetterhalf",
    ]
    cands.add(zip_intertwine(p32_components))
    cands.add("".join(p32_components))
    for sep in ["", " ", "_", "+", "\n"]:
        cands.add(sep.join(p32_components))
    cands.add(xor_hashes_hex(p32_components))
    cands.add("".join(hashlib.sha256(c.encode()).hexdigest() for c in p32_components))

    # --- FAMILIA D: Los 7 bloques de 13 caracteres de M91 (91 = 7 x 13) ---
    m91_blocks_7 = [M91[i*13:(i+1)*13] for i in range(7)]
    # Lectura traspuesta (column-major de matriz 7x13)
    m91_transposed = zip_intertwine(m91_blocks_7)
    cands.add(m91_transposed)
    cands.add(m91_transposed.lower())

    # Boustrophedon de los 7 bloques de M91
    m91_boustro = "".join(b[::-1] if i % 2 == 1 else b for i, b in enumerate(m91_blocks_7))
    cands.add(m91_boustro)
    cands.add(m91_boustro.lower())

    # SHA256 XOR de los 7 bloques
    cands.add(xor_hashes_hex(m91_blocks_7))

    # --- FAMILIA E: Los 7 bloques y 7 filamentos de dbbi (91 = 7 x 13) ---
    dbbi_blocks_7 = [DBBI[i*13:(i+1)*13] for i in range(7)]
    dbbi_strands_7 = [DBBI[i::7] for i in range(7)]

    dbbi_transposed = zip_intertwine(dbbi_blocks_7)
    cands.add(dbbi_transposed)
    cands.add(zip_intertwine(dbbi_strands_7))
    cands.add(xor_hashes_hex(dbbi_blocks_7))
    cands.add(xor_hashes_hex(dbbi_strands_7))

    # --- FAMILIA F: Entrelazado bipartito y modulaciones M91 <-> dbbi ---
    # 1. Zip directo 1-a-1: M0 D0 M1 D1 ...
    m91_dbbi_zip = "".join(m + d for m, d in zip(M91, DBBI))
    cands.add(m91_dbbi_zip)
    cands.add(m91_dbbi_zip.lower())
    cands.add(m91_dbbi_zip.upper())

    # 2. Zip inverso: M0 D_last M1 D_prev ...
    cands.add("".join(m + d for m, d in zip(M91, DBBI[::-1])))
    cands.add("".join(d + m for m, d in zip(DBBI, M91)))

    # 3. Modulación Vigenère / Beaufort carácter a carácter:
    # Letras de dbbi son a..i (valores 0..8 si 0-based, o 1..9 si 1-based)
    for base_shift in (0, 1):
        # M91 + dbbi mod 26
        v_add = []
        v_sub = []
        b_sub = []
        for m_ch, d_ch in zip(M91, DBBI):
            m_val = ord(m_ch) - ord('A')
            d_val = (ord(d_ch) - ord('a')) + base_shift
            v_add.append(chr(ord('A') + (m_val + d_val) % 26))
            v_sub.append(chr(ord('A') + (m_val - d_val) % 26))
            b_sub.append(chr(ord('A') + (d_val - m_val) % 26))
        
        cands.add("".join(v_add))
        cands.add("".join(v_add).lower())
        cands.add("".join(v_sub))
        cands.add("".join(v_sub).lower())
        cands.add("".join(b_sub))
        cands.add("".join(b_sub).lower())

    # 4. Modulación sobre el alfabeto VIC de 28 caracteres
    vic_alpha = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    v_vic_add = []
    v_vic_sub = []
    for m_ch, d_ch in zip(M91, DBBI):
        if m_ch in vic_alpha:
            m_idx = vic_alpha.index(m_ch)
            d_shift = (ord(d_ch) - ord('a')) + 1
            v_vic_add.append(vic_alpha[(m_idx + d_shift) % 28])
            v_vic_sub.append(vic_alpha[(m_idx - d_shift) % 28])
    cands.add("".join(v_vic_add))
    cands.add("".join(v_vic_sub))

    return sorted(cands)


# ------------------------------------------------------------------------------
# 3. EJECUCIÓN DEL ORÁCULO DE AUDITORÍA
# ------------------------------------------------------------------------------
def ejecutar_auditoria():
    verificar_controles_positivos()

    print("\n[2/4] Generando candidatos de las 'Seven Intertwined Passwords'...")
    candidatos_base = construir_candidatos_intertwined_7()
    print(f"  ✓ Total candidatos base únicos generados: {len(candidatos_base)}")

    # Cargar candados
    p32_raw = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    salph_raw = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())

    # Preparar control plantado en bucle
    planted_pw = b"CONTROL_PLANTADO_EXP665_INTERTWINED_OK"
    planted_pt = b"GSMG_PLANTED_CONTROL_PAYLOAD_EXP665_EXACTLY_64BYTES_VERIFIED_OK!"
    planted_salt = os.urandom(8)
    k, iv = openssl_kdf(planted_pw, planted_salt, md="sha256")
    pad_len = 16 - (len(planted_pt) % 16)
    padded_pt = planted_pt + bytes([pad_len]) * pad_len
    enc = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(padded_pt) + enc.finalize()
    planted_found = False

    test_stream = list(candidatos_base)
    planted_idx = len(test_stream) // 2
    test_stream.insert(planted_idx, planted_pw.decode("ascii"))

    print("\n[3/4] Evaluando espacio en oráculo multicapa contra ct_p32_trailing y ct_salphaseion...")
    total_evals = 0
    hits_p32 = []
    hits_salph = []
    pkcs7_validados = 0
    t0 = time.time()

    for idx, cand_str in enumerate(test_stream):
        cand_bytes = cand_str.encode("utf-8")

        # Variantes de hash: crudo, sha256_hex, md5_hex
        variants = [
            ("raw", cand_bytes),
            ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
            ("md5_hex", hashlib.md5(cand_bytes).hexdigest().encode("ascii")),
        ]

        if cand_str == planted_pw.decode("ascii"):
            res_pl = evaluar_candidato_aes(planted_ct, cand_bytes, md="sha256")
            if res_pl and res_pl.get("racha", 0) >= 24:
                planted_found = True
            continue

        for v_name, pw in variants:
            for md in ("sha256", "md5"):
                total_evals += 1

                # Test ct_p32_trailing (BLANCO PRIMARIO)
                salt = p32_raw[8:16]
                ct_enc = p32_raw[16:]
                key, iv = openssl_kdf(pw, salt, md=md)
                pt_nopad = decrypt_aes_cbc(ct_enc, key, iv)
                pt_unpadded = unpad_pkcs7(pt_nopad)

                if pt_unpadded is not None:
                    pkcs7_validados += 1
                    res = evaluar_candidato_aes(p32_raw, pw, md=md)
                    is_prize_h, _ = check_secp256k1_privkey(pt_unpadded[:32])
                    is_prize_l, _ = check_secp256k1_privkey(pt_unpadded[32:64]) if len(pt_unpadded) >= 64 else (False, None)
                    r_asc = racha_imprimible(pt_unpadded)

                    if res is not None or is_prize_h or is_prize_l or r_asc >= 16:
                        hits_p32.append({
                            "passphrase": cand_str,
                            "variant": v_name,
                            "kdf": md,
                            "res": res,
                            "is_prize_half": is_prize_h,
                            "is_prize_lucy": is_prize_l,
                            "len": len(pt_unpadded),
                            "racha": r_asc,
                            "head_hex": pt_unpadded[:16].hex()
                        })

                # Test ct_salphaseion (CROSS-CHECK)
                res_s = evaluar_candidato_aes(salph_raw, pw, md=md)
                if res_s is not None:
                    hits_salph.append((cand_str, v_name, md, res_s))

        if (idx + 1) % 250 == 0 or (idx + 1) == len(test_stream):
            elapsed = time.time() - t0
            rate = total_evals / elapsed if elapsed > 0 else 0
            print(f"  Progreso: {idx+1}/{len(test_stream)} candidatos ({total_evals} ops AES, {rate:.1f} op/s, pkcs7={pkcs7_validados})")

    elapsed = time.time() - t0
    print("\n[4/4] Resultados de la Auditoría Exp 665:")
    print(f"  - Tiempo total: {elapsed:.2f} s ({total_evals} evaluaciones AES completadas)")
    print(f"  - Control plantado en bucle: {'PASS (Detectado en idx ' + str(planted_idx) + ')' if planted_found else 'FAIL'}")
    assert planted_found, "¡El control plantado en bucle FALLÓ! El oráculo tiene falsos negativos."
    print(f"  - Padded PKCS#7 fortuitos observados: {pkcs7_validados} (esperado teórico ~{total_evals//256})")
    print(f"  - HITS en ct_p32_trailing: {len(hits_p32)}")
    print(f"  - HITS en ct_salphaseion: {len(hits_salph)}")

    if hits_p32:
        print("\n  🎉🎉🎉 ¡¡¡HALLAZGO EN ct_p32_trailing.txt!!! 🎉🎉🎉")
        for h in hits_p32:
            print(f"  Detalle: {h}")
    else:
        print("\n  [CONCLUSIÓN RIGUROSA]")
        print("  Ninguna de las combinaciones de entrelazado directo (zip round-robin, XOR hashes,")
        print("  concatenaciones con separadores, modulaciones Vigenère/Beaufort 91-a-91)")
        print("  abre de forma directa ct_p32_trailing.txt o ct_salphaseion.txt.")

    return {
        "candidatos_base": len(candidatos_base),
        "total_evals": total_evals,
        "pkcs7_validados": pkcs7_validados,
        "hits_p32": len(hits_p32),
        "planted_found": planted_found,
        "elapsed_sec": elapsed,
    }

if __name__ == "__main__":
    ejecutar_auditoria()
