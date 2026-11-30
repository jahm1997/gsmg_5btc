#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp666_dissemination_prime_basics_m91_dbbi.py - Auditoría Forense de Primos (pi(91)=24)
=============================================================================================
Prueba sistemática de la instrucción del Arquitecto (Fase 3.2):
  "RETURN TO THE SOURCE CODES, ALLOWING A TEMPORARY DISSEMINATION OF THE CODE YOU HOPEFULLY CARRY,
   REINSERTING THE PRIME BASICS..."

Identidad Matemática Fundamental:
  pi(91) = 24. Existen exactamente 24 números primos <= 91:
  [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89].
  Esta lista coincide exactamente con las 24 celdas coloreadas de Fase 0 (yellowblueprimes:
  9 amarillas con suma=479 y 15 azules con suma=484).

Familias Evaluadas:
  1. Cadenas de 24 caracteres extraídas de M91 y dbbi en las 24 posiciones primas (1-based y 0-based).
  2. Bipartición Amarillo/Azul (9 caracteres amarillos y 15 azules de M91 y dbbi).
  3. Cadenas de 91 caracteres con "zeroed-out" (puesta a cero de no-primos o primos).
  4. Entrelazado y modulación Vigenère entre M24 y D24.
  5. Diseminación en rejilla 14x14 mediante el triángulo superior T_13 = 91 celdas.
  6. Cruce con las sumas canónicas 479, 484, 963, 140 y hex.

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
# 2. GENERADOR DE CANDIDATOS DISEMINADOS
# ------------------------------------------------------------------------------
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

PRIMES_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
Y_PRIMES = [11, 23, 29, 47, 61, 67, 73, 79, 89]
B_PRIMES = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]

def construir_candidatos_diseminados():
    cands = set()

    # --- FAMILIA 1: Cadenas de 24 caracteres en los 24 primos ---
    # 1-based indexing
    m24_1b = "".join(M91[p-1] for p in PRIMES_24)
    d24_1b = "".join(DBBI[p-1] for p in PRIMES_24)
    # 0-based indexing
    m24_0b = "".join(M91[p] for p in PRIMES_24)
    d24_0b = "".join(DBBI[p] for p in PRIMES_24)

    for s in [m24_1b, d24_1b, m24_0b, d24_0b]:
        cands.add(s)
        cands.add(s.lower())
        cands.add(s.upper())
        cands.add(s[::-1])
        cands.add(s[::-1].lower())

    # --- FAMILIA 2: Bipartición Amarillo (9) vs Azul (15) ---
    y_m = "".join(M91[p-1] for p in Y_PRIMES)
    b_m = "".join(M91[p-1] for p in B_PRIMES)
    y_d = "".join(DBBI[p-1] for p in Y_PRIMES)
    b_d = "".join(DBBI[p-1] for p in B_PRIMES)

    for a, b in [
        (y_m, b_m), (b_m, y_m),
        (y_d, b_d), (b_d, y_d),
        (y_m, y_d), (y_d, y_m),
        (b_m, b_d), (b_d, b_m),
    ]:
        for sep in ["", " ", "_", "+", "-", "/"]:
            cands.add(f"{a}{sep}{b}")
            cands.add(f"{a.lower()}{sep}{b.lower()}")
            cands.add(f"{a.upper()}{sep}{b.upper()}")

    # --- FAMILIA 3: "Zeroed-out" sobre 91 caracteres ---
    # Poner 0 o . en los no-primos
    for src in [M91, DBBI]:
        # 1-based primes conservados
        z_1b = "".join(ch if (i+1) in PRIMES_24 else "0" for i, ch in enumerate(src))
        dot_1b = "".join(ch if (i+1) in PRIMES_24 else "." for i, ch in enumerate(src))
        cands.add(z_1b); cands.add(z_1b.lower())
        cands.add(dot_1b); cands.add(dot_1b.lower())
        # Inverso: ceros en los primos
        inv_z = "".join("0" if (i+1) in PRIMES_24 else ch for i, ch in enumerate(src))
        cands.add(inv_z); cands.add(inv_z.lower())

    # Máscaras de bits de primalidad (91 bits)
    mask_primes_str = "".join("1" if (i+1) in PRIMES_24 else "0" for i in range(91))
    cands.add(mask_primes_str)
    # En hexadecimal
    mask_hex = hex(int(mask_primes_str, 2))[2:]
    cands.add(mask_hex)
    cands.add("0x" + mask_hex)

    # --- FAMILIA 4: Modulación y Entrelazado de M24 con D24 ---
    # Zip directo M24 con D24
    zip_md24 = "".join(m + d for m, d in zip(m24_1b, d24_1b))
    cands.add(zip_md24)
    cands.add(zip_md24.lower())

    # Vigenère mod 26 entre M24 y D24
    for shift_base in (0, 1):
        v_add = []
        v_sub = []
        for m_ch, d_ch in zip(m24_1b, d24_1b):
            m_v = ord(m_ch) - ord('A')
            d_v = (ord(d_ch) - ord('a')) + shift_base
            v_add.append(chr(ord('A') + (m_v + d_v) % 26))
            v_sub.append(chr(ord('A') + (m_v - d_v) % 26))
        cands.add("".join(v_add)); cands.add("".join(v_add).lower())
        cands.add("".join(v_sub)); cands.add("".join(v_sub).lower())

    # --- FAMILIA 5: Triángulo Superior T_13 = 91 en Tablero 14x14 ---
    # En una cuadrícula 14x14, hay 91 celdas en el triángulo estrictamente superior
    def llenar_triangulo_14x14(payload):
        grid = [["." for _ in range(14)] for _ in range(14)]
        idx = 0
        for r in range(14):
            for c in range(r + 1, 14):
                if idx < len(payload):
                    grid[r][c] = payload[idx]
                    idx += 1
        return grid

    def lecturas_grid_14(grid):
        filas = "".join("".join(r) for r in grid).replace(".", "")
        cols = "".join("".join(grid[r][c] for r in range(14)) for c in range(14)).replace(".", "")
        diags = []
        for d in range(27):
            for r in range(14):
                c = d - r
                if 0 <= c < 14 and grid[r][c] != ".":
                    diags.append(grid[r][c])
        return [filas, cols, "".join(diags)]

    for payload in [M91, DBBI]:
        g = llenar_triangulo_14x14(payload)
        for r_str in lecturas_grid_14(g):
            cands.add(r_str)
            cands.add(r_str.lower())
            cands.add(r_str[::-1])

    # --- FAMILIA 6: Cruce con Constantes Canónicas Primas ---
    consts = ["479484", "484479", "963", "0x750ec", "479", "484", "140", "yellowblueprimes"]
    bases_clave = [m24_1b, d24_1b, y_m, b_m, y_d, b_d]
    for bc in bases_clave:
        for co in consts:
            for sep in ["", " ", "_", "+"]:
                cands.add(f"{bc}{sep}{co}")
                cands.add(f"{co}{sep}{bc}")
                cands.add(f"{bc.lower()}{sep}{co}")

    return sorted(cands)


# ------------------------------------------------------------------------------
# 3. EJECUCIÓN DEL ORÁCULO DE AUDITORÍA
# ------------------------------------------------------------------------------
def ejecutar_auditoria():
    verificar_controles_positivos()

    print("\n[2/4] Generando candidatos de Diseminación de Primos (pi(91)=24)...")
    candidatos_base = construir_candidatos_diseminados()
    print(f"  ✓ Total candidatos base únicos generados: {len(candidatos_base)}")

    # Cargar candados
    p32_raw = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    salph_raw = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())

    # Control plantado en bucle
    planted_pw = b"CONTROL_PLANTADO_EXP666_DISSEMINATION_OK"
    planted_pt = b"GSMG_PLANTED_CONTROL_PAYLOAD_EXP666_EXACTLY_64BYTES_VERIFIED_OK!"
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
    print("\n[4/4] Resultados de la Auditoría Exp 666:")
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
        print("  Ninguna de las proyecciones diseminadas de los 24 primos (pi(91)=24),")
        print("  bipartición amarillo/azul (479/484), zeroed-out ni lecturas del triángulo T_13=91")
        print("  abre directamente ct_p32_trailing.txt o ct_salphaseion.txt.")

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
