#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp667_sopa_salphaseion_shabef_cmd.py - Auditoría de la Sopa SalPhaseIon
=============================================================================
Prueba sistemática de los comandos de la Sopa SalPhaseIon (Estación E):
  - shabef ("SHA before...")
  - ourfirsthintisyourlastcommand
  - enter (abba2 incrustado entre H1 y H2 del blob)
  - thispassword (CFOB)
  - lastwordsbeforearchichoice (AGDA)
  - shabefanstoo ("SHA before answer too")

Evaluado simultáneamente sobre los dos candados gemelos de 80 bytes:
  1. ct_salphaseion.txt (salt 3ab585348552415d, 80B CT -> 64B útil)
  2. ct_p32_trailing.txt (salt b45a5e3d827593ca, 80B CT -> 64B útil)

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
# 2. GENERADOR DE CANDIDATOS DE LA SOPA SALPHASEION
# ------------------------------------------------------------------------------
MSL = "6108766549978798108108736759668"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

FIRST_HINTS = [
    "theseedisplanted",
    "the seed is planted",
    "HASHTHETEXT",
    "hashthetext",
    "followthewhiterabbit",
    "follow the white rabbit",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "warning logic can you dig it",
    "warninglogiccanyoudigit",
    "theseedisplantedwhenoppositesattract",
    "oppositesattract",
    "89727c59a35e4e8992ad81b08b8b09335a11c8282361cf6f3ff0741e053f3e23", # Hash URL de SalPhaseIon
]

LAST_WORDS = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "ciao bella",
    "theone",
    "the one",
    "therearetwodoors",
    "theproblemischoice",
    "choice",
    "worthhundredfourty",
    "hundredfourty",
    "140",
    "oneforonefourforone",
    "yourselfself",
    "extinction",
]

SOUP_TOKENS = [
    "thispassword",
    "enter",
    "shabef",
    "shabefanstoo",
    "ourfirsthintisyourlastcommand",
    "lastwordsbeforearchichoice",
    "salphaseion",
    "halfandbetterhalf",
]

def construir_candidatos_sopa():
    cands = set()

    # --- FAMILIA 1: Tokens atómicos y frases clave ---
    for token_list in [FIRST_HINTS, LAST_WORDS, SOUP_TOKENS]:
        for t in token_list:
            cands.add(t)
            cands.add(t.lower())
            cands.add(t.upper())

    # --- FAMILIA 2: Cruces "Our First Hint is Your Last Command" ---
    for hint in FIRST_HINTS:
        # Pistas directas + enter
        for sep in ["", " ", "\n", "\r\n"]:
            cands.add(f"{hint}{sep}enter")
            cands.add(f"enter{sep}{hint}")
            cands.add(f"{hint}{sep}") # con retorno de carro
        # Pistas con shabef
        cands.add(f"shabef{hint}")
        cands.add(f"shabef {hint}")
        cands.add(f"{hint}shabef")
        # Doble shabef con anstoo
        cands.add(f"shabef{hint}shabefanstoo")
        cands.add(f"shabef {hint} shabef anstoo")

    # --- FAMILIA 3: Cruces AGDA (Last Words) + CFOB (This Password) + Enter ---
    for lw in LAST_WORDS:
        for pw_kw in ["thispassword", ""]:
            for ent_kw in ["enter", ""]:
                items = [x for x in [lw, pw_kw, ent_kw] if x]
                if items:
                    for sep in ["", " ", "_", "+", "\n"]:
                        cands.add(sep.join(items))
                        cands.add(sep.join(reversed(items)))

    # --- FAMILIA 4: Receta 3 Ingredientes (YBP + MSL + LW) con variaciones de sopa ---
    ybp_bases = ["479484", "484479", "963", "yellowblueprimes"]
    for ybp in ybp_bases:
        for lw in ["ciaobellao", "140", "theone", "therearetwodoors"]:
            for sep in ["", " ", "+"]:
                # [YBP][MSL][LW]
                cands.add(f"{ybp}{sep}{MSL}{sep}{lw}")
                cands.add(f"{lw}{sep}{MSL}{sep}{ybp}")
                cands.add(f"{ybp}{sep}{DBBI}{sep}{lw}")

    # --- FAMILIA 5: Hashes SHA-256 ("shabef") de los candidatos ---
    # En OpenSSL, "shabef" significa calcular sha256hex o sha256raw
    base_snapshot = list(cands)
    for s in base_snapshot:
        b = s.encode("utf-8")
        h_hex = hashlib.sha256(b).hexdigest()
        cands.add(h_hex)
        # sha256 doble
        h_double = hashlib.sha256(h_hex.encode("ascii")).hexdigest()
        cands.add(h_double)

    return sorted(cands)


# ------------------------------------------------------------------------------
# 3. EJECUCIÓN DEL ORÁCULO DE AUDITORÍA
# ------------------------------------------------------------------------------
def ejecutar_auditoria():
    verificar_controles_positivos()

    print("\n[2/4] Generando candidatos de la Sopa SalPhaseIon...")
    candidatos_base = construir_candidatos_sopa()
    print(f"  ✓ Total candidatos base únicos generados: {len(candidatos_base)}")

    # Cargar los DOS candados gemelos de 80 bytes
    salph_raw = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())
    p32_raw = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())

    # Control plantado en bucle
    planted_pw = b"CONTROL_PLANTADO_EXP667_SOPA_OK"
    planted_pt = b"GSMG_PLANTED_CONTROL_PAYLOAD_EXP667_EXACTLY_64BYTES_VERIFIED_OK!"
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

    print("\n[3/4] Evaluando espacio en oráculo multicapa contra ct_salphaseion y ct_p32_trailing...")
    total_evals = 0
    hits_salph = []
    hits_p32 = []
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

                # 1. Test sobre ct_salphaseion.txt (BLANCO PRIMARIO DE LA SOPA)
                salt_s = salph_raw[8:16]
                ct_enc_s = salph_raw[16:]
                key_s, iv_s = openssl_kdf(pw, salt_s, md=md)
                pt_nopad_s = decrypt_aes_cbc(ct_enc_s, key_s, iv_s)
                pt_unpadded_s = unpad_pkcs7(pt_nopad_s)

                if pt_unpadded_s is not None:
                    pkcs7_validados += 1
                    res_s = evaluar_candidato_aes(salph_raw, pw, md=md)
                    is_prize_h, _ = check_secp256k1_privkey(pt_unpadded_s[:32])
                    is_prize_l, _ = check_secp256k1_privkey(pt_unpadded_s[32:64]) if len(pt_unpadded_s) >= 64 else (False, None)
                    r_asc_s = racha_imprimible(pt_unpadded_s)

                    if res_s is not None or is_prize_h or is_prize_l or r_asc_s >= 16:
                        hits_salph.append({
                            "passphrase": cand_str,
                            "variant": v_name,
                            "kdf": md,
                            "res": res_s,
                            "is_prize_half": is_prize_h,
                            "is_prize_lucy": is_prize_l,
                            "len": len(pt_unpadded_s),
                            "racha": r_asc_s,
                            "head_hex": pt_unpadded_s[:16].hex()
                        })

                # 2. Test cruzado sobre ct_p32_trailing.txt (CANDADO GEMELO)
                salt_p = p32_raw[8:16]
                ct_enc_p = p32_raw[16:]
                key_p, iv_p = openssl_kdf(pw, salt_p, md=md)
                pt_nopad_p = decrypt_aes_cbc(ct_enc_p, key_p, iv_p)
                pt_unpadded_p = unpad_pkcs7(pt_nopad_p)

                if pt_unpadded_p is not None:
                    res_p = evaluar_candidato_aes(p32_raw, pw, md=md)
                    is_prize_h, _ = check_secp256k1_privkey(pt_unpadded_p[:32])
                    is_prize_l, _ = check_secp256k1_privkey(pt_unpadded_p[32:64]) if len(pt_unpadded_p) >= 64 else (False, None)
                    r_asc_p = racha_imprimible(pt_unpadded_p)

                    if res_p is not None or is_prize_h or is_prize_l or r_asc_p >= 16:
                        hits_p32.append({
                            "passphrase": cand_str,
                            "variant": v_name,
                            "kdf": md,
                            "res": res_p,
                            "is_prize_half": is_prize_h,
                            "is_prize_lucy": is_prize_l,
                            "len": len(pt_unpadded_p),
                            "racha": r_asc_p,
                            "head_hex": pt_unpadded_p[:16].hex()
                        })

        if (idx + 1) % 500 == 0 or (idx + 1) == len(test_stream):
            elapsed = time.time() - t0
            rate = total_evals / elapsed if elapsed > 0 else 0
            print(f"  Progreso: {idx+1}/{len(test_stream)} candidatos ({total_evals} ops AES, {rate:.1f} op/s, pkcs7={pkcs7_validados})")

    elapsed = time.time() - t0
    print("\n[4/4] Resultados de la Auditoría Exp 667:")
    print(f"  - Tiempo total: {elapsed:.2f} s ({total_evals} evaluaciones AES completadas)")
    print(f"  - Control plantado en bucle: {'PASS (Detectado en idx ' + str(planted_idx) + ')' if planted_found else 'FAIL'}")
    assert planted_found, "¡El control plantado en bucle FALLÓ! El oráculo tiene falsos negativos."
    print(f"  - Padded PKCS#7 fortuitos observados: {pkcs7_validados} (esperado teórico ~{total_evals//256})")
    print(f"  - HITS en ct_salphaseion: {len(hits_salph)}")
    print(f"  - HITS en ct_p32_trailing: {len(hits_p32)}")

    if hits_salph or hits_p32:
        print("\n  🎉🎉🎉 ¡¡¡HALLAZGO CONFIRMADO EN LA SOPA SALPHASEION!!! 🎉🎉🎉")
        if hits_salph:
            for h in hits_salph:
                print(f"  Detalle SalPhaseIon: {h}")
        if hits_p32:
            for h in hits_p32:
                print(f"  Detalle P32 Trailing: {h}")
    else:
        print("\n  [CONCLUSIÓN RIGUROSA]")
        print("  Ninguno de los cruces directos de shabef, ourfirsthintisyourlastcommand,")
        print("  lastwordsbeforearchichoice, thispassword y enter abre de manera ingenua")
        print("  ct_salphaseion.txt ni ct_p32_trailing.txt.")

    return {
        "candidatos_base": len(candidatos_base),
        "total_evals": total_evals,
        "pkcs7_validados": pkcs7_validados,
        "hits_salph": len(hits_salph),
        "hits_p32": len(hits_p32),
        "planted_found": planted_found,
        "elapsed_sec": elapsed,
    }

if __name__ == "__main__":
    ejecutar_auditoria()
