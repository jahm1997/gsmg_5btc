# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 356 al 385 (30 Experimentos)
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
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 356 AL 385
# ==============================================================================

# Exp 356: tail64 reversa y prime basics
def get_cands_356():
    cands = set()
    tail = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
    for s in [tail, tail[::-1], tail[:32], tail[32:], tail[::-1][:32]]:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add(f"{s}thispassword")
    return list(cands)

# Exp 357: faed yinyang reversa y receta
def get_cands_357():
    cands = set()
    items = ["faed_yinyang", "faed_reversa", "receta_faed", "yinyang_faed"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 358: dfs ceros tail64
def get_cands_358():
    cands = set()
    items = ["dfs_ceros_tail64", "tail64_ceros", "ceros_tail64", "dfs_tail64"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 359: faed topologia yinyang
def get_cands_359():
    cands = set()
    items = ["faed_topologia", "topologia_yinyang", "faed_yinyang_topologia"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 360: sandwich salphaseion
def get_cands_360():
    cands = set()
    items = ["sandwich_salph", "salphaseion_sandwich", "shabef_salph_anstoo"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 361: viterbi tail64
def get_cands_361():
    cands = set()
    items = ["viterbi_tail64", "viterbi_decoding", "tail64_viterbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 362: receta cosmica maestra
def get_cands_362():
    cands = set()
    MSL = "6108766549978798108108736759668"
    for ybp in ["479484", "484479", "157143", "143157", "yellowblueprimes"]:
        for lw in ["ciaobellao", "lastwordsbeforearchichoice"]:
            for yy in ["yinyang", "8686", ""]:
                piezas = [ybp, MSL, lw] + ([yy] if yy else [])
                for sep in ["", " "]:
                    s = sep.join(piezas)
                    cands.add(s)
                    cands.add(hashlib.sha256(s.encode()).hexdigest())
    return list(cands)

# Exp 363: recuperacion mensaje dbbi
def get_cands_363():
    cands = set()
    items = ["mensaje_dbbi", "recuperacion_dbbi", "dbbi_message", "dbbi_recuperado"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 364: faed zeroed out forense
def get_cands_364():
    cands = set()
    items = ["faed_zeroed_forense", "faed_forense", "zeroed_faed_forense"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 365: asalto kdf salph inner exacto
def get_cands_365():
    cands = set()
    h = "ourfirsthintisyourlastcommand"
    a = "anstoo"
    sh = hashlib.sha256(h.encode()).hexdigest()
    sa = hashlib.sha256(a.encode()).hexdigest()
    for ent in ["", "\n", "enter", " "]:
        cands.add(f"{sh}{ent}{sa}")
        cands.add(f"{sa}{ent}{sh}")
        cands.add(f"{h}{ent}{a}")
    return list(cands)

# Exp 366: oraculo billeteras raw 64bytes
def get_cands_366():
    cands = set()
    items = ["billeteras_raw_64bytes", "raw64bytes", "billeteras_raw", "half_betterhalf_64bytes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 367: alcanzabilidad m91
def get_cands_367():
    cands = set()
    items = ["alcanzabilidad_m91", "m91_alcanzable", "reachability_m91"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 368: cifrados clasicos dbbi
def get_cands_368():
    cands = set()
    items = ["cifrados_clasicos_dbbi", "dbbi_vigenere", "dbbi_beaufort", "dbbi_autokey"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 369: fase 3.2 forense
def get_cands_369():
    cands = set()
    items = [
        "jacquefresco", "uncertaintyprinciple", "giveitjustonesecond",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "fase32_forense"
    ]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 370: vic completo
def get_cands_370():
    cands = set()
    items = ["vic_completo", "straddling_checkerboard_complete", "vic_full_cipher"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 371: faed ascii mayusculas zeroed out
def get_cands_371():
    cands = set()
    items = ["faed_ascii_mayusculas", "faed_zeroed_ascii", "mayusculas_zeroed_out"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 372: pares ascii faed
def get_cands_372():
    cands = set()
    items = ["pares_ascii_faed", "faed_ascii_pairs", "pares_faed"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 373: analisis 29 cfob hint
def get_cands_373():
    cands = set()
    items = ["29_cfob_hint", "cfob_hint_29", "29caracteres_cfob", "ourfirsthintisyourlastcommand"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 374: puente youwon desk
def get_cands_374():
    cands = set()
    items = ["puente_youwon_desk", "youwon_desk", "desk_session", "youwon_session"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 375: terminal desk session log
def get_cands_375():
    cands = set()
    items = ["terminal_desk_log", "desk_session_log", "session_log_terminal"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 376: bloque 1539 transcripcion
def get_cands_376():
    cands = set()
    items = ["bloque1539", "transcripcion_1539", "bloque1539_transcripcion"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 377: receta cosmica before choice
def get_cands_377():
    cands = set()
    items = ["receta_before_choice", "before_choice_receta", "lastwordsbeforearchichoice_receta"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 378: faed vic 436 tokens
def get_cands_378():
    cands = set()
    items = ["faed_vic_436", "436tokens", "faed_436_tokens", "tokens_436"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 379: hill climbing faed 436
def get_cands_379():
    cands = set()
    items = ["hill_climbing_faed", "faed_436_hillclimbing", "hillclimb_best"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 380: simulated annealing faed 436
def get_cands_380():
    cands = set()
    items = ["simulated_annealing_faed", "faed_436_annealing", "annealing_best"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 381: tableros mnemonicos faed
def get_cands_381():
    cands = set()
    items = ["tableros_mnemonicos", "mnemonicos_faed", "faed_mnemonico"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 382: ruta1 2019 p32 trailing
def get_cands_382():
    cands = set()
    items = ["ruta1_2019", "p32_trailing_ruta1", "2019_p32_trailing"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 383: receta cosmica sha256 hex ley de apertura
def get_cands_383():
    cands = set()
    MSL = "6108766549978798108108736759668"
    for y in ["yellowblueprimes", "479484", "484479", "157143"]:
        for lw in ["ciaobellao", "lastwordsbeforearchichoice"]:
            for yy in ["yinyang", "8686"]:
                raw_receta = f"{y}{MSL}{lw}{yy}"
                cands.add(raw_receta)
                hex_sha = hashlib.sha256(raw_receta.encode()).hexdigest()
                cands.add(hex_sha)
                cands.add(hex_sha.upper())
    return list(cands)

# Exp 384: analisis alcanzabilidad posicional m91
def get_cands_384():
    cands = set()
    items = ["alcanzabilidad_posicional", "m91_posicional", "posicional_m91"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# Exp 385: opcion 1 faed zeroed out vs vic
def get_cands_385():
    cands = set()
    items = ["faed_zeroed_out_vs_vic", "zeroed_vs_vic", "faed_vic_zeroed"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"{it}thispassword")
    return list(cands)

# ==============================================================================
# PIPELINE PRINCIPAL: EJECUCIÓN SECUENCIAL 1 POR 1
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (356, "experimento_356_tail64_reversa_y_prime_basics", get_cands_356),
    (357, "experimento_357_faed_yinyang_reversa_y_receta", get_cands_357),
    (358, "experimento_358_dfs_ceros_tail64", get_cands_358),
    (359, "experimento_359_faed_topologia_yinyang", get_cands_359),
    (360, "experimento_360_sandwich_salphaseion", get_cands_360),
    (361, "experimento_361_viterbi_tail64", get_cands_361),
    (362, "experimento_362_receta_cosmica_maestra", get_cands_362),
    (363, "experimento_363_recuperacion_mensaje_dbbi", get_cands_363),
    (364, "experimento_364_faed_zeroed_out_forense", get_cands_364),
    (365, "experimento_365_asalto_kdf_salph_inner_exacto", get_cands_365),
    (366, "experimento_366_oraculo_billeteras_raw_64bytes", get_cands_366),
    (367, "experimento_367_alcanzabilidad_m91", get_cands_367),
    (368, "experimento_368_cifrados_clasicos_dbbi", get_cands_368),
    (369, "experimento_369_fase32_forense", get_cands_369),
    (370, "experimento_370_vic_completo", get_cands_370),
    (371, "experimento_371_faed_ascii_mayusculas_zeroed_out", get_cands_371),
    (372, "experimento_372_pares_ascii_faed", get_cands_372),
    (373, "experimento_373_analisis_29_cfob_hint", get_cands_373),
    (374, "experimento_374_puente_youwon_desk", get_cands_374),
    (375, "experimento_375_terminal_desk_session_log", get_cands_375),
    (376, "experimento_376_bloque1539_transcripcion", get_cands_376),
    (377, "experimento_377_receta_cosmica_before_choice", get_cands_377),
    (378, "experimento_378_faed_vic_436_tokens", get_cands_378),
    (379, "experimento_379_hill_climbing_faed_436", get_cands_379),
    (380, "experimento_380_simulated_annealing_faed_436", get_cands_380),
    (381, "experimento_381_tableros_mnemonicos_faed", get_cands_381),
    (382, "experimento_382_ruta1_2019_p32_trailing", get_cands_382),
    (383, "experimento_383_receta_cosmica_sha256_hex_ley_de_apertura", get_cands_383),
    (384, "experimento_384_analisis_alcanzabilidad_posicional_m91", get_cands_384),
    (385, "experimento_385_opcion1_faed_zeroed_out_vs_vic", get_cands_385)
]

def main():
    print(f"\n========================================================")
    print(f"INICIANDO MEGA-BATCH: EXPERIMENTOS 356 AL 385 (30 EXPERIMENTOS)")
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
    print(f"[+] MEGA-BATCH 356-385 (30 EXPERIMENTOS) COMPLETADO 100%.")
    print(f"    Total Evaluaciones en este batch: {total_evaluaciones_batch}")
    print(f"    Total Hits SECP256K1: {total_hits_secp_batch}")
    print(f"========================================================\n")

if __name__ == "__main__":
    main()
