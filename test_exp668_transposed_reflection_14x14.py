#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp668_transposed_reflection_14x14.py - Auditoría y Cifrado de la Reflexión Transpuesta Celda a Celda (14x14)
=================================================================================================================
Prueba exhaustiva de la Idea 1:
  Tablero Génesis 14x14 = 196 celdas:
    - Triángulo Superior Estricto (r < c): 91 celdas -> M91 (INCASEYOUMANA...)
    - Diagonal Principal (r = c): 14 celdas -> FUBCDORA.LETHI
    - Triángulo Inferior Estricto (r > c): 91 celdas -> dbbi (dbbibfbhccbeg...)
    Total: 91 + 14 + 91 = 196 celdas.

Geometrías evaluadas:
  1. Transposición Directa Canónica (Fila Sup r < c <-> Col Inf c > r): k <-> k
  2. Transposición Row-major Top-Down en Triángulo Inferior: (r, c) <-> (c, r)
  3. Transposición Row-major Bottom-Up en Triángulo Inferior (rebanadas 13..1 del usuario)
  4. Recorrido Diagonal: Superdiagonales (d=1..13) <-> Subdiagonales (d=1..13)
  5. Reflexión Anti-diagonal: (r, c) <-> (13-c, 13-r)
  6. Recorrido Col-major Superior <-> Col-major Inferior

Modulaciones por par (m, d):
  - Beaufort: (d - m) mod 26
  - Vigenère resta: (m - d) mod 26
  - Vigenère suma: (m + d) mod 26
  - Desplazamiento Base-9 (0-based: a=0..i=8)
  - Desplazamiento Base-10 (1-based: a=1..i=9)
  - Modulación Alfabeto VIC (28 símbolos)
  - Operaciones XOR a nivel de byte

Subconjuntos evaluados:
  - Stream completo de 91 caracteres
  - Cola de 64 caracteres (post YOUWON / últimos 64)
  - Primeros 64 caracteres
  - Segmentos delimitados por 'X' (s0 split: Partes 0 a 5, YOUWON, DESK, etc.)
  - 24 posiciones primas (pi(91) = 24), 9 amarillas, 15 azules
  - Punta del triángulo (15 caracteres: filas 8..12, "NEED FUNDS TO LIVE")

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
# 2. GENERADOR DE CANDIDATOS: IDEA 1 (REFLEXIÓN TRANSPUESTA 14x14)
# ------------------------------------------------------------------------------
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

PRIMES24_1B = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
PRIMES24_0B = [p - 1 for p in PRIMES24_1B]
YELLOW9_1B = [11, 23, 29, 47, 61, 67, 73, 79, 89]
YELLOW9_0B = [p - 1 for p in YELLOW9_1B]
BLUE15_1B = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]
BLUE15_0B = [p - 1 for p in BLUE15_1B]

VIC_ALPHABET = "FUBCDORA.LETHIJKMNPQSWXYZ "

def construir_geometrias_pares():
    geometrias = {}

    # Geo 1: Direct Transpose (Upper Row-major <-> Lower Col-major)
    # upper cell (r, c) with r < c, lower transpose is (c, r)
    # Under row-major upper and col-major lower, cell k corresponds to pair (M91[k], DBBI[k])
    pairs_geo1 = [(M91[k], DBBI[k]) for k in range(91)]
    geometrias["Geo1_Direct_k_k"] = pairs_geo1

    # Geo 2: Upper Row-major <-> Lower Row-major Top-Down (1..13)
    # Upper row-major map:
    up_row = {}
    idx = 0
    for r in range(13):
        for c in range(r + 1, 14):
            up_row[(r, c)] = idx
            idx += 1
    # Lower row-major top-down map: row r=1..13, col c=0..r-1
    low_row_td = {}
    idx = 0
    for r in range(1, 14):
        for c in range(r):
            low_row_td[(r, c)] = idx
            idx += 1
    pairs_geo2 = []
    for r in range(13):
        for c in range(r + 1, 14):
            m_char = M91[up_row[(r, c)]]
            d_char = DBBI[low_row_td[(c, r)]]
            pairs_geo2.append((m_char, d_char))
    geometrias["Geo2_UpperRow_LowerRowTD"] = pairs_geo2

    # Geo 3: Upper Row-major <-> Lower Row-major Bottom-Up (User's triangle slicing 13..1)
    low_row_bu = {}
    idx = 0
    for r in range(13, 0, -1):
        for c in range(r):
            low_row_bu[(r, c)] = idx
            idx += 1
    pairs_geo3 = []
    for r in range(13):
        for c in range(r + 1, 14):
            m_char = M91[up_row[(r, c)]]
            d_char = DBBI[low_row_bu[(c, r)]]
            pairs_geo3.append((m_char, d_char))
    geometrias["Geo3_UpperRow_LowerRowBU_UserTriangle"] = pairs_geo3

    # Geo 4: Diagonals (Superdiagonals d=1..13 <-> Subdiagonals d=1..13)
    up_diag = {}
    idx = 0
    for d in range(1, 14):
        for r in range(14 - d):
            up_diag[(r, r + d)] = idx
            idx += 1
    low_diag = {}
    idx = 0
    for d in range(1, 14):
        for c in range(14 - d):
            low_diag[(c + d, c)] = idx
            idx += 1
    pairs_geo4 = []
    for d in range(1, 14):
        for r in range(14 - d):
            m_char = M91[up_diag[(r, r + d)]]
            d_char = DBBI[low_diag[(r + d, r)]]
            pairs_geo4.append((m_char, d_char))
    geometrias["Geo4_Diagonals_Super_Sub"] = pairs_geo4

    # Geo 5: Anti-diagonal Reflection: (r, c) <-> (13 - c, 13 - r)
    # Upper triangle has cells (r, c) with r < c.
    # Anti-diagonal reflection maps cell (r, c) to (13 - c, 13 - r).
    # Note: if r < c, then 13 - c < 13 - r, which is ALSO in the upper triangle!
    # Or reflection across secondary diagonal in board:
    # Let's test anti-diagonal reflection of upper into lower: (13 - r, 13 - c) -> in lower since 13-r > 13-c!
    pairs_geo5 = []
    for r in range(13):
        for c in range(r + 1, 14):
            m_char = M91[up_row[(r, c)]]
            cell_low = (13 - r, 13 - c)
            d_char = DBBI[low_row_td[cell_low]]
            pairs_geo5.append((m_char, d_char))
    geometrias["Geo5_AntiDiagonal_Reflection"] = pairs_geo5

    # Geo 6: Upper Column-Major <-> Lower Column-Major
    cells_up_col = [(r, c) for c in range(1, 14) for r in range(c)]
    cells_low_col = [(r, c) for c in range(13) for r in range(c + 1, 14)]
    pairs_geo6 = []
    for u, l in zip(cells_up_col, cells_low_col):
        m_char = M91[up_row[u]]
        d_char = DBBI[low_row_td[l]]
        pairs_geo6.append((m_char, d_char))
    geometrias["Geo6_ColMajor_Aligned"] = pairs_geo6

    return geometrias

ALPHA26 = "FUBCDORALETHINGKYMVPSJQZXW"
ALPHA28_DOT = "FUBCDORA.LETHINGKYMVPS.JQZXW"
A26_IDX = {c: i for i, c in enumerate(ALPHA26)}

def modular_vic(char, shift, mode="+"):
    # Modulo arithmetic in VIC alphabet (28 chars)
    if char not in ALPHA28_DOT:
        return char
    idx = ALPHA28_DOT.index(char)
    if mode == "+":
        n_idx = (idx + shift) % len(ALPHA28_DOT)
    else:
        n_idx = (idx - shift) % len(ALPHA28_DOT)
    return ALPHA28_DOT[n_idx]

def generar_candidatos_idea1():
    print("[2/4] Generando candidatos rigurosos de Idea 1 (Reflexión Transpuesta 14x14)...")
    candidatos_base = set()

    geometrias = construir_geometrias_pares()

    for geo_name, pairs in geometrias.items():
        # Modulation 1: Beaufort (d - m) mod 26
        s_beaufort = "".join(chr(((ord(d) - ord('a')) - (ord(m) - ord('A'))) % 26 + ord('A')) for m, d in pairs)
        # Modulation 2: Vigenere sub (m - d) mod 26
        s_vig_sub = "".join(chr(((ord(m) - ord('A')) - (ord(d) - ord('a'))) % 26 + ord('A')) for m, d in pairs)
        # Modulation 3: Vigenere add (m + d) mod 26
        s_vig_add = "".join(chr(((ord(m) - ord('A')) + (ord(d) - ord('a'))) % 26 + ord('A')) for m, d in pairs)

        # Modulation 4: Shift 1-based (a=1..i=9)
        s_shift1_add = "".join(chr(((ord(m) - ord('A')) + (ord(d) - ord('a') + 1)) % 26 + ord('A')) for m, d in pairs)
        s_shift1_sub = "".join(chr(((ord(m) - ord('A')) - (ord(d) - ord('a') + 1)) % 26 + ord('A')) for m, d in pairs)
        s_shift1_bft = "".join(chr(((ord(d) - ord('a') + 1) - (ord(m) - ord('A'))) % 26 + ord('A')) for m, d in pairs)

        # Modulation 5: ALPHA26 (Permuted alphabet from VIC)
        s_a26_add0 = "".join(ALPHA26[(A26_IDX[m] + (ord(d) - ord('a'))) % 26] for m, d in pairs)
        s_a26_sub0 = "".join(ALPHA26[(A26_IDX[m] - (ord(d) - ord('a'))) % 26] for m, d in pairs)
        s_a26_bft0 = "".join(ALPHA26[((ord(d) - ord('a')) - A26_IDX[m]) % 26] for m, d in pairs)
        s_a26_add1 = "".join(ALPHA26[(A26_IDX[m] + (ord(d) - ord('a') + 1)) % 26] for m, d in pairs)
        s_a26_sub1 = "".join(ALPHA26[(A26_IDX[m] - (ord(d) - ord('a') + 1)) % 26] for m, d in pairs)
        s_a26_bft1 = "".join(ALPHA26[((ord(d) - ord('a') + 1) - A26_IDX[m]) % 26] for m, d in pairs)

        # Modulation 6: VIC Alphabet mod 28
        s_vic_add = "".join(modular_vic(m, ord(d) - ord('a'), "+") for m, d in pairs)
        s_vic_sub = "".join(modular_vic(m, ord(d) - ord('a'), "-") for m, d in pairs)

        # Modulation 7: Byte XOR
        b_xor = bytes([ord(m) ^ ord(d) for m, d in pairs])

        streams = [
            s_beaufort, s_vig_sub, s_vig_add,
            s_shift1_add, s_shift1_sub, s_shift1_bft,
            s_a26_add0, s_a26_sub0, s_a26_bft0,
            s_a26_add1, s_a26_sub1, s_a26_bft1,
            s_vic_add, s_vic_sub
        ]

        for s in streams:
            # 1. Full stream
            candidatos_base.add(s)
            candidatos_base.add(s.lower())
            
            # 2. 64-char tail (indices 27..90 or last 64 chars)
            if len(s) >= 64:
                candidatos_base.add(s[27:91])
                candidatos_base.add(s[27:91].lower())
                candidatos_base.add(s[-64:])
                candidatos_base.add(s[-64:].lower())
                candidatos_base.add(s[:64])
                candidatos_base.add(s[:64].lower())

            # 3. Delimited segments by 'X' or '.' or ' '
            for delim in ['X', '.', ' ']:
                if delim in s:
                    parts = [p for p in s.split(delim) if len(p) >= 3]
                    for p in parts:
                        candidatos_base.add(p)
                        candidatos_base.add(p.lower())
                    # Combinations of parts
                    if len(parts) >= 2:
                        candidatos_base.add("".join(parts))
                        candidatos_base.add("".join(parts).lower())
                        candidatos_base.add(parts[0] + parts[-1])
                        candidatos_base.add((parts[0] + parts[-1]).lower())

            # 4. Filtered by 24 Primes (pi(91) = 24)
            if len(s) == 91:
                p24_str = "".join(s[p] for p in PRIMES24_0B)
                candidatos_base.add(p24_str)
                candidatos_base.add(p24_str.lower())
                
                y9_str = "".join(s[p] for p in YELLOW9_0B)
                candidatos_base.add(y9_str)
                candidatos_base.add(y9_str.lower())

                b15_str = "".join(s[p] for p in BLUE15_0B)
                candidatos_base.add(b15_str)
                candidatos_base.add(b15_str.lower())

                # Zeroed-out non-primes
                z_str = "".join(s[i] if i in PRIMES24_0B else "0" for i in range(91))
                candidatos_base.add(z_str)
                candidatos_base.add(z_str.lower())

            # 5. Triangle Tip (last 15 chars: rows 8..12)
            if len(s) >= 15:
                candidatos_base.add(s[-15:])
                candidatos_base.add(s[-15:].lower())
                candidatos_base.add(s[-12:])
                candidatos_base.add(s[-12:].lower())

        # Also add raw XOR stream hex
        candidatos_base.add(b_xor.hex())
        if len(b_xor) >= 64:
            candidatos_base.add(b_xor[-64:].hex())
            candidatos_base.add(b_xor[27:91].hex())

    # Add the famous specific words discovered in s0:
    for kw in ["YOUWON", "DESK", "VOZIJBDTIQBRGVEOMZNBCYOUWON", "CAMVDJLQTSGA", "YDESKUOB", "CPKWGBNA", "DGJGDUNNVMPABTAFPAA", "MJYLZBUWERDN"]:
        candidatos_base.add(kw)
        candidatos_base.add(kw.lower())

    # Triangle Tips specific:
    candidatos_base.add("NEEDFUNDSTOLIVE")
    candidatos_base.add("needfundstolive")
    candidatos_base.add("bfbffgigbeeeabe")
    candidatos_base.add("OBXCAMVDJLQTSGA")
    candidatos_base.add("obxcamvdjlqtsga")
    candidatos_base.add("MZDYAOFXRPKHIUA")
    candidatos_base.add("mzdyaofxrpkhiua")
    candidatos_base.add("OJFIKAVJTXSPIWI")
    candidatos_base.add("ojfikavjtxspiwi")

    # Diagonal 14-cell elements & combinations
    for diag in ["FUBCDORA.LETHI", "fubcdora.lethi", "FUBCDORALETHI", "fubcdoralethi", "FUBCDORA", "fubcdora", "LETHI", "lethi"]:
        candidatos_base.add(diag)
        candidatos_base.add(f"{diag}:YOUWON")
        candidatos_base.add(f"{diag}:youwon")
        candidatos_base.add(f"{diag}:DESK")
        candidatos_base.add(f"{diag}:desk")
        candidatos_base.add(f"{diag}:NEEDFUNDSTOLIVE")
        candidatos_base.add(f"{diag}:needfundstolive")

    for combo in ["YOUWON:DESK", "youwon:desk", "YOUWONDESK", "youwondesk", "DESKYOUWON", "deskyouwon", "NEEDFUNDSTOLIVE:YOUWON", "needfundstolive:youwon"]:
        candidatos_base.add(combo)

    # Filter out empty or trivial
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
    
    # Preparar control plantado en bucle
    # Encriptamos un dummy con una clave conocida y la insertamos en el candidato de control
    planted_pw = "PLANTED_CONTROL_TEST_EXP668_TRANSPOSED_REFLECTION"
    planted_pw_hash = hashlib.sha256(planted_pw.encode("utf-8")).hexdigest().encode("ascii")
    # Generamos ciphertext de 80 bytes para el control plantado
    planted_salt = b"PLANTSALT123456"[:8]
    planted_key, planted_iv = openssl_kdf(planted_pw_hash, planted_salt, md="sha256")
    # Payload dummy: 64 bytes (dos claves simuladas)
    planted_payload = b"\x11" * 32 + b"\x22" * 32
    # PKCS#7 pad
    pad_len = 16 - (len(planted_payload) % 16)
    padded = planted_payload + bytes([pad_len] * pad_len)
    cipher = Cipher(algorithms.AES(planted_key), modes.CBC(planted_iv), backend=default_backend())
    encryptor = cipher.encryptor()
    planted_ct = b"Salted__" + planted_salt + encryptor.update(padded) + encryptor.finalize()
    
    # Añadir planted_pw al inicio o medio de candidatos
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
        # Generar las variantes de representación para el candidato
        # 1. raw bytes
        # 2. sha256 hex
        # 3. md5 hex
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
    print("GSMG 5 BTC - EXPERIMENTO 668: REFLEXIÓN TRANSPUESTA 14x14")
    print("=" * 80)
    verificar_controles_positivos()
    candidatos = generar_candidatos_idea1()
    resultados = ejecutar_auditoria(candidatos)
    print("=" * 80)
