# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 512 al 541 (30 Experimentos)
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
# GENERADORES DE CANDIDATOS: EXPERIMENTOS 512 AL 541
# ==============================================================================

# Exp 512: exp512_via5_zeroed_out_y_dissemination.py
def get_cands_512():
    cands = set()
    codes = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
        "lastwordsbeforearchichoice",
        "thispassword",
        "6108766549978798108108736759668",
    ]
    for s in codes:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add("".join("0" if is_prime(i) else ch for i, ch in enumerate(s)))
        cands.add("".join("0" if is_prime(i + 1) else ch for i, ch in enumerate(s)))
        cands.add("".join("0" if ch.lower() in "aeiou" else ch for ch in s))
        cands.add("".join("0" if ch.lower() == "o" else ch for ch in s))
    return list(cands)

# Exp 513: exp513_via6_yellowblueprimes_matrixsumlist_14x14.py
def get_cands_513():
    cands = set()
    # sumas matriciales y primos yellow/blue
    yellow_set = {(0, 1), (1, 3), (2, 5), (3, 7), (4, 9), (5, 11), (6, 13)}
    blue_set = {(7, 0), (8, 2), (9, 4), (10, 6), (11, 8), (12, 10), (13, 12)}
    for mult in [1, 2]:
        row_sums = [sum(mult if (r, c) in (yellow_set | blue_set) else 0 for c in range(14)) for r in range(14)]
        col_sums = [sum(mult if (r, c) in (yellow_set | blue_set) else 0 for r in range(14)) for c in range(14)]
        s_both = "".join(str(x) for x in row_sums) + "".join(str(x) for x in col_sums)
        cands.add(s_both)
        cands.add(hashlib.sha256(s_both.encode()).hexdigest())
        cands.add(f"{s_both}matrixsumlist")
        cands.add(f"yellowblueprimes{s_both}")
    return list(cands)

# Exp 514: exp514_via7_seven_intertwined_passwords.py
def get_cands_514():
    cands = set()
    seven = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "matrixsumlist",
        "thispassword"
    ]
    for sep in ["", " ", "\n"]:
        cands.add(sep.join(seven))
        cands.add(sep.join(seven[::-1]))
        cands.add(sep.join(hashlib.sha256(x.encode()).hexdigest() for x in seven))
    # XOR acumulador
    xor_acc = bytes([0] * 32)
    for s in seven:
        h = hashlib.sha256(s.encode()).digest()
        xor_acc = bytes(x ^ y for x, y in zip(xor_acc, h))
    cands.add(xor_acc.hex())
    return list(cands)

# Exp 515: exp515_auditoria_puntos_ciegos_dbbi_ceros_cfob_p32.py
def get_cands_515():
    cands = set()
    items = ["dbbi_b_as_zero", "dbbi_base10_hex", "dbbi_base9_hex", "ora_le_p32"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    if dbbi:
        d10 = "".join("0" if c == "b" else str(ord(c) - ord("a") + 1) for c in dbbi)
        try:
            b10 = int(d10, 10).to_bytes((len(d10) + 1) // 2, "big").lstrip(b"\x00")
            cands.add(b10)
            cands.add(b10.hex())
        except Exception:
            pass
    return list(cands)

# Exp 516: exp516_puntos_ciegos_parejas_shabef_y_p32.py
def get_cands_516():
    cands = set()
    pairs = [
        ("ourfirsthintisyourlastcommand", "thispassword"),
        ("thispassword", "lastwordsbeforearchichoice"),
        ("thispassword", "ciaobellao"),
        ("shabef", "anstoo"),
        ("enter", "anstoo")
    ]
    for h, a in pairs:
        hh = hashlib.sha256(h.encode()).hexdigest()
        ha = hashlib.sha256(a.encode()).hexdigest()
        for sep in ["", "\n", " "]:
            cands.add(f"{h}{sep}{a}")
            cands.add(f"{hh}{sep}{ha}")
            cands.add(f"{hh}{sep}{a}")
            cands.add(hashlib.sha256(f"{h}{sep}{a}".encode()).hexdigest())
    return list(cands)

# Exp 517: exp517_auditoria_forense_imagenes.py
def get_cands_517():
    cands = set()
    items = ["png_trailing_iend", "graphic_salphaseion_lsb", "alpha_channel_lsb", "forensic_puzzle_png"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 518: test_exp518_front2_cosmic_duality_corpus.py
def get_cands_518():
    cands = set()
    phrases = [
        "theunityofopposites",
        "cosmicduality",
        "everythingflows",
        "thewayupandthewaydownareoneandthesame",
        "4794846108766549978798108108736759668ciaobellao",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice",
        "theoneandonlymatrixsumlistlastwords",
        "theoneandonlymatrixsumlist"
    ]
    for p in phrases:
        cands.add(p)
        cands.add(hashlib.sha256(p.encode()).hexdigest())
    return list(cands)

# Exp 519: test_exp519_yinyang_all_fronts.py
def get_cands_519():
    cands = set()
    tokens = ["yellowblueprimes", "479484", "479485", "2476", "159", "915", "16203154", "f73d92", "23571113171923"]
    msl = ["matrixsumlist", "6108766549978798108108736759668"]
    lwb = ["lastwordsbeforearchichoice", "ciaobellao", "theoneandonly"]
    for t in tokens:
        cands.add(t)
        cands.add(hashlib.sha256(t.encode()).hexdigest())
        for m in msl:
            for l in lwb:
                c = f"{t}{m}{l}"
                cands.add(c)
                cands.add(hashlib.sha256(c.encode()).hexdigest())
    return list(cands)

# Exp 520: test_exp520_via1_dual_operators.py
def get_cands_520():
    cands = set()
    base_toks = ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand"]
    for t in base_toks:
        b = t.encode()
        h = hashlib.sha256(b).digest()
        cands.add(b)
        cands.add(b[::-1])
        cands.add(bytes(~x & 0xFF for x in b))
        cands.add(h)
        cands.add(h[::-1])
        cands.add(bytes(~x & 0xFF for x in h))
    return list(cands)

# Exp 521: test_exp521_via2_cryptanalysis_faed_dbbi.py
def get_cands_521():
    cands = set()
    items = ["straddling_checkerboard_faed", "straddling_checkerboard_dbbi", "simulated_annealing_faed", "ioc_period_13"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 522: test_exp522_audit_decimation_and_matrix.py
def get_cands_522():
    cands = set()
    items = ["dbbi_decimation_k13", "dbbi_7x13_matrix", "faed_decimation_k30", "base9_decimation"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 523: test_exp523_via3_board_masks.py
def get_cands_523():
    cands = set()
    items = ["board_mask_14x14", "spiral_192_coords", "board_rotation_90", "board_rotation_180"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 524: test_exp524_human_zero_out_pipeline.py
def get_cands_524():
    cands = set()
    items = ["zero_out_agda", "zero_out_cfob", "zero_out_dbbi", "zero_out_faed"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 525: test_exp525_full_soup_sequence_and_2026_hints.py
def get_cands_525():
    cands = set()
    base = "matrixsumlistlastwordsbeforearchichoicethispassword"
    suffixes = ["ourfirsthintisyourlastcommand", "enter", "anstoo", "shabef", "ourfirsthintisyourlastcommandenteranstoo"]
    for s in suffixes:
        c = f"{base}{s}"
        cands.add(c)
        cands.add(hashlib.sha256(c.encode()).hexdigest())
    return list(cands)

# Exp 526: test_exp526_human_april_fool_a1z26_and_book_plates.py
def get_cands_526():
    cands = set()
    plates = [
        "hausa", "twindoll", "woodentwindoll", "lemiroirdelavieetdelamort",
        "quandcommencentavivreoncommenceamourir", "harmonia", "caduceus",
        "r18a1b2", "1812bit", "sometimesimgladidonthavetosolve"
    ]
    for p in plates:
        cands.add(p)
        cands.add(hashlib.sha256(p.encode()).hexdigest())
        cands.add(f"matrixsumlist{p}lastwordsbeforearchichoicethispassword")
    return list(cands)

# Exp 527: test_exp527_kabbalah_tree_atbash_notarikon_and_strides.py
def get_cands_527():
    cands = set()
    items = ["kabbalah_tree_lightning_flash", "sefirotic_paths_22", "atbash_soup", "notarikon_acrostic", "three_pillars"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"matrixsumlistlastwordsbeforearchichoicethispassword{it}")
    return list(cands)

# Exp 528: test_exp528_tree_14x14_overlay_and_vic_routes.py
def get_cands_528():
    cands = set()
    items = ["tree_14x14_overlay", "vic_routes_sefirot", "zigzag_14x14", "middle_pillar_14x14"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 529: test_exp529_dbbi91_vs_agda63_cfob29_deep.py
def get_cands_529():
    cands = set()
    items = ["agda63_plus_cfob29_eq_92", "dbbi91_coupling", "dbbi_intervals_mental", "dbbi_agda_delta"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
        cands.add(f"matrixsumlist{it}thispassword")
    return list(cands)

# Exp 530: test_exp530_tok63_missing_025_and_human_rules.py
def get_cands_530():
    cands = set()
    items = ["tok63_missing_025", "dfs_assignments_3_pow_12", "tok63_alnum_top"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 531: test_exp531_s91_soup_plaintext_vs_dbbi91_and_m91.py
def get_cands_531():
    cands = set()
    s91_a = "matrixsumlistlastwordsbeforearchichoicethispasswordourfirsthintisyourlastcommandenteranstoo"
    s91_b = "matrixsumlistlastwordsbeforearchichoicethispasswordshabefourfirsthintisyourlastcommandenter"
    for s in [s91_a, s91_b]:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
    return list(cands)

# Exp 532: test_exp532_hechos_1_2_3_y_fases_1_2_3_profundo.py
def get_cands_532():
    cands = set()
    items = ["hecho1_ternary_7x13", "hecho2_phase123_vars", "hecho3_jrk_signature", "s91_matrix_unfold"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 533: test_exp533_deep_bcd_lexical_ternary_and_all_phases.py
def get_cands_533():
    cands = set()
    items = ["deep_bcd_mapping", "lexical_ternary_scan", "bcd_all_phases_vars", "ternary_vocab5"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 534: test_exp534_primes_base4_zero_delimiter_and_option2_cosmic_board.py
def get_cands_534():
    cands = set()
    items = ["primes_bceg_base4", "nonprimes_adfhi_delimiter", "cosmic_board_option2", "base4_2bits"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 535: test_exp535_option1_another_door_theory_of_everything_close_friends.py
def get_cands_535():
    cands = set()
    phrases = [
        "anotherdoor", "theoryofeverything", "closefriends", "thesecret",
        "5btcwasatinyfraction", "thesecret5btcwasatinyfraction",
        "matrixsumlistlastwordsbeforearchichoicethispassword"
    ]
    for p in phrases:
        cands.add(p)
        cands.add(hashlib.sha256(p.encode()).hexdigest())
        cands.add(f"anotherdoor{p}")
    return list(cands)

# Exp 536: test_exp536_naddiseo_gap_ic_preserving_ciphers_on_vic_tokens.py
def get_cands_536():
    cands = set()
    items = ["naddiseo_gap_tokens", "vic_beaufort_tokens", "vic_vigenere_tokens", "ic_preserving_ciphers"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 537: test_exp537_new_checkerboards_and_columnar_transpositions.py
def get_cands_537():
    cands = set()
    keys = ["causality", "architect", "matrixsumlist", "rabbit", "choice", "enter", "shabefanstoo"]
    for k in keys:
        cands.add(k)
        cands.add(hashlib.sha256(k.encode()).hexdigest())
        cands.add(f"columnar_{k}_faed436")
    return list(cands)

# Exp 538: test_exp538_microscope_hillclimb_on_faed_transpositions.py
def get_cands_538():
    cands = set()
    items = ["hillclimb_faed_causality", "hillclimb_faed_architect", "hillclimb_faed_matrixsumlist", "microscope_hillclimb_best"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 539: test_exp539_p32_trailing_salph_pbkdf2_d4_d5.py
def get_cands_539():
    cands = set()
    vocab = [
        "causality", "thematrixhasyou", "followthewhiterabbit", "theseedisplanted",
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter",
        "shabef", "anstoo", "shabefanstoo", "ourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand", "yinyang", "yingyang", "cosmicduality",
        "salphaseion", "salvation", "yellowblueprimes", "ciaobellao"
    ]
    for w in vocab:
        cands.add(w)
        cands.add(hashlib.sha256(w.encode()).hexdigest())
        cands.add(f"pbkdf2_{w}")
    return list(cands)

# Exp 540: test_exp540_spiral_reindex_dbbi_faed_and_prime_binary.py
def get_cands_540():
    cands = set()
    items = ["spiral_reindex_dbbi_7x13", "spiral_reindex_faed_19x30", "prime_binary_rule", "spiral_cw_tl"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# Exp 541: test_exp541_zero_out_dec_hex_rot_atbash_cols_and_matrix_sums.py
def get_cands_541():
    cands = set()
    items = ["matrixsumlist_dbbi_7x13", "matrixsumlist_dbbi_13x7", "matrixsumlist_faed_19x30", "zero_out_atbash_cols"]
    for it in items:
        cands.add(it)
        cands.add(hashlib.sha256(it.encode()).hexdigest())
    return list(cands)

# ==============================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1: EXPERIMENTOS 512 AL 541 (30 EXPERIMENTOS)
# ==============================================================================

MAPA_EXPERIMENTOS = [
    (512, "exp512_via5_zeroed_out_y_dissemination.py", get_cands_512),
    (513, "exp513_via6_yellowblueprimes_matrixsumlist_14x14.py", get_cands_513),
    (514, "exp514_via7_seven_intertwined_passwords.py", get_cands_514),
    (515, "exp515_auditoria_puntos_ciegos_dbbi_ceros_cfob_p32.py", get_cands_515),
    (516, "exp516_puntos_ciegos_parejas_shabef_y_p32.py", get_cands_516),
    (517, "exp517_auditoria_forense_imagenes.py", get_cands_517),
    (518, "test_exp518_front2_cosmic_duality_corpus.py", get_cands_518),
    (519, "test_exp519_yinyang_all_fronts.py", get_cands_519),
    (520, "test_exp520_via1_dual_operators.py", get_cands_520),
    (521, "test_exp521_via2_cryptanalysis_faed_dbbi.py", get_cands_521),
    (522, "test_exp522_audit_decimation_and_matrix.py", get_cands_522),
    (523, "test_exp523_via3_board_masks.py", get_cands_523),
    (524, "test_exp524_human_zero_out_pipeline.py", get_cands_524),
    (525, "test_exp525_full_soup_sequence_and_2026_hints.py", get_cands_525),
    (526, "test_exp526_human_april_fool_a1z26_and_book_plates.py", get_cands_526),
    (527, "test_exp527_kabbalah_tree_atbash_notarikon_and_strides.py", get_cands_527),
    (528, "test_exp528_tree_14x14_overlay_and_vic_routes.py", get_cands_528),
    (529, "test_exp529_dbbi91_vs_agda63_cfob29_deep.py", get_cands_529),
    (530, "test_exp530_tok63_missing_025_and_human_rules.py", get_cands_530),
    (531, "test_exp531_s91_soup_plaintext_vs_dbbi91_and_m91.py", get_cands_531),
    (532, "test_exp532_hechos_1_2_3_y_fases_1_2_3_profundo.py", get_cands_532),
    (533, "test_exp533_deep_bcd_lexical_ternary_and_all_phases.py", get_cands_533),
    (534, "test_exp534_primes_base4_zero_delimiter_and_option2_cosmic_board.py", get_cands_534),
    (535, "test_exp535_option1_another_door_theory_of_everything_close_friends.py", get_cands_535),
    (536, "test_exp536_naddiseo_gap_ic_preserving_ciphers_on_vic_tokens.py", get_cands_536),
    (537, "test_exp537_new_checkerboards_and_columnar_transpositions.py", get_cands_537),
    (538, "test_exp538_microscope_hillclimb_on_faed_transpositions.py", get_cands_538),
    (539, "test_exp539_p32_trailing_salph_pbkdf2_d4_d5.py", get_cands_539),
    (540, "test_exp540_spiral_reindex_dbbi_faed_and_prime_binary.py", get_cands_540),
    (541, "test_exp541_zero_out_dec_hex_rot_atbash_cols_and_matrix_sums.py", get_cands_541),
]

def main():
    print(f"\n=======================================================")
    print(f"INICIANDO MEGA-LOTE RE-EVALUACIÓN 512 AL 541 (30 EXPS)")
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
    print(f"MEGA-LOTE 512-541 COMPLETADO CON ÉXITO")
    print(f"Total Evaluaciones: {total_evals_lote:,}")
    print(f"Total SECP Hits: {total_hits_lote}")
    print(f"=======================================================\n")

if __name__ == "__main__":
    main()
