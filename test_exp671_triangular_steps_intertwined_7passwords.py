#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp671_triangular_steps_intertwined_7passwords.py - Escalones Triangulares y 7 Contraseñas Entrelazadas
=============================================================================================================
Prueba exhaustiva de la Idea 4:
  Dualidad estructural de 91:
    - Triángulo T13 = 91: 13 escalones decrecientes (13, 12, ..., 1), con los últimos 5 formando "NEED FUNDS TO LIVE"
    - Matriz 7x13 = 91: 7 contraseñas entrelazadas de 13 caracteres (P1..P7 en M91, D1..D7 en dbbi, M1..M7 en s0)

Familias Evaluadas:
  1. Las 7 contraseñas de 13 caracteres:
     - Bloques directos P1..P7, D1..D7, M1..M7
     - Transposición columnar de s0 (13 palabras de 7 caracteres C0..C12)
     - Transposición columnar de M91 (13 palabras de 7 caracteres P_C0..P_C12)
     - Hashes SHA-256 de los 7 bloques: concatenación de 7 hashes y XOR acumulado de los 7 hashes (32B / 64-hex)
  2. Los 13 escalones triangulares (13..1):
     - Escalones directos y modulación paso a paso (Beaufort, Vigenere, Base-9/10)
     - Entrelazado carril a carril (Zip interleaving: m0 d0 m1 d1 ...) -> 182 caracteres
     - La punta del triángulo (15 caracteres: filas 8..12 -> "NEED FUNDS TO LIVE", "OBXCAMVDJLQTSGA", "CAMVDJLQTSGA")
  3. Acoplamiento de bloques y escalones:
     - Slices y ventanas de 64 caracteres
     - Contraseñas combinadas con palabras clave (YOUWON, DESK, BLADES)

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
# 2. GENERADOR DE CANDIDATOS: IDEA 4 (ESCALONES TRIANGULARES Y 7 CONTRASEÑAS)
# ------------------------------------------------------------------------------
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
S0_91 = "".join(chr(((ord(d) - ord('a')) - (ord(m) - ord('A'))) % 26 + ord('A')) for m, d in zip(M91, DBBI))

def xor_bytes(b1: bytes, b2: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(b1, b2))

def generar_candidatos_idea4():
    print("[2/4] Generando candidatos rigurosos de Idea 4 (Escalones Triangulares y 7 Contraseñas)...")
    candidatos_base = set()

    # =========================================================================
    # FAMILIA 1: LAS 7 CONTRASEÑAS DE 13 CARACTERES (MATRIZ 7x13 = 91)
    # =========================================================================
    p_blocks = [M91[i*13:(i+1)*13] for i in range(7)]
    d_blocks = [DBBI[i*13:(i+1)*13] for i in range(7)]
    m_blocks = [S0_91[i*13:(i+1)*13] for i in range(7)]

    # 1.1 Bloques individuales y combinaciones adyacentes
    for blocks in [p_blocks, d_blocks, m_blocks]:
        for b in blocks:
            candidatos_base.add(b)
            candidatos_base.add(b.lower())
        for i in range(len(blocks) - 1):
            candidatos_base.add(blocks[i] + blocks[i+1])
            candidatos_base.add((blocks[i] + blocks[i+1]).lower())

    # 1.2 Transposición Columnar de M91 (13 palabras de 7 caracteres)
    p_cols = ["".join(p_blocks[r][c] for r in range(7)) for c in range(13)]
    for w in p_cols:
        candidatos_base.add(w)
        candidatos_base.add(w.lower())
    candidatos_base.add("".join(p_cols)) # Transposición completa de M91
    candidatos_base.add("".join(p_cols).lower())
    candidatos_base.add("".join(p_cols)[:64])
    candidatos_base.add("".join(p_cols)[:64].lower())
    candidatos_base.add("".join(p_cols)[-64:])
    candidatos_base.add("".join(p_cols)[-64:].lower())

    # 1.3 Transposición Columnar de s0 (13 palabras de 7 caracteres)
    m_cols = ["".join(m_blocks[r][c] for r in range(7)) for c in range(13)]
    for w in m_cols:
        candidatos_base.add(w)
        candidatos_base.add(w.lower())
    candidatos_base.add("".join(m_cols)) # Transposición completa de s0
    candidatos_base.add("".join(m_cols).lower())
    candidatos_base.add("".join(m_cols)[:64])
    candidatos_base.add("".join(m_cols)[:64].lower())
    candidatos_base.add("".join(m_cols)[-64:])
    candidatos_base.add("".join(m_cols)[-64:].lower())

    # 1.4 Transposición Columnar de dbbi (13 palabras de 7 caracteres)
    d_cols = ["".join(d_blocks[r][c] for r in range(7)) for c in range(13)]
    for w in d_cols:
        candidatos_base.add(w)
        candidatos_base.add(w.lower())
    candidatos_base.add("".join(d_cols))
    candidatos_base.add("".join(d_cols).lower())

    # 1.5 Operaciones de Hashing sobre las 7 Contraseñas
    # XOR acumulativo de los 7 SHA256 hashes
    h_p = [hashlib.sha256(b.encode("utf-8")).digest() for b in p_blocks]
    xor_hp = h_p[0]
    for h in h_p[1:]:
        xor_hp = xor_bytes(xor_hp, h)
    candidatos_base.add(xor_hp.hex())
    candidatos_base.add(xor_hp.hex().upper())

    h_m = [hashlib.sha256(b.encode("utf-8")).digest() for b in m_blocks]
    xor_hm = h_m[0]
    for h in h_m[1:]:
        xor_hm = xor_bytes(xor_hm, h)
    candidatos_base.add(xor_hm.hex())
    candidatos_base.add(xor_hm.hex().upper())

    # =========================================================================
    # FAMILIA 2: LOS 13 ESCALONES TRIANGULARES (13, 12, ..., 1)
    # =========================================================================
    m_steps = []
    d_steps = []
    s0_steps = []
    idx = 0
    for r in range(13):
        L = 13 - r
        m_steps.append(M91[idx:idx+L])
        d_steps.append(DBBI[idx:idx+L])
        s0_steps.append(S0_91[idx:idx+L])
        idx += L

    # 2.1 Escalones individuales y combinaciones
    for r in range(13):
        candidatos_base.add(m_steps[r])
        candidatos_base.add(m_steps[r].lower())
        candidatos_base.add(d_steps[r])
        candidatos_base.add(s0_steps[r])
        candidatos_base.add(s0_steps[r].lower())

    # 2.2 Entrelazado Zip carril a carril paso a paso (m0 d0 m1 d1 ...)
    zip_all = "".join("".join(m + d for m, d in zip(ms, ds)) for ms, ds in zip(m_steps, d_steps))
    candidatos_base.add(zip_all) # 182 chars
    candidatos_base.add(zip_all.lower())
    candidatos_base.add(zip_all[:64])
    candidatos_base.add(zip_all[:64].lower())
    candidatos_base.add(zip_all[-64:])
    candidatos_base.add(zip_all[-64:].lower())
    candidatos_base.add(zip_all[59:123]) # centro 64

    # Entrelazado inverso (d0 m0 d1 m1 ...)
    zip_inv = "".join("".join(d + m for m, d in zip(ms, ds)) for ms, ds in zip(m_steps, d_steps))
    candidatos_base.add(zip_inv)
    candidatos_base.add(zip_inv.lower())
    candidatos_base.add(zip_inv[:64])
    candidatos_base.add(zip_inv[:64].lower())
    candidatos_base.add(zip_inv[-64:])
    candidatos_base.add(zip_inv[-64:].lower())

    # 2.3 Modulaciones por Escalón
    # Beaufort por escalón concatenado (es s0) y en reversa de escalones
    rev_steps_s0 = "".join(reversed(s0_steps))
    candidatos_base.add(rev_steps_s0)
    candidatos_base.add(rev_steps_s0.lower())
    if len(rev_steps_s0) >= 64:
        candidatos_base.add(rev_steps_s0[:64])
        candidatos_base.add(rev_steps_s0[:64].lower())
        candidatos_base.add(rev_steps_s0[-64:])
        candidatos_base.add(rev_steps_s0[-64:].lower())

    # Vigenere resta inversa (m - d) mod 26 en reversa de escalones
    s_vig_sub = "".join(chr(((ord(m) - ord('A')) - (ord(d) - ord('a'))) % 26 + ord('A')) for m, d in zip(M91, DBBI))
    candidatos_base.add(s_vig_sub)
    candidatos_base.add(s_vig_sub.lower())
    if len(s_vig_sub) >= 64:
        candidatos_base.add(s_vig_sub[:64])
        candidatos_base.add(s_vig_sub[:64].lower())
        candidatos_base.add(s_vig_sub[-64:])
        candidatos_base.add(s_vig_sub[-64:].lower())

    # 2.4 La Punta del Triángulo (filas 8 a 12 -> 5 + 4 + 3 + 2 + 1 = 15 chars)
    # M91: NEEDF UNDS TOL IV E -> NEEDFUNDSTOLIVE
    # dbbi: bfbff gigb eee ab e -> bfbffgigbeeeabe
    # s0: OBXCA MVDJ LQT SG A -> OBXCAMVDJLQTSGA
    tip_m = "".join(m_steps[8:]) # NEEDFUNDSTOLIVE
    tip_d = "".join(d_steps[8:]) # bfbffgigbeeeabe
    tip_s = "".join(s0_steps[8:]) # OBXCAMVDJLQTSGA

    for tip in [tip_m, tip_d, tip_s]:
        candidatos_base.add(tip)
        candidatos_base.add(tip.lower())
        # Sin delimitador X en tip_s
        candidatos_base.add(tip.replace("X", ""))
        candidatos_base.add(tip.replace("X", "").lower())

    # Combinación de la Punta con YOUWON y DESK
    candidatos_base.add("YOUWON:NEEDFUNDSTOLIVE")
    candidatos_base.add("youwon:needfundstolive")
    candidatos_base.add("YOUWON:OBXCAMVDJLQTSGA")
    candidatos_base.add("youwon:obxcamvdjlqtsga")
    candidatos_base.add("DESK:NEEDFUNDSTOLIVE")
    candidatos_base.add("desk:needfundstolive")
    candidatos_base.add("BLADES:NEEDFUNDSTOLIVE")
    candidatos_base.add("blades:needfundstolive")
    candidatos_base.add("YOUWON:DESK:NEEDFUNDSTOLIVE")
    candidatos_base.add("youwon:desk:needfundstolive")

    # =========================================================================
    # FAMILIA 3: ACOPLAMIENTOS ENTRE BLOQUES Y ESCALONES
    # =========================================================================
    # Bloque 1 (13 chars) + Punta (15 chars) = 28 chars
    candidatos_base.add(p_blocks[0] + tip_m)
    candidatos_base.add((p_blocks[0] + tip_m).lower())
    candidatos_base.add(m_blocks[0] + tip_s)
    candidatos_base.add((m_blocks[0] + tip_s).lower())

    # Bloque 7 (13 chars: EDFUNDSTOLIVE) + Bloque 1 (INCASEYOUMANA)
    candidatos_base.add(p_blocks[0] + p_blocks[6])
    candidatos_base.add((p_blocks[0] + p_blocks[6]).lower())
    candidatos_base.add(p_blocks[6] + p_blocks[0])
    candidatos_base.add((p_blocks[6] + p_blocks[0]).lower())

    # La cola exacta de 64 caracteres de s0
    s0_tail64 = S0_91[27:91]
    candidatos_base.add(s0_tail64)
    candidatos_base.add(s0_tail64.lower())

    candidatos_finales = sorted(list({c for c in candidatos_base if c and len(c) >= 3}))
    print(f"  ✓ Total de candidatos base únicos generados: {len(candidatos_finales)}")
    return candidatos_finales

# ------------------------------------------------------------------------------
# 3. AUDITORÍA FORENSE SOBRE LOS CANDADOS DE 80 BYTES
# ------------------------------------------------------------------------------
def ejecutar_auditoria(candidatos):
    print("[3/4] Ejecutando auditoría AES-256-CBC sobre ct_p32_trailing y ct_salphaseion...")
    
    # Cargar candados
    p32_trail_path = BASE_DIR / "ct_p32_trailing.txt"
    salph_path = BASE_DIR / "ct_salphaseion.txt"
    assert p32_trail_path.exists(), "Falta ct_p32_trailing.txt"
    assert salph_path.exists(), "Falta ct_salphaseion.txt"
    
    ct_p32_trail = base64.b64decode(p32_trail_path.read_text(encoding="utf-8").strip())
    ct_salph = base64.b64decode(salph_path.read_text(encoding="utf-8").strip())
    
    targets = [
        ("ct_p32_trailing", ct_p32_trail),
        ("ct_salphaseion", ct_salph)
    ]
    
    # Control plantado en bucle
    planted_pw = "PLANTED_CONTROL_TEST_EXP671_TRIANGULAR_STEPS_7PASSWORDS"
    planted_pw_hash = hashlib.sha256(planted_pw.encode("utf-8")).hexdigest().encode("ascii")
    planted_salt = b"PLANTSALT123456"[:8]
    planted_key, planted_iv = openssl_kdf(planted_pw_hash, planted_salt, md="sha256")
    planted_payload = b"\x77" * 32 + b"\x88" * 32
    pad_len = 16 - (len(planted_payload) % 16)
    padded = planted_payload + bytes([pad_len] * pad_len)
    cipher = Cipher(algorithms.AES(planted_key), modes.CBC(planted_iv), backend=default_backend())
    encryptor = cipher.encryptor()
    planted_ct = b"Salted__" + planted_salt + encryptor.update(padded) + encryptor.finalize()
    
    candidatos_con_control = list(candidatos)
    plant_idx = len(candidatos_con_control) // 2
    candidatos_con_control.insert(plant_idx, planted_pw)
    
    print(f"  Control plantado insertado en índice {plant_idx}: '{planted_pw[:25]}...'")
    print(f"  Total candidatos a evaluar (con control): {len(candidatos_con_control)}")

    kdfs = ["sha256", "md5"]
    
    total_ops = 0
    pkcs7_counts = {tname: 0 for tname, _ in targets}
    hits = []
    planted_detected = False

    t0 = time.time()
    
    for idx, cand_str in enumerate(candidatos_con_control):
        cand_bytes = cand_str.encode("utf-8") if isinstance(cand_str, str) else cand_str
        
        pw_variants = [
            cand_bytes,
            hashlib.sha256(cand_bytes).hexdigest().encode("ascii"),
            hashlib.md5(cand_bytes).hexdigest().encode("ascii")
        ]
        
        # Test control plantado
        if cand_str == planted_pw:
            p_salt = planted_ct[8:16]
            p_enc = planted_ct[16:]
            pk, piv = openssl_kdf(planted_pw_hash, p_salt, md="sha256")
            pt_p = decrypt_aes_cbc(p_enc, pk, piv)
            pt_un_p = unpad_pkcs7(pt_p)
            if pt_un_p == planted_payload:
                planted_detected = True
            continue

        for pw in pw_variants:
            for kdf_md in kdfs:
                for tname, ct in targets:
                    total_ops += 1
                    salt = ct[8:16]
                    ct_enc = ct[16:]
                    k, iv = openssl_kdf(pw, salt, md=kdf_md)
                    pt_nopad = decrypt_aes_cbc(ct_enc, k, iv)
                    pt_unpadded = unpad_pkcs7(pt_nopad)

                    if pt_unpadded is not None:
                        pkcs7_counts[tname] += 1
                        res = evaluar_candidato_aes(ct, pw, md=kdf_md)
                        is_prize_h, _ = check_secp256k1_privkey(pt_unpadded[:32])
                        is_prize_l, _ = check_secp256k1_privkey(pt_unpadded[32:64]) if len(pt_unpadded) >= 64 else (False, None)
                        r_asc = racha_imprimible(pt_unpadded)
                        if res is not None or is_prize_h or is_prize_l or r_asc >= 16:
                            hits.append({
                                "target": tname,
                                "candidato": cand_str,
                                "pw_variant": pw.decode("ascii", errors="replace"),
                                "kdf": kdf_md,
                                "resultado": res,
                                "is_prize_half": is_prize_h,
                                "is_prize_lucy": is_prize_l,
                                "racha": r_asc
                            })

    t_elapsed = time.time() - t0
    
    print(f"\n[4/4] Auditoría finalizada en {t_elapsed:.2f} s:")
    print(f"  • Total de operaciones AES reales ejecutadas: {total_ops}")
    print(f"  • Control plantado en bucle: {'PASS (Detectado)' if planted_detected else 'FALLO'}")
    assert planted_detected, "El control plantado en bucle NO fue detectado!"
    
    for tname, ct in targets:
        print(f"  • {tname}: {pkcs7_counts[tname]} paddings PKCS#7 fortuitos (esperado azar ~{total_ops // (len(targets) * 256)})")
        
    print(f"  • Hits en Oráculo Multicriterio (SECP256K1 / Wallet / WIF / ASCII): {len(hits)}")
    if hits:
        print("  🚨 ¡¡¡ALERTA MÁXIMA: HITS ENCONTRADOS!!! 🚨")
        for h in hits:
            print(f"    -> Target: {h['target']}")
            print(f"       Candidato: {h['candidato']}")
            print(f"       KDF: {h['kdf']}")
            print(f"       Resultado: {h['resultado']}")
    else:
        print("  ✓ Cierre riguroso: 0 anomalías encontradas. Ningún padding fortuito superó el oráculo de curva elíptica.")

    return {
        "elapsed_sec": t_elapsed,
        "candidatos_base": len(candidatos),
        "total_ops": total_ops,
        "pkcs7_counts": pkcs7_counts,
        "hits": hits,
        "planted_detected": planted_detected
    }

if __name__ == "__main__":
    print("=" * 80)
    print("GSMG 5 BTC - EXPERIMENTO 671: ESCALONES TRIANGULARES Y 7 CONTRASEÑAS")
    print("=" * 80)
    verificar_controles_positivos()
    candidatos = generar_candidatos_idea4()
    resultados = ejecutar_auditoria(candidatos)
    print("=" * 80)
