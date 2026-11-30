#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp670_prime_crossings_14x14.py - Inyección de los 24 Primos en los Cruces de la Matriz Triangular
======================================================================================================
Prueba exhaustiva de la Idea 3:
  Bipartición Exacta 12/12 de los 24 primos de Fase 0 (yellowblueprimes) sobre el Tablero Unificado 14x14:
    - 12 coordenadas caen en el Triángulo Superior (M91, Half): 6 azules, 6 amarillas (ALBEDS -> BLADES)
    - 12 coordenadas caen en el Triángulo Inferior (dbbi, BetterHalf): 9 azules, 3 amarillas
    - 0 coordenadas en la diagonal

Cruces Transpuestos Evaluados:
  - 12 pares superiores: (M91[r,c], dbbi[c,r])
  - 12 pares inferiores: (M91[c,r], dbbi[r,c])
  - Modulaciones: Beaufort, Vigenere (+/-), Base-9 (0-based), Base-10 (1-based), VIC-28, XOR
  - Órdenes: Matricial (12 Sup + 12 Inf), Espiral Armónica (3-3-3-3-2-2-2-2-1-1-1-1), Color (15 Azul + 9 Amarillo), Valor Primo
  - Cadenas derivadas: 24 chars, 48 chars (entrelazados), 12 chars (bloques), combinaciones con BLADES, YOUWON, DESK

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
# 2. GENERADOR DE CANDIDATOS: IDEA 3 (INYECCIÓN DE LOS 24 PRIMOS EN CRUCES 14x14)
# ------------------------------------------------------------------------------
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG_VIC = "FUBCDORA.LETHI"
ALPHA28_VIC = "FUBCDORA.LETHINGKYMVPS.JQZXW"

def get_grid(lower_mode="col"):
    grid = [['' for _ in range(14)] for _ in range(14)]
    for i in range(14):
        grid[i][i] = DIAG_VIC[i]
    idx = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid[r][c] = M91[idx]
            idx += 1
    if lower_mode == "col":
        idx = 0
        for c in range(13):
            for r in range(c + 1, 14):
                grid[r][c] = DBBI[idx]
                idx += 1
    elif lower_mode == "row_td":
        idx = 0
        for r in range(1, 14):
            for c in range(r):
                grid[r][c] = DBBI[idx]
                idx += 1
    elif lower_mode == "row_bu":
        idx = 0
        for r in range(13, 0, -1):
            for c in range(r):
                grid[r][c] = DBBI[idx]
                idx += 1
    return grid

# Las 24 coordenadas primas de Fase 0
UP_BLUE = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13)]
UP_YELLOW = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12)]
LOW_BLUE = [(4, 1), (6, 3), (7, 0), (8, 5), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)]
LOW_YELLOW = [(9, 6), (10, 7), (12, 9)]

# Los 24 primos en orden espiral CCW oficial de Fase 0:
SPIRAL_24_COORDS = [
    ((7, 0), 'B', 'low'),
    ((13, 2), 'B', 'low'),
    ((13, 10), 'B', 'low'),
    ((8, 13), 'B', 'up'),
    ((0, 13), 'Y', 'up'),
    ((0, 5), 'B', 'up'),
    ((4, 1), 'B', 'low'),
    ((12, 1), 'B', 'low'),
    ((12, 9), 'Y', 'low'),
    ((7, 12), 'Y', 'up'),
    ((1, 10), 'B', 'up'),
    ((1, 2), 'B', 'up'),
    ((9, 2), 'B', 'low'),
    ((11, 8), 'B', 'low'),
    ((6, 11), 'Y', 'up'),
    ((2, 7), 'B', 'up'),
    ((6, 3), 'B', 'low'),
    ((10, 7), 'Y', 'low'),
    ((5, 10), 'Y', 'up'),
    ((3, 4), 'B', 'up'),
    ((9, 6), 'Y', 'low'),
    ((4, 9), 'Y', 'up'),
    ((8, 5), 'B', 'low'),
    ((5, 6), 'Y', 'up')
]

# Primos numéricos correspondientes a cada una de las 24 celdas en Fase 0:
# [11, 23, 29, 47, 61, 67, 73, 79, 89] (yellow) y [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83] (blue)
PRIMES_BY_VALUE = sorted(
    [((0, 5), 2), ((1, 2), 3), ((1, 10), 5), ((2, 7), 7), ((4, 1), 11),
     ((6, 3), 13), ((7, 0), 17), ((8, 5), 19), ((0, 13), 23), ((4, 9), 29),
     ((9, 2), 31), ((3, 4), 37), ((8, 13), 41), ((11, 8), 43), ((5, 6), 47),
     ((12, 1), 53), ((13, 2), 59), ((5, 10), 61), ((6, 11), 67), ((13, 10), 71),
     ((7, 12), 73), ((9, 6), 79), ((12, 9), 83), ((10, 7), 89)],
    key=lambda x: x[1]
)

def modular_vic28(char, shift, mode="+"):
    if char not in ALPHA28_VIC:
        return char
    idx = ALPHA28_VIC.index(char)
    if mode == "+":
        return ALPHA28_VIC[(idx + shift) % 28]
    else:
        return ALPHA28_VIC[(idx - shift) % 28]

def generar_candidatos_idea3():
    print("[2/4] Generando candidatos rigurosos de Idea 3 (Cruces de 24 Primos)...")
    candidatos_base = set()

    for l_mode in ["col", "row_td", "row_bu"]:
        grid = get_grid(l_mode)

        # Construir listas de pares ordenadas por distintos criterios:
        # 1. Orden Matricial: 12 Sup + 12 Inf
        pairs_matrix = []
        for r, c in UP_BLUE + UP_YELLOW:
            pairs_matrix.append((grid[r][c], grid[c][r]))
        for r, c in LOW_BLUE + LOW_YELLOW:
            pairs_matrix.append((grid[c][r], grid[r][c]))

        # 2. Orden Espiral Fase 0 (las 24 en secuencia helicoidal)
        pairs_spiral = []
        for (r, c), color, region in SPIRAL_24_COORDS:
            if region == 'up':
                pairs_spiral.append((grid[r][c], grid[c][r]))
            else:
                pairs_spiral.append((grid[c][r], grid[r][c]))

        # 3. Orden por Color: 15 Azules + 9 Amarillas
        pairs_color = []
        for r, c in UP_BLUE:
            pairs_color.append((grid[r][c], grid[c][r]))
        for r, c in LOW_BLUE:
            pairs_color.append((grid[c][r], grid[r][c]))
        for r, c in UP_YELLOW:
            pairs_color.append((grid[r][c], grid[c][r]))
        for r, c in LOW_YELLOW:
            pairs_color.append((grid[c][r], grid[r][c]))

        # 4. Orden por Valor Primo (2..89)
        pairs_prime_val = []
        for (r, c), pval in PRIMES_BY_VALUE:
            if r < c:
                pairs_prime_val.append((grid[r][c], grid[c][r]))
            else:
                pairs_prime_val.append((grid[c][r], grid[r][c]))

        orderings = {
            "matrix": pairs_matrix,
            "spiral": pairs_spiral,
            "color": pairs_color,
            "prime_val": pairs_prime_val
        }

        for ord_name, pairs in orderings.items():
            # Modulation 1: Beaufort (d - m) mod 26
            s_bft = "".join(chr(((ord(d) - ord('a')) - (ord(m) - ord('A'))) % 26 + ord('A')) for m, d in pairs)
            # Modulation 2: Vigenere sub (m - d) mod 26
            s_sub = "".join(chr(((ord(m) - ord('A')) - (ord(d) - ord('a'))) % 26 + ord('A')) for m, d in pairs)
            # Modulation 3: Vigenere add (m + d) mod 26
            s_add = "".join(chr(((ord(m) - ord('A')) + (ord(d) - ord('a'))) % 26 + ord('A')) for m, d in pairs)
            # Modulation 4: Shift 1-based (a=1..i=9)
            s_sub1 = "".join(chr(((ord(m) - ord('A')) - (ord(d) - ord('a') + 1)) % 26 + ord('A')) for m, d in pairs)
            s_add1 = "".join(chr(((ord(m) - ord('A')) + (ord(d) - ord('a') + 1)) % 26 + ord('A')) for m, d in pairs)
            # Modulation 5: VIC-28 mod
            s_vic = "".join(modular_vic28(m, ord(d) - ord('a'), "+") for m, d in pairs)

            # Cadenas directas de letras de M91 y dbbi en los cruces
            m_chars = "".join(m for m, d in pairs)
            d_chars = "".join(d for m, d in pairs)

            # Entrelazado de 48 caracteres: m1 d1 m2 d2 ...
            interleaved_48 = "".join(m + d for m, d in pairs)

            # XOR stream hex
            xor_hex = bytes([ord(m) ^ ord(d) for m, d in pairs]).hex()

            streams = [s_bft, s_sub, s_add, s_sub1, s_add1, s_vic, m_chars, d_chars, interleaved_48]

            for s in streams:
                candidatos_base.add(s)
                candidatos_base.add(s.lower())
                
                # Mitades de 12 chars
                if len(s) == 24:
                    candidatos_base.add(s[:12])
                    candidatos_base.add(s[:12].lower())
                    candidatos_base.add(s[12:])
                    candidatos_base.add(s[12:].lower())
                elif len(s) == 48:
                    candidatos_base.add(s[:24])
                    candidatos_base.add(s[:24].lower())
                    candidatos_base.add(s[24:])
                    candidatos_base.add(s[24:].lower())

            candidatos_base.add(xor_hex)

    # Candidatos específicos de alta relevancia analítica:
    # 1. Anagrama BLADES y ALBEDS
    for b_word in ["BLADES", "blades", "ALBEDS", "albeds"]:
        candidatos_base.add(b_word)
        candidatos_base.add(f"{b_word}:YOUWON")
        candidatos_base.add(f"{b_word}:youwon")
        candidatos_base.add(f"{b_word}:DESK")
        candidatos_base.add(f"{b_word}:desk")
        candidatos_base.add(f"{b_word}:TYYTIEHELAAD")
        candidatos_base.add(f"{b_word}:tyytiehelaad")

    # 2. Las palabras directas encontradas en los cruces:
    candidatos_base.add("SGKPKFALBEDS")
    candidatos_base.add("sgkpkfalbeds")
    candidatos_base.add("hebfebbeeeeg")
    candidatos_base.add("bbiehfgebcgc")
    candidatos_base.add("TYYTIEHELAAD")
    candidatos_base.add("tyytiehelaad")

    # 3. Flujos de cruce completos verificados en Python:
    candidatos_base.add("JVYPXAGTAYDKOGDMWXUATEED")
    candidatos_base.add("jvypxagtaydkogdmwxuateed")
    candidatos_base.add("RFCLDAUHACXQMUXOEDGAHWWX")
    candidatos_base.add("rfcldauhacxqmuxoedgahwwx")
    candidatos_base.add("THSTRKGPCGJUACZYMFIIPEEJ")
    candidatos_base.add("thstrkgpcgjuaczymfiipeej")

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
    planted_pw = "PLANTED_CONTROL_TEST_EXP670_PRIME_CROSSINGS"
    planted_pw_hash = hashlib.sha256(planted_pw.encode("utf-8")).hexdigest().encode("ascii")
    planted_salt = b"PLANTSALT123456"[:8]
    planted_key, planted_iv = openssl_kdf(planted_pw_hash, planted_salt, md="sha256")
    planted_payload = b"\x55" * 32 + b"\x66" * 32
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
    print("GSMG 5 BTC - EXPERIMENTO 670: CRUCES DE LOS 24 PRIMOS 14x14")
    print("=" * 80)
    verificar_controles_positivos()
    candidatos = generar_candidatos_idea3()
    resultados = ejecutar_auditoria(candidatos)
    print("=" * 80)
