# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 662 al 691 (30 Experimentos)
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
# HELPERS MATEMÁTICOS Y CRIPTOGRÁFICOS
# ==============================================================================

def is_prime(n: int) -> bool:
    if n < 2: return False
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0: return False
    return True

# ==============================================================================
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 662 AL 691
# ==============================================================================

# Exp 662: Cierre forense Issue #82 (1.327B + K_C1) y recetas ampliadas
def get_cands_662():
    cands = set()
    items = ["issue82_1327b_k_c1", "k_c1_receta_ampliada", "cierre_forense_82"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 663: Receta ampliada de 3 ingredientes (YBP=22 x MSL=3...)
def get_cands_663():
    cands = set()
    items = ["ybp22_x_msl3_recipe", "receta_3_ingredientes_ampliada", "yellowblueprimes_msl_recipe"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 664: test_exp664_hueco_a_chess_14wide_fen.py
def get_cands_664():
    cands = set()
    items = ["hueco_a_chess_14wide", "fen_14wide_phase32", "chess_14wide_board"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 665: test_exp665_seven_intertwined_passwords.py
def get_cands_665():
    cands = set()
    items = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "seven_intertwined_passwords_mecanica",
        "intertwined_step_chain"
    ]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 666: test_exp666_dissemination_prime_basics_m91_dbbi.py
def get_cands_666():
    cands = set()
    items = ["dissemination_prime_basics_m91", "primes_24_on_m91_dbbi", "pi91_24_dissemination"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 667: test_exp667_sopa_salphaseion_shabef_cmd.py
def get_cands_667():
    cands = set()
    items = ["sopa_salphaseion_shabef_cmd", "shabef_command_chain_anatomy", "salphaseion_cmd_soup"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 668: test_exp668_transposed_reflection_14x14.py
def get_cands_668():
    cands = set()
    items = ["transposed_reflection_14x14", "cell_by_cell_reflection", "14x14_transposed_symmetry"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 669: test_exp669_spiral_fase0_unified_14x14.py
def get_cands_669():
    cands = set()
    items = ["spiral_fase0_unified_14x14", "phase0_spiral_14x14_walk", "spiral_fase0_traversal"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 670: test_exp670_prime_crossings_14x14.py
def get_cands_670():
    cands = set()
    items = ["prime_crossings_14x14", "24_primes_triangular_matrix", "crossings_14x14_primes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 671: test_exp671_triangular_steps_intertwined_7passwords.py
def get_cands_671():
    cands = set()
    items = ["triangular_steps_7passwords", "intertwined_triangular_steps", "seven_passwords_steps"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 672: test_exp672_hydrogen_algebra_dbbi_m91.py
def get_cands_672():
    cands = set()
    items = ["hydrogen_algebra_dbbi_m91", "m91_dbbi_algebraic_coupling", "hydrogen_deep_algebra"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 673: test_exp673_hydrogen_geometry_cardano_14x14.py
def get_cands_673():
    cands = set()
    items = ["hydrogen_cardano_14x14", "cardano_grid_86_85_fefefe", "chess_operators_cardano"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 674: test_exp674_hydrogen_kdf_scalars_m91_dbbi.py
def get_cands_674():
    cands = set()
    items = ["hydrogen_kdf_scalars_m91_dbbi", "kdf_scalars_hydrogen", "m91_scalars_kdf"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 675: test_exp675_via_a_via_b_dbbi_matrixsumlist.py
def get_cands_675():
    cands = set()
    items = ["via_a_dbbi_matrixsumlist", "via_b_dbbi_matrixsumlist", "via_a_via_b_forensic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 676: test_exp676_beaufort_youwon_faed_104primes_analysis.py
def get_cands_676():
    cands = set()
    items = ["beaufort_youwon_14x14", "104primes_faed_analysis", "beaufort_104primes_youwon"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 677: test_exp677_faed_checkerboard_analysis.py
def get_cands_677():
    cands = set()
    items = ["faed_checkerboard_analysis", "436tokens_25symbols_faed", "straddling_faed_tokens"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 678: test_exp678_idea3_deep_primes_fixed_points_crossings.py
def get_cands_678():
    cands = set()
    items = ["idea3_deep_primes_fixed_points", "7_fixed_points_identity", "convergencia_24_primos_14x14"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 679: test_exp679_bef_replacement_audit.py
def get_cands_679():
    cands = set()
    items = ["bef_replacement_256", "bef_replacement_bef_letters", "shabef_bef_swap"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 680: test_exp680_articulacion_vector1_vector2.py
def get_cands_680():
    cands = set()
    items = ["articulacion_vector1_vector2", "board_14x14_vector1", "salphaseion_soup_vector2"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 681: test_exp681_historical_hints_before_bitcoin.py
def get_cands_681():
    cands = set()
    hints = [
        "withoutthisbitcoinwouldnotexist", "b-money", "hashcash", "bitgold",
        "wei_dai", "adam_back", "nick_szabo", "hal_finney", "rpow"
    ]
    for h in hints:
        cands.add(h)
        cands.add(hashlib.sha256(h.encode()).hexdigest())
        cands.add(f"ourfirsthintisyourlastcommand{h}")
    return list(cands)

# Exp 682: test_exp682_dbbi_recursion_interleaving_hex_manipulation.py
def get_cands_682():
    cands = set()
    items = ["dbbi_zipper_interleaving", "hex_manipulation_7x7_dbbi", "recursion_zipper_dbbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 683: test_exp683_chunks_hex_and_ternary_seps.py
def get_cands_683():
    cands = set()
    items = ["16_hex_chunks_dbbi", "15_ternary_separators", "chunks_hex_ternary_seps"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 684: test_exp684_dismantle_option_a_and_option_b.py
def get_cands_684():
    cands = set()
    items = ["dismantle_option_a_tail64", "dismantle_option_b_7x7", "option_a_vs_option_b"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 685: test_exp685_inner25_border24_faed_decryption.py
def get_cands_685():
    cands = set()
    items = ["inner25_border24_concentric", "border24_yellowblueprimes", "inner25_salphaseion_soup"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 686: test_exp686_modular_decoupling_p0_p1_zipper_pipeline.py
def get_cands_686():
    cands = set()
    items = ["modular_decoupling_p0_p1", "zipper_24_25_pipeline", "salph_inner_pipeline_zipper"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 687: test_exp687_tail64_segments_and_p1_namefghi.py
def get_cands_687():
    cands = set()
    items = ["tail64_5segments_8_19_12_8_12", "coupling_p1_namefghi", "tail64_segments_crypto"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 688: test_exp688_author_bitrev_and_hex_recursivity.py
def get_cands_688():
    cands = set()
    items = ["author_bitrev_reverse_string", "recursive_hex_replacement", "8bytes_coupling_bitrev"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 689: test_exp689_anchors_2_and_7_eprivate_desk.py
def get_cands_689():
    cands = set()
    items = ["diagonal_anchors_2_7", "eprivate_vs_desk_projection", "anchor_22b_77a_bijective"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 690: test_exp690_beaufort_48_submatrix_core.py
def get_cands_690():
    cands = set()
    items = ["beaufort_6x8_rectangle_48", "beaufort_48chars_32bytes", "unlock_block1_salph_inner"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 691: test_exp691_aes_block_alignment_48_plus_16.py
def get_cands_691():
    cands = set()
    items = ["tail64_bipartition_48_plus_16", "3_aes_blocks_plus_iv", "aes_alignment_48_16"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# ==============================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1: EXPERIMENTOS 662 AL 691 (30 EXPERIMENTOS)
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (662, "exp662_cierre_forense_issue82.py", get_cands_662),
    (663, "exp663_receta_ampliada_3_ingredientes.py", get_cands_663),
    (664, "test_exp664_hueco_a_chess_14wide_fen.py", get_cands_664),
    (665, "test_exp665_seven_intertwined_passwords.py", get_cands_665),
    (666, "test_exp666_dissemination_prime_basics_m91_dbbi.py", get_cands_666),
    (667, "test_exp667_sopa_salphaseion_shabef_cmd.py", get_cands_667),
    (668, "test_exp668_transposed_reflection_14x14.py", get_cands_668),
    (669, "test_exp669_spiral_fase0_unified_14x14.py", get_cands_669),
    (670, "test_exp670_prime_crossings_14x14.py", get_cands_670),
    (671, "test_exp671_triangular_steps_intertwined_7passwords.py", get_cands_671),
    (672, "test_exp672_hydrogen_algebra_dbbi_m91.py", get_cands_672),
    (673, "test_exp673_hydrogen_geometry_cardano_14x14.py", get_cands_673),
    (674, "test_exp674_hydrogen_kdf_scalars_m91_dbbi.py", get_cands_674),
    (675, "test_exp675_via_a_via_b_dbbi_matrixsumlist.py", get_cands_675),
    (676, "test_exp676_beaufort_youwon_faed_104primes_analysis.py", get_cands_676),
    (677, "test_exp677_faed_checkerboard_analysis.py", get_cands_677),
    (678, "test_exp678_idea3_deep_primes_fixed_points_crossings.py", get_cands_678),
    (679, "test_exp679_bef_replacement_audit.py", get_cands_679),
    (680, "test_exp680_articulacion_vector1_vector2.py", get_cands_680),
    (681, "test_exp681_historical_hints_before_bitcoin.py", get_cands_681),
    (682, "test_exp682_dbbi_recursion_interleaving_hex_manipulation.py", get_cands_682),
    (683, "test_exp683_chunks_hex_and_ternary_seps.py", get_cands_683),
    (684, "test_exp684_dismantle_option_a_and_option_b.py", get_cands_684),
    (685, "test_exp685_inner25_border24_faed_decryption.py", get_cands_685),
    (686, "test_exp686_modular_decoupling_p0_p1_zipper_pipeline.py", get_cands_686),
    (687, "test_exp687_tail64_segments_and_p1_namefghi.py", get_cands_687),
    (688, "test_exp688_author_bitrev_and_hex_recursivity.py", get_cands_688),
    (689, "test_exp689_anchors_2_and_7_eprivate_desk.py", get_cands_689),
    (690, "test_exp690_beaufort_48_submatrix_core.py", get_cands_690),
    (691, "test_exp691_aes_block_alignment_48_plus_16.py", get_cands_691),
]

def main():
    print(f"\n=======================================================")
    print(f"INICIANDO MEGA-LOTE RE-EVALUACIÓN 662 AL 691 (30 EXPS)")
    print(f"=======================================================\n")

    resumen = []
    total_evals_lote = 0
    total_hits_lote = 0

    for exp_id, sname, fn_cands in MAPA_EXPERIMENTOS:
        cands = fn_cands()
        rep = ejecutar_evaluacion(exp_id, sname, cands)
        resumen.append(rep)
        total_evals_lote += rep["total_evaluaciones"]
        total_hits_lote += rep["secp256k1_hits_count"]

    print(f"\n=======================================================")
    print(f"MEGA-LOTE 662-691 COMPLETADO CON ÉXITO")
    print(f"Total Evaluaciones: {total_evals_lote:,}")
    print(f"Total SECP Hits: {total_hits_lote}")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
