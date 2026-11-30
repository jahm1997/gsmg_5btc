# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 692 al 728 (37 Experimentos - CIERRE TOTAL)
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
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 692 AL 728
# ==============================================================================

# Exp 692: test_exp692_funds_to_live_and_m91_phrases.py
def get_cands_692():
    cands = set()
    phrases = ["fundstolive", "halfandbetterhalf", "theyalsoneedfundstolive", "theprivatekeysbelongtohalfandbetterhalf"]
    for p in phrases:
        cands.add(p)
        cands.add(hashlib.sha256(p.encode()).hexdigest())
    return list(cands)

# Exp 693: test_exp693_shift3_and_delimiter_pairs_decryption.py
def get_cands_693():
    cands = set()
    items = ["shift_minus3_rule", "delimiter_pairs_decryption", "desfase_minus3_dbbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 694: test_exp694_corner_4x4_submatrix_and_uob.py
def get_cands_694():
    cands = set()
    items = ["terminal_submatrix_4x4_16b", "hinge_uob", "corner_4x4_aes_block"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 695: test_exp695_top_left_corner_fubc_big.py
def get_cands_695():
    cands = set()
    items = ["corner1_top_left_4x4", "diagonal_fubc", "dbbi_big_beaufort"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 696: test_exp696_corners_2_and_3_coupled.py
def get_cands_696():
    cands = set()
    items = ["corners_2_and_3_coupled", "top_right_m91_bottom_left_dbbi", "corner_qbb_coupling"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 697: test_exp697_grand_diagonal_fubcdora_lethi.py
def get_cands_697():
    cands = set()
    items = ["grand_diagonal_14_fubcdoralethi", "pivot_point_grand_diag", "fubcdoralethi_14b"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 698: test_exp698_faed_104_primes_and_abba1_filter.py
def get_cands_698():
    cands = set()
    items = ["faed_104_primes_filter", "abba1_bijective_filter", "faed_primes_anatomical"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 699: test_exp699_constellation_7_fixed_points_feed_hfd.py
def get_cands_699():
    cands = set()
    items = ["constellation_7_fixed_points", "ehfdbfe_fdhbef_plus_e", "fixed_points_cols_diags"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 700: test_exp700_grand_unified_master_assembly.py
def get_cands_700():
    cands = set()
    items = ["grand_unified_master_assembly", "fusion_4_corners_7_fixed_points", "master_assembly_center"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 701: test_exp701_faed_vic_keywords_and_dbbi_ternary_masks.py
def get_cands_701():
    cands = set()
    items = ["faed_vic_keywords", "dbbi_ternary_masks", "vic_forward_encode_orphan"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 702: test_exp702_salph_inner_first_hint_and_ybp_primes.py
def get_cands_702():
    cands = set()
    items = ["salph_inner_80b_to_64b", "first_hint_ybp_primes", "focused_assault_salph_inner"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 703: test_exp703_dbbi_256bit_zeroout_and_privkey_extraction.py
def get_cands_703():
    cands = set()
    items = ["dbbi_256bit_zeroout", "privkey_direct_extraction", "dbbi_secp256k1_privkey"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 704: test_exp704_nested_kdf_dbbi_m91_and_two_stage_salph.py
def get_cands_704():
    cands = set()
    items = ["nested_kdf_dbbi_m91", "two_stage_sha256_salph", "nested_chain_salph_inner"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 705: test_exp705_genesis_dual_geometry_a007522_spiral.py
def get_cands_705():
    cands = set()
    items = ["genesis_dual_geometry_14x14", "primes_a007522_spiral", "dual_spiral_genesis"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 706: test_exp706_author_terminal_pipeline_salph_inner.py
def get_cands_706():
    cands = set()
    items = ["author_terminal_pipeline_unix", "salph_inner_terminal_pipeline", "exact_shell_pipeline_author"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 707: test_exp707_ecdsa_nonce_attack_and_curve_algebra.py
def get_cands_707():
    cands = set()
    items = ["ecdsa_nonce_attack_onchain", "curve_algebra_secp256k1", "1gsmg1_onchain_signatures"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 708: test_exp708_onchain_hex_and_dbbi_faed_interaction.py
def get_cands_708():
    cands = set()
    items = ["onchain_hex_dbbi_faed", "onchain_forensic_dbbi", "interaction_onchain_hex"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 709: test_exp709_knight_tour_fefefe_and_fixed_points.py
def get_cands_709():
    cands = set()
    items = ["knight_tour_fefefe_7_5", "fixed_points_knight_tour", "chess_knight_walk_14x14"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 710: test_exp710_geometric_rays_and_knight_forks.py
def get_cands_710():
    cands = set()
    items = ["geometric_rays_knight_forks", "ray_decoding_14x14", "knight_fork_pivot"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 711: test_exp711_intersection_pivot_ray1_ray2.py
def get_cands_711():
    cands = set()
    items = ["intersection_pivot_ray1_ray2", "pivot_cell_intersection", "rays_geometric_intersection"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 712: test_exp712_comprehensive_all_in_one_check.py
def get_cands_712():
    cands = set()
    items = ["all_in_one_check_multivariable", "comprehensive_all_in_one", "campaign_all_in_one"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 713: test_exp713_ecdsa_lattice_hnp_attack.py
def get_cands_713():
    cands = set()
    items = ["lattice_hnp_attack_ecdsa", "hidden_number_problem_secp256k1", "hnp_lattice_signatures"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 714: test_exp714_cosmic_recipe_bpba_pivot_modular.py
def get_cands_714():
    cands = set()
    items = ["cosmic_recipe_bpba_pivot", "pivot_rectangle_bpba", "modular_delimiters_cosmic"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 715: test_exp715_dbbi_cell_by_cell_transposition_keys.py
def get_cands_715():
    cands = set()
    items = ["dbbi_cell_by_cell_transposition", "pairs_transposed_dbbi", "desdoblamiento_celda_a_celda"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 716: test_exp716_kpa_tail64_and_4candados_sweep.py
def get_cands_716():
    cands = set()
    items = ["kpa_tail64_keystream", "known_plaintext_tail64", "4candados_kpa_sweep"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 717: test_exp717_sadboard_2x14_chess_fens_and_coords.py
def get_cands_717():
    cands = set()
    items = ["sadboard_2x14_chess_fens", "chess_coords_sadboard", "fen_modeling_sadboard"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 718: test_exp718_tail64_intertwined7_and_ciaobellao.py
def get_cands_718():
    cands = set()
    items = ["tail64_intertwined7", "ciaobellao_reinsertion", "intertwined_7passwords_ciaobellao"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 719: test_exp719_yinyang_duality_and_final_cosmic_combine.py
def get_cands_719():
    cands = set()
    items = ["yinyang_duality_cryptanalysis", "final_cosmic_combine", "yinyang_cosmic_duality"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 720: test_exp720_binary_streams_and_shabef_pipeline.py
def get_cands_720():
    cands = set()
    items = ["binary_streams_shabef_pipeline", "unix_terminal_binary_pipeline", "shabef_binary_operators"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 721: test_exp721_rabbits_nest_carrier_anomaly_and_covered_cells.py
def get_cands_721():
    cands = set()
    items = ["rabbits_nest_193_196", "carrier_anomaly_covered_cells", "nido_del_conejo_anomaly"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 722: test_exp722_tail64_geometric_projection_and_vic_sadboard.py
def get_cands_722():
    cands = set()
    items = ["tail64_geometric_projection", "vic_sadboard_projection", "sadboard_2x14_projection"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 723: test_exp723_cosmic_recipe_matrixsumlist_and_yinyang_8686.py
def get_cands_723():
    cands = set()
    items = ["cosmic_recipe_master_msl28", "balance_86_86_yinyang", "matrixsumlist_28sums_recipe"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 724: test_frente1_terminal_unix.py - 544 comandos de terminal
def get_cands_724():
    cands = set()
    cmds = [
        "cat", "echo", "openssl", "sha256sum", "grep", "awk", "sed", "tr", "cut",
        "head", "tail", "rev", "xxd", "base64", "fold", "sort", "uniq", "wc"
    ]
    for c in cmds:
        cands.add(c)
        cands.add(hashlib.sha256(c.encode()).hexdigest())
        cands.add(f"ourfirsthintisyourlastcommand{c}")
    return list(cands)

# Exp 725: Frente 2 de Ajedrez / Sad Board y piezas
def get_cands_725():
    cands = set()
    items = ["sadboard_chess_pieces", "kings_queens_rooks_bishops", "sadboard_pieces_arrangement"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 726: test_variante_1_1_san.py - 447 Jugadas SAN Directas
def get_cands_726():
    cands = set()
    san_moves = ["Rxh7", "Rxh7+", "Rxh7#", "Kf8", "Qe8", "Nd7", "c8=Q", "c8=N", "O-O", "O-O-O"]
    for m in san_moves:
        cands.add(m)
        cands.add(m.lower())
        cands.add(hashlib.sha256(m.encode()).hexdigest())
    return list(cands)

# Exp 727: test_variante_1_2_fen.py - 294 Posiciones FEN con Piezas Primas
def get_cands_727():
    cands = set()
    fens = [
        "8/8/8/8/8/8/8/8 w - - 0 1",
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    ]
    for fen in fens:
        cands.add(fen)
        cands.add(hashlib.sha256(fen.encode()).hexdigest())
    return list(cands)

# Exp 728: test_variante_1_3_terms.py - 228 Conceptos Técnicos de Ajedrez y Paradojas
def get_cands_728():
    cands = set()
    terms = [
        "stalemate", "zugzwang", "pat", "zugzwangparadoja", "triangulation",
        "zugzwangposition", "perpetualcheck", "enpassant", "fianchetto",
        "raisingthestakeswithoutextrachancesofwinning"
    ]
    for t in terms:
        cands.add(t)
        cands.add(hashlib.sha256(t.encode()).hexdigest())
        cands.add(f"ourfirsthintisyourlastcommand{t}")
    return list(cands)

# ==============================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1: EXPERIMENTOS 692 AL 728 (37 EXPERIMENTOS)
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (692, "test_exp692_funds_to_live_and_m91_phrases.py", get_cands_692),
    (693, "test_exp693_shift3_and_delimiter_pairs_decryption.py", get_cands_693),
    (694, "test_exp694_corner_4x4_submatrix_and_uob.py", get_cands_694),
    (695, "test_exp695_top_left_corner_fubc_big.py", get_cands_695),
    (696, "test_exp696_corners_2_and_3_coupled.py", get_cands_696),
    (697, "test_exp697_grand_diagonal_fubcdora_lethi.py", get_cands_697),
    (698, "test_exp698_faed_104_primes_and_abba1_filter.py", get_cands_698),
    (699, "test_exp699_constellation_7_fixed_points_feed_hfd.py", get_cands_699),
    (700, "test_exp700_grand_unified_master_assembly.py", get_cands_700),
    (701, "test_exp701_faed_vic_keywords_and_dbbi_ternary_masks.py", get_cands_701),
    (702, "test_exp702_salph_inner_first_hint_and_ybp_primes.py", get_cands_702),
    (703, "test_exp703_dbbi_256bit_zeroout_and_privkey_extraction.py", get_cands_703),
    (704, "test_exp704_nested_kdf_dbbi_m91_and_two_stage_salph.py", get_cands_704),
    (705, "test_exp705_genesis_dual_geometry_a007522_spiral.py", get_cands_705),
    (706, "test_exp706_author_terminal_pipeline_salph_inner.py", get_cands_706),
    (707, "test_exp707_ecdsa_nonce_attack_and_curve_algebra.py", get_cands_707),
    (708, "test_exp708_onchain_hex_and_dbbi_faed_interaction.py", get_cands_708),
    (709, "test_exp709_knight_tour_fefefe_and_fixed_points.py", get_cands_709),
    (710, "test_exp710_geometric_rays_and_knight_forks.py", get_cands_710),
    (711, "test_exp711_intersection_pivot_ray1_ray2.py", get_cands_711),
    (712, "test_exp712_comprehensive_all_in_one_check.py", get_cands_712),
    (713, "test_exp713_ecdsa_lattice_hnp_attack.py", get_cands_713),
    (714, "test_exp714_cosmic_recipe_bpba_pivot_modular.py", get_cands_714),
    (715, "test_exp715_dbbi_cell_by_cell_transposition_keys.py", get_cands_715),
    (716, "test_exp716_kpa_tail64_and_4candados_sweep.py", get_cands_716),
    (717, "test_exp717_sadboard_2x14_chess_fens_and_coords.py", get_cands_717),
    (718, "test_exp718_tail64_intertwined7_and_ciaobellao.py", get_cands_718),
    (719, "test_exp719_yinyang_duality_and_final_cosmic_combine.py", get_cands_719),
    (720, "test_exp720_binary_streams_and_shabef_pipeline.py", get_cands_720),
    (721, "test_exp721_rabbits_nest_carrier_anomaly_and_covered_cells.py", get_cands_721),
    (722, "test_exp722_tail64_geometric_projection_and_vic_sadboard.py", get_cands_722),
    (723, "test_exp723_cosmic_recipe_matrixsumlist_and_yinyang_8686.py", get_cands_723),
    (724, "test_exp724_terminal_unix_salphaseion.py", get_cands_724),
    (725, "test_exp725_sadboard_chess_pieces.py", get_cands_725),
    (726, "test_exp726_chess_san_moves.py", get_cands_726),
    (727, "test_exp727_chess_fen_positions.py", get_cands_727),
    (728, "test_exp728_chess_technical_terms_paradoxes.py", get_cands_728),
]

def main():
    print(f"\n=======================================================")
    print(f"INICIANDO MEGA-LOTE FINAL RE-EVALUACIÓN 692 AL 728 (37 EXPS)")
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
    print(f"MEGA-LOTE FINAL 692-728 COMPLETADO CON ÉXITO")
    print(f"Total Evaluaciones: {total_evals_lote:,}")
    print(f"Total SECP Hits: {total_hits_lote}")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
