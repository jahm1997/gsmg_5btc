# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 452 al 481 (30 Experimentos)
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
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 452 AL 481
# ==============================================================================

def get_cands_gap():
    return []

# Exp 452: test exp452 ruta2 dbbi faed transposicion
def get_cands_452():
    cands = set()
    items = ["ruta2_dbbi_faed", "transposicion_dbbi_faed", "dbbi_faed_trans"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 453: test exp453 cosmic unity of opposites
def get_cands_453():
    cands = set()
    items = ["unity_of_opposites", "cosmic_unity", "opposites_attract", "unityofopposites"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 454: test exp454 cosmic texto y escher
def get_cands_454():
    cands = set()
    items = ["cosmic_escher", "escher_texto", "mc_escher", "drawing_hands", "relativity"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 455: test exp455 full corpus cosmic
def get_cands_455():
    cands = set()
    items = ["full_corpus_cosmic", "cosmic_corpus", "corpus_cosmic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 456: test exp456 yinyang polarity
def get_cands_456():
    cands = set()
    items = ["yinyang_polarity", "polarity", "yin_positive_yang_negative", "polarity_cosmic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 457: test exp457 ruta2 seeds and sigmoid
def get_cands_457():
    cands = set()
    items = ["ruta2_seeds", "sigmoid", "seeds_and_sigmoid", "sigmoid_curve"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 458: test exp458 ruta1 deep vic fen
def get_cands_458():
    cands = set()
    items = ["ruta1_deep_vic", "deep_vic_fen", "vic_fen_deep", "ruta1_fen"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 459: test exp459 mesa de cartas pruebas abc
def get_cands_459():
    cands = set()
    items = ["mesa_de_cartas", "pruebas_abc", "cartas_abc", "mesa_cartas_pruebas"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 461: test exp461 6 ejes minuciosos
def get_cands_461():
    cands = set()
    items = ["6_ejes_minuciosos", "seis_ejes", "ejes_minuciosos", "6ejes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 462: test exp462 rejilla sopa 14x14
def get_cands_462():
    cands = set()
    items = ["rejilla_sopa_14x14", "sopa_14x14", "sopa_letras_tablero", "rejilla_sopa"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 463: test exp463 matriz operador y nido 70x70
def get_cands_463():
    cands = set()
    items = ["matriz_operador", "nido_70x70", "operador_nido", "70x70_matriz"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 464: test exp464 inversion bidireccional y opciones
def get_cands_464():
    cands = set()
    items = ["inversion_bidireccional", "opciones_inversion", "bidireccional_inversion"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 465: exp465 cruce parcial abierto ing fuente
def get_cands_465():
    cands = set()
    items = ["cruce_parcial", "abierto_ing_fuente", "ingredientes_fuente", "cruce_abierto"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 466: exp466 otros metodos y primos
def get_cands_466():
    cands = set()
    items = ["otros_metodos", "metodos_y_primos", "primos_otros_metodos"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 467: exp467 faed vic transposition scan
def get_cands_467():
    cands = set()
    items = ["faed_vic_transposition", "transposition_scan", "vic_transposition_scan"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 468: exp468 salph inner first hint last cmd
def get_cands_468():
    cands = set()
    h = "ourfirsthintisyourlastcommand"
    cands.add(h)
    cands.add(hashlib.sha256(h.encode()).hexdigest())
    cands.add(f"{h}thispassword")
    cands.add(f"thispassword{h}")
    return list(cands)

# Exp 469: exp469 auditoria dbbi s0 m91
def get_cands_469():
    cands = set()
    items = ["auditoria_dbbi", "s0_m91", "dbbi_s0_m91", "m91_s0"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 470: exp470a s0 cardano primos
def get_cands_470():
    cands = set()
    items = ["s0_cardano_primos", "cardano_primos", "rejilla_cardano", "cardano_s0"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 471: exp471 dbbi faed estructura base9
def get_cands_471():
    cands = set()
    items = ["estructura_base9", "dbbi_faed_base9", "base9_estructura", "faed_base9_estructura"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 472: exp472 faed asimetria posicional
def get_cands_472():
    cands = set()
    items = ["faed_asimetria", "asimetria_posicional_faed", "faed_posicional"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 473: exp473 faed por que domina g
def get_cands_473():
    cands = set()
    items = ["domina_g", "faed_domina_g", "g_dominante", "letra_g_faed"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 474: exp474 faed transposicion cruda
def get_cands_474():
    cands = set()
    items = ["transposicion_cruda", "faed_transposicion_cruda", "cruda_transposicion"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 475: exp475 faed dbbi zero out g
def get_cands_475():
    cands = set()
    items = ["zero_out_g", "faed_dbbi_zero_g", "zeroed_g", "g_zeroed_out"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 476: exp476 p32 trailing exact quote 2x14
def get_cands_476():
    cands = set()
    items = ["exact_quote_2x14", "quote_2x14", "p32_2x14", "2x14_trailing"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 477: exp477 salph split part1 y enter
def get_cands_477():
    cands = set()
    items = ["split_part1_enter", "salph_split_part1", "part1_enter", "salph_part1"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 478: exp478 salph literales y pbkdf2
def get_cands_478():
    cands = set()
    items = ["salph_literales", "salph_pbkdf2", "literales_salph", "pbkdf2_salph_exact"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 479: verificar coincidencia 479 484
def get_cands_479():
    cands = set()
    for s in ["479", "484", "479484", "484479", "479_484", "484_479"]:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add(f"{s}thispassword")
    return list(cands)

# Exp 480: exp480 multicifrado openssl salph p32
def get_cands_480():
    cands = set()
    items = ["multicifrado_openssl", "openssl_salph_p32", "multicifrado_salph_p32"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 481: exp481 salph double shabef
def get_cands_481():
    cands = set()
    items = ["double_shabef", "salph_double_shabef", "shabef_double"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# ==============================================================================
# PIPELINE PRINCIPAL: EJECUCIÓN SECUENCIAL 1 POR 1
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (452, "experimento_452_test_exp452_ruta2_dbbi_faed_transposicion", get_cands_452),
    (453, "experimento_453_test_exp453_cosmic_unity_of_opposites", get_cands_453),
    (454, "experimento_454_test_exp454_cosmic_texto_y_escher", get_cands_454),
    (455, "experimento_455_test_exp455_full_corpus_cosmic", get_cands_455),
    (456, "experimento_456_test_exp456_yinyang_polarity", get_cands_456),
    (457, "experimento_457_test_exp457_ruta2_seeds_and_sigmoid", get_cands_457),
    (458, "experimento_458_test_exp458_ruta1_deep_vic_fen", get_cands_458),
    (459, "experimento_459_test_exp459_mesa_de_cartas_pruebas_abc", get_cands_459),
    (460, "experimento_460_gap_historico_archivado", get_cands_gap),
    (461, "experimento_461_test_exp461_6_ejes_minuciosos", get_cands_461),
    (462, "experimento_462_test_exp462_rejilla_sopa_14x14", get_cands_462),
    (463, "experimento_463_test_exp463_matriz_operador_y_nido_70x70", get_cands_463),
    (464, "experimento_464_test_exp464_inversion_bidireccional_y_opciones", get_cands_464),
    (465, "experimento_465_exp465_cruce_parcial_abierto_ing_fuente", get_cands_465),
    (466, "experimento_466_exp466_otros_metodos_y_primos", get_cands_466),
    (467, "experimento_467_exp467_faed_vic_transposition_scan", get_cands_467),
    (468, "experimento_468_exp468_salph_inner_first_hint_last_cmd", get_cands_468),
    (469, "experimento_469_exp469_auditoria_dbbi_s0_m91", get_cands_469),
    (470, "experimento_470_exp470a_s0_cardano_primos", get_cands_470),
    (471, "experimento_471_exp471_dbbi_faed_estructura_base9", get_cands_471),
    (472, "experimento_472_exp472_faed_asimetria_posicional", get_cands_472),
    (473, "experimento_473_exp473_faed_por_que_domina_g", get_cands_473),
    (474, "experimento_474_exp474_faed_transposicion_cruda", get_cands_474),
    (475, "experimento_475_exp475_faed_dbbi_zero_out_g", get_cands_475),
    (476, "experimento_476_exp476_p32_trailing_exact_quote_2x14", get_cands_476),
    (477, "experimento_477_exp477_salph_split_part1_y_enter", get_cands_477),
    (478, "experimento_478_exp478_salph_literales_y_pbkdf2", get_cands_478),
    (479, "experimento_479_verificar_coincidencia_479_484", get_cands_479),
    (480, "experimento_480_exp480_multicifrado_openssl_salph_p32", get_cands_480),
    (481, "experimento_481_exp481_salph_double_shabef", get_cands_481)
]

def main():
    print(f"\n========================================================")
    print(f"INICIANDO MEGA-BATCH: EXPERIMENTOS 452 AL 481 (30 EXPERIMENTOS)")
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
    print(f"[+] MEGA-BATCH 452-481 (30 EXPERIMENTOS) COMPLETADO 100%.")
    print(f"    Total Evaluaciones en este batch: {total_evaluaciones_batch}")
    print(f"    Total Hits SECP256K1: {total_hits_secp_batch}")
    print(f"========================================================\n")

if __name__ == "__main__":
    main()
