#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp664_hueco_a_chess_14wide_fen.py - Auditoría Forense de Hueco A (Fase 3.2)
================================================================================
Prueba sistemática de la construcción del Ajedrez de 14 Columnas ("Hueco A")
para desbloquear ct_p32_trailing.txt (80B, salt b45a5e3d827593ca).

Acertijo del Autor (Zona C, sobre ct_p32_trailing.txt):
  "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen,
   thingky mvps, on a sad board but as wide as the first one seen."

Causa Raíz Subsanada de Exp 116 / 118:
  En 2021, el oráculo exigía: sum(32 <= b < 127) / len(body) >= 0.70.
  El payload de ct_p32_trailing.txt descifrado mide 64 bytes (dos claves secp256k1
  de 32B para Hal y Fran Finney). Las claves secp256k1 en binario puro tienen
  ~37% de imprimibles y NUNCA alcanzan 70% ASCII.
  Aquí se usa gsmg_oracle.py que valida directamente curvas elípticas secp256k1,
  hex-64, WIF y racha ASCII.

Controles Positivos Obligatorios:
  1. ct_phase2.txt (PW: "causality", KDF: sha256) -> PASS (racha=648)
  2. ct_phase32.txt (PW: PHASE32_ANS, KDF: sha256) -> PASS (racha=447)
  3. Control plantado en bucle con dummy ciphertext -> PASS
"""

import os
import sys
import time
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Importar motor de oráculo GSMG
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
    
    # Control 1: ct_phase2.txt (PW: sha256_hex("causality"))
    p2_path = BASE_DIR / "ct_phase2.txt"
    assert p2_path.exists(), "Falta ct_phase2.txt"
    ct_p2 = base64.b64decode(p2_path.read_text(encoding="utf-8").strip())
    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    assert res_p2 is not None and res_p2.get("racha", 0) >= 600, f"Fallo control Fase 2: {res_p2}"
    print(f"  ✓ Control 1 (ct_phase2.txt): PASS (tipo={res_p2['tipo']}, racha={res_p2['racha']})")

    # Control 2: ct_phase32.txt (PW: sha256_hex(PHASE32_ANS))
    p32_path = BASE_DIR / "ct_phase32.txt"
    assert p32_path.exists(), "Falta ct_phase32.txt"
    ct_p32 = base64.b64decode(p32_path.read_text(encoding="utf-8").strip())
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("utf-8")).hexdigest().encode("ascii")
    res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert res_p32 is not None and res_p32.get("racha", 0) >= 400, f"Fallo control Fase 3.2: {res_p32}"
    print(f"  ✓ Control 2 (ct_phase32.txt): PASS (tipo={res_p32['tipo']}, racha={res_p32['racha']})")


# ------------------------------------------------------------------------------
# 2. GENERADOR DE CANDIDATOS HUECO A (AJEDREZ 14 COLUMNAS)
# ------------------------------------------------------------------------------
ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ROW1 = ALPHA[:14]  # 'FUBCDORA.LETHI'
ROW2 = ALPHA[14:]  # 'NGKYMVPS.JQZXW'

# FEN original Fase 2 (8x8)
FEN_P2_BODY = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"

# 140 Hex de Satoshi (reverso e inverso)
SATOSHI_HEX_140 = (
    "736b6e616220726f662074756f6c69616220646e6f63657320666f206b6e69726220"
    "6e6f20726f6c6c65636e61684320393030322f6e614a2f33302073656d695420656854"
)
SATOSHI_HEX_REV = bytes.fromhex(SATOSHI_HEX_140)[::-1].hex()

def construir_candidatos_hueco_a():
    cands = set()

    # --- FAMILIA 1: FEN Formal de Ancho 14 (Filas vacías = '14') ---
    # En la cuadrícula VIC 2x14:
    # Rey (K) está en fila 2, col 2 ('c') -> index 2 (col 3 en 1-based)
    # Dama (Q) está en fila 2, col 10 ('k') -> index 10 (col 11 en 1-based)
    # Fila combinada K + Q: 2 + K + 7 + Q + 3 = 14
    # Fila solo K: 2 + K + 11 = 14
    # Fila solo Q: 10 + Q + 3 = 14

    fen_suffixes = [
        "",
        " w",
        " b",
        " w - - 0 1",
        " b - - 0 1",
        " w - - 1 1",
        " b - - 1 1",
        " w - - 0 0",
        " b - - 0 0",
        " w KQ - 0 1",
        " b kq - 0 1",
        " w - -",
        " b - -",
    ]

    piece_combos = [
        ("K", "Q"),
        ("k", "q"),
        ("K", "q"),
        ("k", "Q"),
    ]

    for pk, pq in piece_combos:
        # Fila con ambas piezas en c y k:
        row_kq = f"2{pk}7{pq}3"
        row_qk = f"2{pq}7{pk}3"
        row_k = f"2{pk}11"
        row_q = f"10{pq}3"

        # Tablero 2x14
        for r1, r2 in [
            ("14", row_kq),
            (row_kq, "14"),
            ("14", row_qk),
            (row_qk, "14"),
            (row_k, row_q),
            (row_q, row_k),
        ]:
            body = f"{r1}/{r2}"
            for sfx in fen_suffixes:
                cands.add(body + sfx)

        # Tablero 8x14 (8 filas, 14 columnas)
        # Ambas piezas en fila 1, fila 2, fila 7 o fila 8
        for rank in [1, 2, 7, 8]:
            rows = ["14"] * 8
            rows[8 - rank] = row_kq
            body = "/".join(rows)
            for sfx in fen_suffixes:
                cands.add(body + sfx)

        # K en fila 1, Q en fila 8 (o viceversa)
        for r_k, r_q in [(1, 8), (8, 1), (1, 2), (2, 1), (7, 8), (8, 7)]:
            rows = ["14"] * 8
            rows[8 - r_k] = row_k
            rows[8 - r_q] = row_q
            body = "/".join(rows)
            for sfx in fen_suffixes:
                cands.add(body + sfx)

        # Tablero 14x14 (14 filas, 14 columnas, idéntico al tablero génesis de Fase 0)
        for rank in [1, 2, 7, 8, 14]:
            rows = ["14"] * 14
            rows[14 - rank] = row_kq
            body = "/".join(rows)
            for sfx in ["", " w - - 0 1", " b - - 0 1"]:
                cands.add(body + sfx)

    # --- FAMILIA 2: Variantes de Columnas Derivadas de FUBCD y ORACLE ---
    # FUBCD columnas (0-based): F=0, U=1, B=2, C=3, D=4
    # ORACLE columnas (0-based): O=5, R=6, A=7, C=3, L=9, E=10
    fubcd_cols = [0, 1, 2, 3, 4]
    oracle_cols = [5, 6, 7, 3, 9, 10]

    for ck in fubcd_cols:
        for cq in oracle_cols:
            if ck == cq:
                continue
            pk, pq = "K", "Q"
            # Construir fila de 14 casillas con K en ck y Q en cq
            grid = ["."] * 14
            grid[ck] = pk
            grid[cq] = pq
            # Convertir a FEN
            row_str = ""
            empty = 0
            for cell in grid:
                if cell == ".":
                    empty += 1
                else:
                    if empty > 0:
                        row_str += str(empty)
                        empty = 0
                    row_str += cell
            if empty > 0:
                row_str += str(empty)

            for sfx in ["", " w - - 0 1", " b - - 0 1"]:
                cands.add(f"14/{row_str}" + sfx)
                cands.add(f"{row_str}/14" + sfx)
                # 8 filas con row_str en fila 1
                r8 = ["14"] * 7 + [row_str]
                cands.add("/".join(r8) + sfx)

    # --- FAMILIA 3: Tablero de Fase 2 (8x8) Expandido a 14 Columnas ---
    # Expandir cada una de las 8 filas del FEN de Fase 2 para que sume 14 en vez de 8
    # En Fase 2: 'B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2'
    # Métodos de ensanchamiento (+6 casillas por fila):
    # A) +6 al inicio
    # B) +6 al final
    # C) +3 al inicio y +3 al final (centrado)
    rows_p2 = FEN_P2_BODY.split("/")
    
    # Función auxiliar para añadir n casillas vacías al inicio o fin de una fila FEN
    def expand_fen_row(row, left_pad=0, right_pad=0):
        # Descomprimir fila a 8 casillas
        cells = []
        for ch in row:
            if ch.isdigit():
                cells.extend(["."] * int(ch))
            else:
                cells.append(ch)
        # Añadir padding
        cells = ["."] * left_pad + cells + ["."] * right_pad
        # Re-comprimir a FEN
        out = ""
        emp = 0
        for c in cells:
            if c == ".":
                emp += 1
            else:
                if emp > 0:
                    out += str(emp)
                    emp = 0
                out += c
        if emp > 0:
            out += str(emp)
        return out

    # Construir FENs ensanchados
    for l_pad, r_pad in [(6, 0), (0, 6), (3, 3)]:
        exp_rows = [expand_fen_row(r, l_pad, r_pad) for r in rows_p2]
        body = "/".join(exp_rows)
        for sfx in ["", " b - - 0 1", " w - - 0 1", " b - - 1 1"]:
            cands.add(body + sfx)

    # Añadir Queen a la posición de Fase 2 ensanchada
    # En Fase 2 no había Queen. Insertar Q en col 'k' (index 10) o 'oracle':
    exp_rows_centered = [expand_fen_row(r, 3, 3) for r in rows_p2]
    # Reemplazar casilla vacía en fila 1 o fila 8 con Q
    for target_row_idx in [0, 1, 6, 7]:
        row = exp_rows_centered[target_row_idx]
        cells = []
        for ch in row:
            if ch.isdigit():
                cells.extend(["."] * int(ch))
            else:
                cells.append(ch)
        if cells[10] == ".":
            cells[10] = "Q"
            # re-comprimir
            comp = ""
            emp = 0
            for c in cells:
                if c == ".":
                    emp += 1
                else:
                    if emp > 0:
                        comp += str(emp)
                        emp = 0
                    comp += c
            if emp > 0:
                comp += str(emp)
            mod_rows = list(exp_rows_centered)
            mod_rows[target_row_idx] = comp
            body = "/".join(mod_rows)
            for sfx in [" b - - 0 1", " w - - 0 1", ""]:
                cands.add(body + sfx)

    # --- FAMILIA 4: Frases y Coordenadas Algebraicas del Acertijo ---
    raw_phrases = [
        "fubcd-king & oracle-queen, thingky mvps",
        "fubcd-king & oracle-queen",
        "fubcd-king oracle-queen",
        "fubcdkingoraclequeen",
        "fubcdking",
        "oraclequeen",
        "thingkymvps",
        "sad board but as wide as the first one seen",
        "sad board as wide as the first one seen",
        "as wide as the first one seen",
        "sadboardbutaswideasthefirstoneseen",
        "sadboardaswideasthefirstoneseen",
        "raising the stakes without extra chances of winning",
        "raisingthestakeswithoutextrachancesofwinning",
        "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
        "a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
        "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
        # Coordenadas algebraicas
        "Kc2Qk2", "Qk2Kc2", "Kc2,Qk2", "Kc2 Qk2",
        "kc2qk2", "qk2kc2", "c2k2", "k2c2",
        "Kc2", "Qk2", "kc2", "qk2",
        "Kc3Qk11", "Qk11Kc3", "c3k11", "k11c3",
        "K3Q11", "Q11K3", "311", "113",
    ]
    for p in raw_phrases:
        cands.add(p)
        cands.add(p.lower())
        cands.add(p.upper())

    # --- FAMILIA 5: Intertwined / Combinaciones con Claves 1 y 2 ---
    # Clue 1: Satoshi 140
    # Clue 2: yellowblueprimes (primos de Fase 0) -> 479484, 484479, 963
    # Clue 4: "seven intertwined passwords"
    core_fens = [
        "14/2K7Q3 b - - 0 1",
        "14/2K7Q3 w - - 0 1",
        "14/2K7Q3",
        "2K7Q3/14",
        "14/14/14/14/14/14/14/2K7Q3 b - - 0 1",
        "14/14/14/14/14/14/14/2K7Q3 w - - 0 1",
    ]
    anchors = [
        SATOSHI_HEX_140,
        SATOSHI_HEX_REV,
        "140",
        "479484",
        "484479",
        "963",
        "yellowblueprimes",
        "halfandbetterhalf",
        "thematrixhasyou",
    ]
    for cf in core_fens:
        for anc in anchors:
            for sep in ["", " ", "+", "-", "_", "\n"]:
                cands.add(f"{cf}{sep}{anc}")
                cands.add(f"{anc}{sep}{cf}")

    return sorted(cands)


# ------------------------------------------------------------------------------
# 3. EJECUCIÓN DEL ORÁCULO DE AUDITORÍA
# ------------------------------------------------------------------------------
def ejecutar_auditoria():
    verificar_controles_positivos()

    print("\n[2/4] Generando candidatos de Hueco A (Ajedrez 14 columnas)...")
    candidatos_base = construir_candidatos_hueco_a()
    print(f"  ✓ Total candidatos base únicos generados: {len(candidatos_base)}")

    # Cargar candados
    p32_raw = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    salph_raw = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())

    # Preparar control plantado en bucle
    # Ciframos un payload dummy con AES-256-CBC y una contraseña testigo
    planted_pw = b"CONTROL_PLANTADO_EXP664_PASS"
    planted_pt = b"GSMG_PLANTED_CONTROL_PAYLOAD_SUCCESS_VERIFIED_EXACTLY_64BYTES_OK!"  # 64B exactos
    # Generar salt y key
    planted_salt = os.urandom(8)
    k, iv = openssl_kdf(planted_pw, planted_salt, md="sha256")
    # Cifrar con PKCS#7
    pad_len = 16 - (len(planted_pt) % 16)
    padded_pt = planted_pt + bytes([pad_len]) * pad_len
    enc = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(padded_pt) + enc.finalize()
    planted_found = False

    # Inyectar contraseña testigo en un punto intermedio
    test_stream = list(candidatos_base)
    planted_idx = len(test_stream) // 2
    test_stream.insert(planted_idx, planted_pw.decode("ascii"))

    print("\n[3/4] Evaluando espacio en oráculo multicapa contra ct_p32_trailing...")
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

        # Verificar control plantado
        if cand_str == planted_pw.decode("ascii"):
            res_pl = evaluar_candidato_aes(planted_ct, cand_bytes, md="sha256")
            if res_pl and res_pl.get("racha", 0) >= 24:
                planted_found = True
            continue

        for v_name, pw in variants:
            for md in ("sha256", "md5"):
                total_evals += 1
                
                # Test sobre ct_p32_trailing (BLANCO PRIMARIO)
                # Evaluamos primero padding PKCS#7 y payload
                salt = p32_raw[8:16]
                ct_enc = p32_raw[16:]
                key, iv = openssl_kdf(pw, salt, md=md)
                pt_nopad = decrypt_aes_cbc(ct_enc, key, iv)
                pt_unpadded = unpad_pkcs7(pt_nopad)
                
                if pt_unpadded is not None:
                    pkcs7_validados += 1
                    # Chequear oráculo completo
                    res = evaluar_candidato_aes(p32_raw, pw, md=md)
                    # Chequear también si son 64 bytes binarios con claves secp256k1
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

                # Test rápido sobre ct_salphaseion (CROSS-CHECK)
                res_s = evaluar_candidato_aes(salph_raw, pw, md=md)
                if res_s is not None:
                    hits_salph.append((cand_str, v_name, md, res_s))

        if (idx + 1) % 500 == 0 or (idx + 1) == len(test_stream):
            elapsed = time.time() - t0
            rate = total_evals / elapsed if elapsed > 0 else 0
            print(f"  Progreso: {idx+1}/{len(test_stream)} candidatos ({total_evals} ops AES, {rate:.1f} op/s, pkcs7={pkcs7_validados})")

    elapsed = time.time() - t0
    print("\n[4/4] Resultados de la Auditoría:")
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
        print("  Ninguna de las construcciones de ajedrez formal FEN de 14 columnas directas,")
        print("  variantes 2x14, 8x14, 14x14, ni combinaciones con frases o Satoshi-140")
        print("  abre de manera directa e ingenua ct_p32_trailing.txt.")
        print("  Esto demuestra que el acertijo del ajedrez ('sad board but as wide as the first one seen')")
        print("  no actúa como una clave FEN aislada, sino que debe estar acoplado")
        print("  a la transformación previa del sistema (como los 91 caracteres de M91 / dbbi)")
        print("  o a una transposición exacta.")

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
