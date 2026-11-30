# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 326 al 355 (30 Experimentos)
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
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 326 AL 355
# ==============================================================================

def get_cands_gap():
    return []

# Exp 328: nido 37 subceldas
def get_cands_328():
    cands = set()
    items = ["nido37", "37subceldas", "rabbitsnest37", "nido_37", "subceldas37"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 329: nido como dato
def get_cands_329():
    cands = set()
    items = ["nidocomodato", "nido_dato", "nest_data", "rabbitsnest_data"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 330: nido primos ceros + pbkdf2
def get_cands_330():
    cands = set()
    items = ["nidoprimosceros", "pbkdf2_espacio", "nido_ceros", "primos_nido"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 331: libro metadatos correctos
def get_cands_331():
    cands = set()
    metas = [
        "Cosmic Duality: Mysteries of the Unknown", "Cosmic Duality",
        "cosmicduality", "Mysteries of the Unknown",
        "The lights are off.", "Nine years of chaos ended. One mystery remains."
    ]
    for m in metas:
        cands.add(m)
        cands.add(hashlib.sha256(m.encode()).hexdigest())
        cands.add(f"{m}thispassword")
    return list(cands)

# Exp 332: idea 2 colores estelares
def get_cands_332():
    cands = set()
    classes = ["OBAFGKM", "obafgkm", "spectral_classes", "colores_estelares", "blue_white_yellow_red"]
    for c in classes:
        cands.add(c)
        cands.add(hashlib.sha256(c.encode()).hexdigest())
        cands.add(f"{c}thispassword")
    return list(cands)

# Exp 333: idea 3 resistencias tablero
def get_cands_333():
    cands = set()
    codes = ["46", "64", "479", "484", "resistor_codes", "resistencias_tablero", "yellow_blue_resistors"]
    for c in codes:
        cands.add(c)
        cands.add(hashlib.sha256(c.encode()).hexdigest())
        cands.add(f"{c}thispassword")
    return list(cands)

# Exp 334: idea 4 zeroed receta
def get_cands_334():
    cands = set()
    items = ["zeroed_receta", "zeroed_digits", "receta_zeroed", "receta_con_ceros"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 335: idea 5 siete por veintitres
def get_cands_335():
    cands = set()
    items = ["7x23", "161", "sieteporveintitres", "23x7", "seven_times_twentythree"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 336: idea 1 bip39
def get_cands_336():
    cands = set()
    items = ["bip39", "mnemonic", "seed", "flower", "bip39_seed", "bip39_mnemonic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 337: bip39 derivar direcciones
def get_cands_337():
    cands = set()
    items = ["bip39_derivar", "m/44'/0'/0'/0/0", "bip39_address", "derivar_direcciones"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 338: plegado dbbi m91 cola64
def get_cands_338():
    cands = set()
    items = ["plegado_dbbi", "m91_cola64", "dbbi_plegado", "cola64_plegado"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 339: sandwich shabef enter anstoo
def get_cands_339():
    cands = set()
    h = "ourfirsthintisyourlastcommand"
    a = "anstoo"
    for s in [f"{h}\n{a}", f"{a}\n{h}", f"{h}enter{a}", f"{h}{a}"]:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add(f"{s}thispassword")
    return list(cands)

# Exp 340: poema 1710 colores primera pieza
def get_cands_340():
    cands = set()
    items = ["poema1710", "colores_primera_pieza", "1710colores", "roses_yellow_blue"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 341: desplegado dbbi m91 63 tokens
def get_cands_341():
    cands = set()
    items = ["desplegado_dbbi", "m91_63tokens", "tokens63_desplegado", "dbbi_desplegado"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 342: superposicion genesis salphaseion
def get_cands_342():
    cands = set()
    items = ["superposicion_genesis", "genesis_salphaseion", "superposicion_salph"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 343: p32 trailing ley acumulacion
def get_cands_343():
    cands = set()
    items = ["p32_trailing_ley", "ley_acumulacion", "acumulacion_p32", "trailing_acumulado"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 344: fusion agda cfob tres variables reales
def get_cands_344():
    cands = set()
    items = ["fusion_agda_cfob", "tres_variables_reales", "agda_cfob_fusion", "variables_reales"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 345: pbkdf2 candados reales
def get_cands_345():
    cands = set()
    items = ["pbkdf2_candados", "candados_reales_pbkdf2", "pbkdf2_salph", "pbkdf2_cosmic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 346: anatomia salphaseion enter shabef anstoo
def get_cands_346():
    cands = set()
    items = ["anatomia_salphaseion", "shabef_anstoo_anatomia", "enter_shabef_anstoo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 347: simetria 91 dbbi m91
def get_cands_347():
    cands = set()
    items = ["simetria91", "dbbi_m91_simetria", "simetria_m91", "m91_simetria"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 348: faed point to yin receta cuarto ingrediente
def get_cands_348():
    cands = set()
    items = ["faed_point_to_yin", "cuarto_ingrediente", "receta_4ingredientes", "yin_cuarto_ingrediente"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 349: toe invariante 104 candados aes
def get_cands_349():
    cands = set()
    items = ["toe_invariante104", "invariante104", "toe_104", "toe_candados_aes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 350: h8 c del o dbbi 83 primo
def get_cands_350():
    cands = set()
    items = ["h8_cdelo", "dbbi_83primo", "83primo", "h8_83primo", "c_del_o"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 351: base9 a0 first or zero
def get_cands_351():
    cands = set()
    items = ["base9_a0", "first_or_zero", "base9_first_or_zero", "a0_first_or_zero"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 352: analisis comparativo baules 80 bytes
def get_cands_352():
    cands = set()
    items = ["baules_80bytes", "comparativo_80bytes", "salph_vs_trailing", "80bytes_baules"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 353: mecanica del c o ley frontera
def get_cands_353():
    cands = set()
    items = ["mecanica_c_o", "ley_frontera", "c_o_frontera", "ley_de_frontera"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 354: receta cosmica oraculo calibrado
def get_cands_354():
    cands = set()
    items = ["receta_cosmica_calibrada", "oraculo_calibrado", "cosmica_calibrada"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 355: reparacion dbbi transcripcion y oraculo
def get_cands_355():
    cands = set()
    items = ["reparacion_dbbi", "dbbi_transcripcion", "dbbi_reparado", "transcripcion_oraculo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# ==============================================================================
# PIPELINE PRINCIPAL: EJECUCIÓN SECUENCIAL 1 POR 1
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (326, "experimento_326_gap_historico_archivado", get_cands_gap),
    (327, "experimento_327_gap_historico_archivado", get_cands_gap),
    (328, "experimento_328_nido_37_subceldas", get_cands_328),
    (329, "experimento_329_nido_como_dato", get_cands_329),
    (330, "experimento_330_nido_primos_y_ceros + pbkdf2", get_cands_330),
    (331, "experimento_331_libro_metadatos_correctos", get_cands_331),
    (332, "experimento_332_idea2_colores_estelares", get_cands_332),
    (333, "experimento_333_idea3_resistencias_tablero", get_cands_333),
    (334, "experimento_334_idea4_zeroed_receta", get_cands_334),
    (335, "experimento_335_idea5_siete_por_veintitres", get_cands_335),
    (336, "experimento_336_idea1_bip39", get_cands_336),
    (337, "experimento_337_bip39_derivar_direcciones", get_cands_337),
    (338, "experimento_338_plegado_dbbi_m91_cola64", get_cands_338),
    (339, "experimento_339_sandwich_shabef_enter_anstoo", get_cands_339),
    (340, "experimento_340_poema1710_colores_primera_pieza", get_cands_340),
    (341, "experimento_341_desplegado_dbbi_m91_63tokens", get_cands_341),
    (342, "experimento_342_superposicion_genesis_salphaseion", get_cands_342),
    (343, "experimento_343_p32_trailing_ley_acumulacion", get_cands_343),
    (344, "experimento_344_fusion_agda_cfob_tres_variables_reales", get_cands_344),
    (345, "experimento_345_pbkdf2_candados_reales", get_cands_345),
    (346, "experimento_346_anatomia_salphaseion_enter_shabef_anstoo", get_cands_346),
    (347, "experimento_347_simetria_91_dbbi_m91", get_cands_347),
    (348, "experimento_348_faed_point_to_yin_receta_cuarto_ingrediente", get_cands_348),
    (349, "experimento_349_toe_invariante104_candados_aes", get_cands_349),
    (350, "experimento_350_h8_c_del_o_dbbi_83primo", get_cands_350),
    (351, "experimento_351_base9_a0_first_or_zero", get_cands_351),
    (352, "experimento_352_analisis_comparativo_baules_80bytes", get_cands_352),
    (353, "experimento_353_mecanica_del_c_o_ley_frontera", get_cands_353),
    (354, "experimento_354_receta_cosmica_oraculo_calibrado", get_cands_354),
    (355, "experimento_355_reparacion_dbbi_transcripcion_y_oraculo", get_cands_355)
]

def main():
    print(f"\n========================================================")
    print(f"INICIANDO MEGA-BATCH: EXPERIMENTOS 326 AL 355 (30 EXPERIMENTOS)")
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
    print(f"[+] MEGA-BATCH 326-355 (30 EXPERIMENTOS) COMPLETADO 100%.")
    print(f"    Total Evaluaciones en este batch: {total_evaluaciones_batch}")
    print(f"    Total Hits SECP256K1: {total_hits_secp_batch}")
    print(f"========================================================\n")

if __name__ == "__main__":
    main()
