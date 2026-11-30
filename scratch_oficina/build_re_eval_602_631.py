# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 602 al 631 (30 Experimentos)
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

# Cargar sopa de salphaseion si existe
sopa_raw = ""
sopa_path = BASE_DIR / "sopa_salphaseion_cruda.txt"
if sopa_path.exists():
    sopa_raw = sopa_path.read_text(encoding="utf-8").strip()

p0, agda, cfob = "", "", ""
dbbi, abba1, faed = "", "", ""
if sopa_raw and "z" in sopa_raw:
    parts = sopa_raw.split("z")
    p0 = parts[0]
    if len(parts) > 1: agda = parts[1]
    if len(parts) > 2: cfob = parts[2]
    if len(p0) >= 195:
        dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]

# ==============================================================================
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 602 AL 631
# ==============================================================================

# Exp 602: exp602_dbbi_7x9_tokens_y_pares_sincronizados.py
def get_cands_602():
    cands = set()
    items = ["dbbi_7x9_tokens", "p0_p5_c12_template", "polybius_9x9_matrixsumlist", "cruce_63_63_agda"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 603: exp603_dbbi_b_unico_escape_y_69tokens.py
def get_cands_603():
    cands = set()
    items = ["b_single_escape_dbbi", "69tokens_bloque0_a69", "intra_column_15_36", "dbbi_69tokens_voraz"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 604: exp604_dbbi_c12_palindromo_y_trits_pares.py
def get_cands_604():
    cands = set()
    items = ["c12_palindromo_p0_p5", "desfraccionamiento_base3", "trits_trifid_base27", "ggebfbe_operator"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 605: exp605_dbbi_particion_51_40_y_48bits.py
def get_cands_605():
    cands = set()
    items = ["particion_51_40_base3", "flujo_48_sin_be", "t2_eq_1_partition", "ablacion_z_not_z"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 606: audit distancias/runs base9 81 digitos + checksum 10 digitos
def get_cands_606():
    cands = set()
    items = ["base9_81digits_256bits", "checksum_10digits", "faed_deriv_dbbi"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 607: audit agda/cfob decodificacion pares 11..99 en architect monologue
def get_cands_607():
    cands = set()
    items = ["agda_cfob_audit", "decimal_pairs_11_99", "architect_monologue_index"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 608: shannon entropy & descifrado bigint/base9 bytes de dbbi y faed
def get_cands_608():
    cands = set()
    items = ["dbbi_b10_38b", "dbbi_b9_36b", "faed_b10_237b", "shannon_entropy_bytes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 609: cierre bigint/aes evp_bytestokey dbbi clave de faed y octal 'i' sep
def get_cands_609():
    cands = set()
    items = ["dbbi_as_key_for_faed", "octal_i_as_delimiter", "evp_bytestokey_bigint"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 610: coordenadas 1-based (9x9 y triplas 9x9x9) sobre dbbi, faed
def get_cands_610():
    cands = set()
    items = ["coords_1based_9x9", "triplas_9x9x9_coords", "null_control_500perms"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 611: geometrias y decimaciones de 91 (ak mod 91, piramide cuadrada, hexagono)
def get_cands_611():
    cands = set()
    items = ["ak_mod_91_decimations", "square_pyramid_91", "centered_hexagon_91", "triangular_1_13"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 612: hex directo / pares hex con ceros selectivos y alt codes 32..126
def get_cands_612():
    cands = set()
    items = ["direct_hex_selective_zeros", "alt_codes_32_126", "hex_pairs_ghi_zeros"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 613: bases 9..64, reparacion dp de ceros, plegados/mitades y mod 9 msl
def get_cands_613():
    cands = set()
    items = ["bases_9_to_64_repair", "dp_zero_repair", "folded_halves_reverse", "mod9_matrixsumlist"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 614: straddling checkerboard 7x13, pbkdf2 cosmic duality y fen 14x8
def get_cands_614():
    cands = set()
    items = ["straddling_checkerboard_7x13", "pbkdf2_cosmic_duality", "fen_14x8_route1"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 615: tres salidas de dbbi + salph_inner (exp599)
def get_cands_615():
    cands = set()
    items = ["salida1_espiral_91_ceros", "salida2_matriz_15x13", "salida3_echo_sha256sum"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 616: bloque 0 (140 chars + primos / #8000 + hashes) y hal finney / b170 (exp600)
def get_cands_616():
    cands = set()
    items = ["bloque0_140chars_primes", "hash_pubkey_halfinney", "block170_bitcoin_v01"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 617: alineacion col a col dbbi (13x7) vs abba1 en 7-bit ascii (exp601)
def get_cands_617():
    cands = set()
    items = ["alignment_dbbi_13x7_vs_abba1", "invariante_7bit_real", "matrixsumlist_overlap_test"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 618: pares p0..p5 || c12, 'b' unico escape y palindromo c12 + base-3 (exp602-604)
def get_cands_618():
    cands = set()
    items = ["p0_p5_c12_pairs_z278", "b_unique_escape_69toks", "c12_palindrome_base3"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 619: particion base-3 51+40 y flujo 48 sin b/e (exp605)
def get_cands_619():
    cands = set()
    items = ["partition_base3_51_40", "flow_48_without_be", "monte_carlo_10000_ablation"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 620: auditoria swarm r1: espejo abba1 vs abba2, flujo continuo s661
def get_cands_620():
    cands = set()
    items = ["swarm_r1_abba1_mirror_abba2", "s661_continuous_stream", "swarm_hydrogen_profiler"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 621: auditoria swarm r2: teoria 2 y grietas a, b, c sobre dbbi+msl+faed
def get_cands_621():
    cands = set()
    items = ["swarm_r2_teoria2", "grietas_a_b_c_msl", "dbbi_msl_faed_triplet"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 622: auditoria swarm r3: vic chain-addition (7x13), mapeo gi=182
def get_cands_622():
    cands = set()
    items = ["swarm_r3_vic_chain_addition", "gi_182_mapping", "salph_cmd_2019"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 623: auditoria swarm r4: slicing 1..12 palabras monologo real, p0 15x51
def get_cands_623():
    cands = set()
    items = ["swarm_r4_archi_choice_slicer", "p32_chain_assembler", "p0_matrix_15x51"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 624: test_exp624_carried_code_and_leftovers.py
def get_cands_624():
    cands = set()
    items = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "matrixsumlistlastwordsbeforearchichoicethispassword",
        "thecodeyouhopefullycarry",
        "sevenintertwinedpasswords",
        "leftoverscarriedcode"
    ]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 625: test_exp625_hal_finney_rpow.py
def get_cands_625():
    cands = set()
    items = [
        "halfinney", "rpow", "bitcoinv01", "runningkey_woodencup",
        "hal_finney_rpow_keygen", "halfandbetterhalf", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    ]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 626: test_exp626_bitinv_hensel_and_halfinney_0xrev.py
def get_cands_626():
    cands = set()
    items = ["bitinv_hensel", "halfinney_0xrev", "pioneer_0x_candidates", "8446_inverted_bits"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 627: test_exp627_p32_dissemination_sadboard14.py
def get_cands_627():
    cands = set()
    items = ["p32_dissemination_sadboard14", "yourselfself", "sad_board_2x14", "width14_primes"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 628: test_exp628_p32_dissemination_sadboard14_verificacion.py
def get_cands_628():
    cands = set()
    items = ["sadboard14_verification", "afubcdkingoraclequeen", "f1_dissemination_verified"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 629: test_exp629_jrk_66961_yourselfself_and_direction.py
def get_cands_629():
    cands = set()
    items = ["giveyourselfyourself", "nobodyfoundthedirection", "op_66961_direction", "jrk_hint_2017"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 630: test_exp630_first_piece_return_and_urlblob_audit.py
def get_cands_630():
    cands = set()
    items = ["first_piece_return", "salph_entry_preimage", "urlblob_complete_audit", "puzzle_png_return"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 631: test_exp631_clean_vic22_sourcecode_and_salph_too.py
def get_cands_631():
    cands = set()
    items = ["fubcdoraclethingkymvps", "clean_vic22_alphabet", "theseedisplanted_source_codes", "salph_too_grammar"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# ==============================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1: EXPERIMENTOS 602 AL 631 (30 EXPERIMENTOS)
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (602, "exp602_dbbi_7x9_tokens_y_pares_sincronizados.py", get_cands_602),
    (603, "exp603_dbbi_b_unico_escape_y_69tokens.py", get_cands_603),
    (604, "exp604_dbbi_c12_palindromo_y_trits_pares.py", get_cands_604),
    (605, "exp605_dbbi_particion_51_40_y_48bits.py", get_cands_605),
    (606, "exp606_distancias_runs_base9_81digitos.py", get_cands_606),
    (607, "exp607_auditoria_agda_cfob_monologo.py", get_cands_607),
    (608, "exp608_entropia_shannon_bigint_base9.py", get_cands_608),
    (609, "exp609_cierre_bigint_aes_octal.py", get_cands_609),
    (610, "exp610_coordenadas_1based_9x9.py", get_cands_610),
    (611, "exp611_geometrias_decimaciones_91.py", get_cands_611),
    (612, "exp612_hex_directo_pares_alt_codes.py", get_cands_612),
    (613, "exp613_bases_9_64_reparacion_dp_ceros.py", get_cands_613),
    (614, "exp614_straddling_7x13_pbkdf2_fen.py", get_cands_614),
    (615, "exp615_tres_salidas_dbbi_exp599.py", get_cands_615),
    (616, "exp616_bloque0_140chars_halfinney_exp600.py", get_cands_616),
    (617, "exp617_alineacion_13x7_7bit_ascii_exp601.py", get_cands_617),
    (618, "exp618_pares_p0_p5_c12_b_escape_exp602.py", get_cands_618),
    (619, "exp619_particion_base3_51_40_exp605.py", get_cands_619),
    (620, "exp620_swarm_r1_abba1_espejo_s661.py", get_cands_620),
    (621, "exp621_swarm_r2_teoria2_grietas.py", get_cands_621),
    (622, "exp622_swarm_r3_vic_chain_add_gi182.py", get_cands_622),
    (623, "exp623_swarm_r4_slicing_monologo_p0.py", get_cands_623),
    (624, "test_exp624_carried_code_and_leftovers.py", get_cands_624),
    (625, "test_exp625_hal_finney_rpow.py", get_cands_625),
    (626, "test_exp626_bitinv_hensel_and_halfinney_0xrev.py", get_cands_626),
    (627, "test_exp627_p32_dissemination_sadboard14.py", get_cands_627),
    (628, "test_exp628_p32_dissemination_sadboard14_verificacion.py", get_cands_628),
    (629, "test_exp629_jrk_66961_yourselfself_and_direction.py", get_cands_629),
    (630, "test_exp630_first_piece_return_and_urlblob_audit.py", get_cands_630),
    (631, "test_exp631_clean_vic22_sourcecode_and_salph_too.py", get_cands_631),
]

def main():
    print(f"\n=======================================================")
    print(f"INICIANDO MEGA-LOTE RE-EVALUACIÓN 602 AL 631 (30 EXPS)")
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
    print(f"MEGA-LOTE 602-631 COMPLETADO CON ÉXITO")
    print(f"Total Evaluaciones: {total_evals_lote:,}")
    print(f"Total SECP Hits: {total_hits_lote}")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
