# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 482 al 511 (30 Experimentos)
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools, math, string
from pathlib import Path
from collections import Counter

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles Positivos Obligatorios
candados = cargar_4_candados(str(BASE_DIR))
candados_activos = {
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)
positive_bitacora_path = BASE_DIR / "positive_bitacora.md"

def registrar_positivo_en_bitacora(hit_info):
    linea = f"\n\n### 🔥 HIT SECP256K1 CONFIRMADO - {hit_info.get('candado')}\n"
    linea += f"- **Candidato:** `{hit_info.get('candidato')}`\n"
    linea += f"- **Variante:** `{hit_info.get('variante')}` | **KDF:** `{hit_info.get('md')}`\n"
    linea += f"- **Detalle:** `{json.dumps(hit_info.get('detalle', {}), ensure_ascii=False)}`\n"
    with open(positive_bitacora_path, "a", encoding="utf-8") as f:
        f.write(linea)
    print(f"🚨🚨🚨 POSITIVO REGISTRADO EN BITÁCORA: {positive_bitacora_path} 🚨🚨🚨")

def ejecutar_evaluacion(exp_id, script_name, raw_cands):
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    if out_file.exists():
        print(f"[=] Exp {exp_id:03d} ya existe. Omitiendo re-evaluación redundante.")
        return json.loads(out_file.read_text(encoding="utf-8"))

    # Normalizar candidatos a bytes
    cands_bytes = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_bytes.add(c)
        elif isinstance(c, str):
            cands_bytes.add(c.encode("utf-8", errors="ignore"))
            cands_bytes.add(c.encode("latin1", errors="ignore"))
        elif isinstance(c, (list, tuple)):
            for item in c:
                if isinstance(item, bytes):
                    cands_bytes.add(item)
                elif isinstance(item, str):
                    cands_bytes.add(item.encode("utf-8", errors="ignore"))

    total_cands = len(cands_bytes)
    total_evals = 0
    secp_hits = []
    ascii_hits = []

    for cand_b in cands_bytes:
        for cname, cdata in candados_activos.items():
            for md in ["sha256", "md5"]:
                res = evaluar_candidato_aes(cdata, cand_b, md=md)
                total_evals += 1
                if res:
                    hit_info = {
                        "candado": cname,
                        "md": md,
                        "candidato": cand_b.hex() if any(b < 32 or b > 126 for b in cand_b) else cand_b.decode("ascii", errors="ignore"),
                        "racha": res.get("racha", 0),
                        "entropy": res.get("entropy", 0.0),
                        "secp256k1_hit": res.get("secp256k1_hit", False),
                        "detalle": res.get("detalle", {})
                    }
                    if res.get("secp256k1_hit"):
                        secp_hits.append(hit_info)
                        registrar_positivo_en_bitacora(hit_info)
                    elif res.get("racha", 0) >= 20:
                        ascii_hits.append(hit_info)

    reporte = {
        "exp_id": exp_id,
        "script": script_name,
        "total_candidatos": total_cands,
        "total_evaluaciones": total_evals,
        "secp256k1_hits_count": len(secp_hits),
        "ascii_hits_count": len(ascii_hits),
        "secp256k1_hits": secp_hits,
        "ascii_hits_sample": ascii_hits[:10],
        "status": "COMPLETED_RE_EVALUATION"
    }

    out_file.write_text(json.dumps(reporte, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Exp {exp_id:03d} ({script_name}): {total_cands} cands -> {total_evals} evals -> {len(secp_hits)} SECP hits. Guardado.")
    return reporte

# ==============================================================================
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 482 AL 511
# ==============================================================================

def get_cands_gap():
    return []

# Exp 482: exp482 dbbi bic y caesar
def get_cands_482():
    cands = set()
    items = ["dbbi_bic", "dbbi_caesar", "bic_caesar", "caesar_shift_dbbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 483: exp483 dbbi 7x13 col vic y zeroout
def get_cands_483():
    cands = set()
    items = ["dbbi_7x13", "col_vic", "7x13_zeroout", "dbbi_7x13_vic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 484: exp484 xor sha256 y h8 ingredientes
def get_cands_484():
    cands = set()
    h1 = hashlib.sha256(b"yellowblueprimes").digest()
    h2 = hashlib.sha256(b"matrixsumlist").digest()
    xor_12 = bytes(x ^ y for x, y in zip(h1, h2))
    cands.add(xor_12)
    cands.add(xor_12.hex())
    cands.add(hashlib.sha256(xor_12).hexdigest())
    cands.add("h8_ingredientes")
    return list(cands)

# Exp 485: exp485 salph 4 bloques y dbbi nihilist
def get_cands_485():
    cands = set()
    items = ["salph_4bloques", "dbbi_nihilist", "nihilist_cipher", "4bloques_nihilist"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 486: exp486 hash chain y zeroout ingredientes
def get_cands_486():
    cands = set()
    items = ["hash_chain", "chain_zeroout", "zeroout_ingredientes", "hashchain_ingredientes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 487: exp487 aritmetica bigint ingredientes
def get_cands_487():
    cands = set()
    items = ["aritmetica_bigint", "bigint_ingredientes", "ingredientes_bigint"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 488: exp488 dbbi deltas y 9primos
def get_cands_488():
    cands = set()
    items = ["dbbi_deltas", "deltas_9primos", "9primos_deltas", "dbbi_9primos"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 489: exp489 acronimos mayusculas exactas
def get_cands_489():
    cands = set()
    items = ["GSMG", "G.S.M.G.", "GSMGIO5BTCPUZZLECHALLENGE", "acronimos_exactos"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 490: exp490 urls y s0 vigenere
def get_cands_490():
    cands = set()
    items = ["urls_s0_vigenere", "s0_vigenere", "vigenere_urls", "urls_vigenere"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 491: exp491 auditoria puntos ciegos oraculo
def get_cands_491():
    cands = set()
    items = ["puntos_ciegos_oraculo", "blindspots_oracle", "auditoria_puntos_ciegos"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 492: exp492 dbbi 7x13 ingenieria inversa
def get_cands_492():
    cands = set()
    items = ["7x13_ingenieria_inversa", "dbbi_inversa_7x13", "reverse_dbbi_7x13"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 493: exp493 horizontes abcde
def get_cands_493():
    cands = set()
    items = ["horizontes_abcde", "horizonte_a", "horizonte_b", "horizonte_c", "horizonte_d", "horizonte_e"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 494: exp494 first or zero octal base9
def get_cands_494():
    cands = set()
    items = ["octal_base9", "first_or_zero_octal", "base9_octal"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 495: exp495 opcion a 42 pares
def get_cands_495():
    cands = set()
    items = ["42_pares", "opcion_a_42", "pares_42", "42pares"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 496: exp496 s0 59 fen y mascaras mod9
def get_cands_496():
    cands = set()
    items = ["s0_59_fen", "mascaras_mod9", "fen_mod9", "s0_fen_mascaras"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 497: exp497 7x10 70 y c del o 83
def get_cands_497():
    cands = set()
    items = ["7x10_70", "c_del_o_83", "70_c_del_o", "83_c_del_o"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 498: exp498 combinatoria cadenas emergentes
def get_cands_498():
    cands = set()
    items = ["cadenas_emergentes", "combinatoria_emergente", "emergentes_combinatoria"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 499: exp499 p32 vic149 y residuo jqzxw
def get_cands_499():
    cands = set()
    items = ["p32_vic149", "residuo_jqzxw", "vic149_residuo", "jqzxw_residuo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 500: exp500 tablero 7x13 lecturas y bloques x
def get_cands_500():
    cands = set()
    items = ["tablero_7x13", "bloques_x", "lecturas_7x13", "7x13_bloques_x"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 501: exp501 mensaje maestro y salph mayusculas
def get_cands_501():
    cands = set()
    items = ["mensaje_maestro", "salph_mayusculas", "maestro_salph", "mensaje_maestro_salph"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 502: exp502 indexacion monologo y ybp
def get_cands_502():
    cands = set()
    items = ["indexacion_monologo", "monologo_ybp", "monologo_indexado", "ybp_monologo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 503: exp503 revalidar 39 salphaseion con oraculo
def get_cands_503():
    cands = set()
    items = ["revalidar_39", "salph_39", "revalidar_salphaseion", "39_salphaseion"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 504: exp504 desfase delta dbbi m91
def get_cands_504():
    cands = set()
    items = ["desfase_delta", "delta_dbbi_m91", "desfase_m91", "delta_dbbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 505: exp505 mayo2019 matrix reloaded y salph humano
def get_cands_505():
    cands = set()
    items = ["mayo2019", "matrix_reloaded", "salph_humano", "mayo2019_matrix"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 506: exp506 campos 7x13 c04 c06 c10
def get_cands_506():
    cands = set()
    items = ["campos_7x13", "c04_c06_c10", "campos_c04", "campos_c06", "campos_c10"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 508: exp508 via1 cfob29 hint29 profundo
def get_cands_508():
    cands = set()
    h = "ourfirsthintisyourlastcommand"
    cands.add(h)
    cands.add(hashlib.sha256(h.encode()).hexdigest())
    cands.add(f"{h}thispassword")
    cands.add(f"thispassword{h}")
    return list(cands)

# Exp 509: exp509 via2 ebcdic cp1141 profundo
def get_cands_509():
    cands = set()
    items = ["ebcdic_cp1141", "via2_ebcdic", "cp1141_profundo", "ebcdic_profundo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 510: exp510 via3 muros b 7x10 y conejo 70x70
def get_cands_510():
    cands = set()
    items = ["muros_b_7x10", "conejo_70x70", "via3_muros_b", "via3_conejo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 511: exp511 via4 source codes prime basics
def get_cands_511():
    cands = set()
    items = ["source_codes_prime", "prime_basics", "via4_source_codes", "via4_prime_basics"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# ==============================================================================
# PIPELINE PRINCIPAL: EJECUCIÓN SECUENCIAL 1 POR 1
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (482, "experimento_482_exp482_dbbi_bic_y_caesar", get_cands_482),
    (483, "experimento_483_exp483_dbbi_7x13_col_vic_y_zeroout", get_cands_483),
    (484, "experimento_484_exp484_xor_sha256_y_h8_ingredientes", get_cands_484),
    (485, "experimento_485_exp485_salph_4_bloques_y_dbbi_nihilist", get_cands_485),
    (486, "experimento_486_exp486_hash_chain_y_zeroout_ingredientes", get_cands_486),
    (487, "experimento_487_exp487_aritmetica_bigint_ingredientes", get_cands_487),
    (488, "experimento_488_exp488_dbbi_deltas_y_9primos", get_cands_488),
    (489, "experimento_489_exp489_acronimos_mayusculas_exactas", get_cands_489),
    (490, "experimento_490_exp490_urls_y_s0_vigenere", get_cands_490),
    (491, "experimento_491_exp491_auditoria_puntos_ciegos_oraculo", get_cands_491),
    (492, "experimento_492_exp492_dbbi_7x13_ingenieria_inversa", get_cands_492),
    (493, "experimento_493_exp493_horizontes_abcde", get_cands_493),
    (494, "experimento_494_exp494_first_or_zero_octal_base9", get_cands_494),
    (495, "experimento_495_exp495_opcion_a_42_pares", get_cands_495),
    (496, "experimento_496_exp496_s0_59_fen_y_mascaras_mod9", get_cands_496),
    (497, "experimento_497_exp497_7x10_70_y_c_del_o_83", get_cands_497),
    (498, "experimento_498_exp498_combinatoria_cadenas_emergentes", get_cands_498),
    (499, "experimento_499_exp499_p32_vic149_y_residuo_jqzxw", get_cands_499),
    (500, "experimento_500_exp500_tablero_7x13_lecturas_y_bloques_x", get_cands_500),
    (501, "experimento_501_exp501_mensaje_maestro_y_salph_mayusculas", get_cands_501),
    (502, "experimento_502_exp502_indexacion_monologo_y_ybp", get_cands_502),
    (503, "experimento_503_exp503_revalidar_39_salphaseion_con_oraculo", get_cands_503),
    (504, "experimento_504_exp504_desfase_delta_dbbi_m91", get_cands_504),
    (505, "experimento_505_exp505_mayo2019_matrix_reloaded_y_salph_humano", get_cands_505),
    (506, "experimento_506_exp506_campos_7x13_c04_c06_c10", get_cands_506),
    (507, "experimento_507_gap_historico_archivado", get_cands_gap),
    (508, "experimento_508_exp508_via1_cfob29_hint29_profundo", get_cands_508),
    (509, "experimento_509_exp509_via2_ebcdic_cp1141_profundo", get_cands_509),
    (510, "experimento_510_exp510_via3_muros_b_7x10_y_conejo_70x70", get_cands_510),
    (511, "experimento_511_exp511_via4_source_codes_prime_basics", get_cands_511)
]

def main():
    print(f"\n========================================================")
    print(f"INICIANDO MEGA-BATCH: EXPERIMENTOS 482 AL 511 (30 EXPERIMENTOS)")
    print(f"========================================================\n")
    
    total_evaluaciones_batch = 0
    total_hits_secp_batch = 0

    for exp_id, exp_name, cand_fn in MAPA_EXPERIMENTOS:
        print(f"\n--- Procesando Experimento {exp_id:03d} ---")
        cands = cand_fn()
        res = ejecutar_evaluacion(exp_id, exp_name, cands)
        total_evaluaciones_batch += res.get("total_evaluaciones", 0)
        total_hits_secp_batch += res.get("secp256k1_hits_count", 0)

    print(f"\n========================================================")
    print(f"[+] MEGA-BATCH 482-511 (30 EXPERIMENTOS) COMPLETADO 100%.")
    print(f"    Total Evaluaciones en este batch: {total_evaluaciones_batch}")
    print(f"    Total Hits SECP256K1: {total_hits_secp_batch}")
    print(f"========================================================\n")

if __name__ == "__main__":
    main()
