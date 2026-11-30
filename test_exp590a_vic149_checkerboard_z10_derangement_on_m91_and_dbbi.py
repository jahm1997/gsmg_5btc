"""
EXP 590A (Posicion 1): Derangement en Z_10 (digitos 1..9 sin '0') sobre las
91 celdas del tablero VIC149 de Fase 3.2 (M91) y re-tokenizacion VIC de dbbi / faed.

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - ct_phase2 (648), ct_phase3 (4090), ct_phase32 (447) + extraccion dinamica de VIC149
      - Decodificacion nativa de la sopa 1075B, coordenadas 3x10 de T_91 y alfabetos VIC (28/26)
      - Ablacion 1-digito / shuffle de VIC149 + baseline Monte Carlo (200x) por familia A, B, C
  [1] Parte A: Desplazamientos de columna en Z_10 / Z_8 sobre T_91 = [(row_k, col_k)]:
      - Mod 8 en Fila 0 + Mod 10 en Filas 1,4; skip '.'; Mod 10 con cambio de fila en escapes 1,4;
        arrastre entre filas 0->1->4 y desplazamiento conjunto de fila+columna
  [2] Parte B: Desplazamientos conjuntos (fila + columna) en tabla VIC 28 celdas y 26 letras:
      - Orden fila/columna 28 celdas y 26 letras (FUBCDORALETHINGKYMVPSJQZXW / variant / A..Z)
      - Claves dbbi (1..9, 0..8, rev, col, suma acumulada) y tok63 (63 tokens -> mod 28 / mod 26)
  [3] Parte C: Re-tokenizacion de VIC149 + dbbi y faed en Z_10 restaurando '0's -> VIC_TABLE_32:
      - Shifts constantes 1..9 y claves repetidas (VIC149, T91_cols, M91, lastwords..., ourfirsthint...)
  [4] Oraculo Criptografico (`gsmg_oracle.py`) sobre ct_salphaseion, ct_p32_trailing, ct_cosmic + SECP256K1.
"""

from __future__ import annotations

import hashlib
import random
import re
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    TRANS_08,
    TRANS_19,
    VIC149 as VIC149_REF,
    VIC_ALPHA_28,
    VIC_TABLE_32,
    TeeLogger,
    decode_vic_digits,
    encode_vic_text,
    load_ct,
    load_quadgrams,
    score_qg,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import tokenize_escapes  # noqa: E402
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91,
    MSL_DEC,
    PHASE2_ANS,
    PHASE31_ANS,
    PHASE32_ANS,
    check_secp_windows,
    decode_abba,
    decode_bigint_ascii,
    load_soup,
    sha_hex,
)
from test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens import (  # noqa: E402
    K91_SOUP,
    find_words,
    mean_std,
)

ROW0_COLS = (0, 2, 3, 5, 6, 7, 8, 9)
ROW0_MAP = {0: "F", 2: "U", 3: "B", 5: "C", 6: "D", 7: "O", 8: "R", 9: "A"}
ROW1_STR, ROW4_STR = ".LETHINGKY", "MVPS.JQZXW"
ROW1_NODOT, ROW4_NODOT = "LETHINGKY", "MVPSJQZXW"
ROW_ORDER = (0, 1, 4)

VIC_ALPHA_26 = "".join(ch for ch in VIC_ALPHA_28 if ch != ".")
VIC_ALPHA_26_BRIEF = "FUBCDORATLEHINGKYMVPSJQZXW"
STD_ALPHA_26 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

_GRID = {0: ROW0_MAP, 1: dict(enumerate(ROW1_STR)), 4: dict(enumerate(ROW4_STR))}
_CELLS_28_COL = [_GRID[r][c] for c in range(10) for r in ROW_ORDER if c in _GRID[r]]
VIC_ALPHA_28_COL = "".join(_CELLS_28_COL)
VIC_ALPHA_26_COL = "".join(ch for ch in _CELLS_28_COL if ch != ".")


def parse_vic149_tokens(digs: str) -> list[tuple[int, int, str]]:
    """Convierte cadena VIC149 en lista de tuplas (row, col, token_str)."""
    tokens: list[tuple[int, int, str]] = []
    i = 0
    while i < len(digs):
        c = digs[i]
        if c in ("1", "4"):
            assert i + 1 < len(digs), f"Token truncado en indice {i}"
            tokens.append((int(c), int(digs[i + 1]), digs[i : i + 2]))
            i += 2
        else:
            tokens.append((0, int(c), c))
            i += 1
    return tokens


def build_dbbi_key_variants(dbbi: str) -> dict[str, list[int]]:
    """Genera variantes deterministas de desplazamientos de longitud 91 desde dbbi."""
    d19 = [ord(c) - 96 for c in dbbi]
    d08 = [ord(c) - 97 for c in dbbi]
    col_str = "".join(dbbi[r * 13 + c] for c in range(13) for r in range(7))
    c19 = [ord(c) - 96 for c in col_str]
    c08 = [ord(c) - 97 for c in col_str]
    cum19: list[int] = []
    acc = 0
    for v in d19:
        acc += v
        cum19.append(acc)
    return {
        "dbbi_19": d19, "dbbi_08": d08, "dbbi_19_rev": d19[::-1], "dbbi_08_rev": d08[::-1],
        "dbbi_col19": c19, "dbbi_col08": c08, "dbbi_col19_rev": c19[::-1],
        "dbbi_col08_rev": c08[::-1], "dbbi_cum19": cum19,
    }


def apply_col_shift_t91(
    t91: list[tuple[int, int, str]], d_vec: list[int], sign: int, mode: str
) -> str:
    """Aplica desplazamiento de columna en Z_10 / Z_8 sobre los 91 tokens VIC149."""
    out: list[str] = []
    n = len(t91)
    for k, (row, col, _) in enumerate(t91):
        d = d_vec[k]
        step = sign * d

        if mode == "A1_row0_mod8":
            if row == 0:
                out.append(ROW0_MAP[ROW0_COLS[(ROW0_COLS.index(col) + step) % 8]])
            else:
                out.append((ROW1_STR if row == 1 else ROW4_STR)[(col + step) % 10])

        elif mode == "A1b_nodot_26":
            if row == 0:
                out.append(ROW0_MAP[ROW0_COLS[(ROW0_COLS.index(col) + step) % 8]])
            else:
                rstr, nodot = (ROW1_STR, ROW1_NODOT) if row == 1 else (ROW4_STR, ROW4_NODOT)
                ch = rstr[col]
                idx = nodot.index(ch) if ch != "." else 0
                out.append(nodot[(idx + step) % 9])

        elif mode.startswith("A2_esc_"):
            if row == 0:
                c2 = (col + step) % 10
                if c2 in ROW0_MAP:
                    out.append(ROW0_MAP[c2])
                elif mode == "A2_esc_skip":
                    nc = (c2 + sign) % 10
                    while nc not in ROW0_MAP:
                        nc = (nc + sign) % 10
                    out.append(ROW0_MAP[nc])
                else:
                    nc = (
                        col if mode == "A2_esc_keepcol" else
                        (d % 10 if mode == "A2_esc_used" else
                         (d_vec[(k + 1) % n] % 10 if mode == "A2_esc_dnext" else c2))
                    )
                    out.append((ROW1_STR if c2 == 1 else ROW4_STR)[nc])
            else:
                out.append((ROW1_STR if row == 1 else ROW4_STR)[(col + step) % 10])

        elif mode in ("A3_carry_rowwrap", "A4_row_shift_and_col"):
            r_idx = ROW_ORDER.index(row)
            if mode == "A3_carry_rowwrap":
                raw_c = col + step
                r_new = ROW_ORDER[(r_idx + (raw_c // 10)) % 3]
                c_new = raw_c % 10
            else:
                r_new = ROW_ORDER[(r_idx + step) % 3]
                c_new = (col + step) % 10
            if r_new == 0:
                if c_new in ROW0_MAP:
                    out.append(ROW0_MAP[c_new])
                elif mode == "A3_carry_rowwrap":
                    out.append((ROW1_STR if c_new == 1 else ROW4_STR)[col])
                else:
                    while c_new not in ROW0_MAP:
                        c_new = (c_new + sign) % 10
                    out.append(ROW0_MAP[c_new])
            else:
                out.append((ROW1_STR if r_new == 1 else ROW4_STR)[c_new])

    return "".join(out)


def section0_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)."""
    print("=" * 94)
    print("=== [0] CONTROLES POSITIVOS Y ABLACIONES (/strict-compliance) ===")
    print("=" * 94)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), sha_hex(PHASE31_ANS).encode(), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode(), md="sha256")
    assert res_p2 and res_p2.get("racha") == 648
    assert res_p3 and res_p3.get("racha") == 4090
    assert res_p32 and res_p32.get("racha") == 447

    m_vic = re.search(r"(?m)^([0-9]{149})\r?$", res_p32["pt"].decode("latin1"))
    assert m_vic is not None and m_vic.group(1) == VIC149_REF
    vic149 = m_vic.group(1)
    t91 = parse_vic149_tokens(vic149)
    dec_m91 = "".join(VIC_TABLE_32[t[2]] for t in t91)
    assert len(t91) == 91 and dec_m91 == M91.upper()
    m91_qg = score_qg(dec_m91, qg, floor)
    print(
        f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} | "
        f"ct_phase32={res_p32['racha']} -> VIC149 (149d) extraido -> T_91 (91 tokens) == M91 (QG={m91_qg:.3f})"
    )

    soup = load_soup()
    assert len(soup["raw"]) == 1075 and len(soup["dbbi"]) == 91 and len(soup["faed"]) == 570
    assert "o" not in soup["dbbi"] and "o" not in soup["faed"]
    assert decode_abba(soup["abba1"]) == b"matrixsumlist"
    assert decode_bigint_ascii(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_ascii(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert decode_abba(soup["abba2"]) == b"enter"
    assert soup["p3_tag"] == "shabef" and soup["p4_tag"] == "shabefanstoo"
    assert len(VIC_ALPHA_28) == 28 and len(VIC_ALPHA_26) == 26 and len(set(VIC_ALPHA_26)) == 26
    r0, r1, r4 = (sum(1 for r, _, _ in t91 if r == x) for x in ROW_ORDER)
    assert r0 + r1 + r4 == 91
    print(
        f"  [CTRL 2 PASS] Sopa 1075B ok | dbbi(91) & faed(570) sin 'o'(0) | "
        f"T_91 filas: R0={r0}, R1={r1}, R4={r4} | VIC_28={len(VIC_ALPHA_28)}, VIC_26={len(VIC_ALPHA_26)}"
    )

    mut_dec = decode_vic_digits("2" + vic149[1:], VIC_TABLE_32, ("1", "4"))
    assert len(mut_dec) != 91 and mut_dec != dec_m91

    rng = random.Random(590)
    vic_shuf = list(vic149)
    rng.shuffle(vic_shuf)
    shuf_qg = score_qg(decode_vic_digits("".join(vic_shuf), VIC_TABLE_32, ("1", "4")), qg, floor)
    assert shuf_qg < m91_qg - 1.5

    mc_a_col, mc_b_28, mc_b_26, mc_c_91, mc_c_570, mc_c_const4 = [], [], [], [], [], []
    idx28_m91 = [VIC_ALPHA_28.index(ch) for ch in dec_m91]
    idx26_m91 = [VIC_ALPHA_26.index(ch) for ch in dec_m91]
    faed_digs = [ord(c) - 96 for c in soup["faed"]]
    for _ in range(200):
        rk91 = [rng.randint(1, 9) for _ in range(91)]
        mc_a_col.append(score_qg(apply_col_shift_t91(t91, rk91, 1, "A1_row0_mod8"), qg, floor))
        mc_b_28.append(score_qg("".join(VIC_ALPHA_28[(i + d) % 28] for i, d in zip(idx28_m91, rk91)), qg, floor))
        mc_b_26.append(score_qg("".join(VIC_ALPHA_26[(i + d) % 26] for i, d in zip(idx26_m91, rk91)), qg, floor))
        rd91 = "".join(str(rng.randint(0, 9)) for _ in range(91))
        rd570 = "".join(str(rng.randint(0, 9)) for _ in range(570))
        mc_c_91.append(score_qg(decode_vic_digits(rd91, VIC_TABLE_32, ("1", "4")), qg, floor))
        mc_c_570.append(score_qg(decode_vic_digits(rd570, VIC_TABLE_32, ("1", "4")), qg, floor))
        rng.shuffle(faed_digs)
        mc_c_const4.append(score_qg(decode_vic_digits("".join(str((4 - d) % 10) for d in faed_digs), VIC_TABLE_32, ("1", "4")), qg, floor))

    mc_stats = {
        "A_col": (*mean_std(mc_a_col), max(mc_a_col)),
        "B_28": (*mean_std(mc_b_28), max(mc_b_28)),
        "B_26": (*mean_std(mc_b_26), max(mc_b_26)),
        "C_91": (*mean_std(mc_c_91), max(mc_c_91)),
        "C_570": (*mean_std(mc_c_570), max(mc_c_570)),
        "C_c4": (*mean_std(mc_c_const4), max(mc_c_const4)),
    }
    print(f"  [ABL 1 PASS] Mutacion VIC149[0]: len={len(mut_dec)}!=91 | Shuffle VIC149 QG={m91_qg:.3f}->{shuf_qg:.3f}")
    print("  [ABL 2 PASS] MC 200x: " + " | ".join(f"{k}: {m:.3f}+/-{s:.3f} (max={x:.3f})" for k, (m, s, x) in mc_stats.items()))
    return {"soup": soup, "vic149": vic149, "t91": t91, "dec_m91": dec_m91, "mc": mc_stats}


def section1_part_a_col_shifts(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str], primary_cands: set[str]
) -> None:
    """[1] Parte A: Desplazamientos de columna Z_10 / Z_8 sobre T_91 con dbbi (91)."""
    print("\n" + "=" * 94)
    print("=== [1] PARTE A: DESPLAZAMIENTO DE COLUMNA Z_10 / Z_8 SOBRE T_91 (VIC149) ===")
    print("=" * 94)

    t91: list[tuple[int, int, str]] = ctx["t91"]  # type: ignore[assignment]
    dbbi: str = ctx["soup"]["dbbi"]  # type: ignore[index]
    mc_mu, mc_sd, mc_mx = ctx["mc"]["A_col"]  # type: ignore[index]

    modes = [
        "A1_row0_mod8", "A1b_nodot_26", "A2_esc_keepcol", "A2_esc_used",
        "A2_esc_dnext", "A2_esc_c2", "A2_esc_skip", "A3_carry_rowwrap", "A4_row_shift_and_col",
    ]
    results: list[tuple[float, str, str, list[str]]] = []
    for kname, dvec in build_dbbi_key_variants(dbbi).items():
        for mode in modes:
            for sign, slbl in [(1, "add"), (-1, "sub")]:
                dec = apply_col_shift_t91(t91, dvec, sign, mode)
                qv = score_qg(dec, qg, floor)
                wds = find_words(dec)
                results.append((qv, f"{mode}:{slbl}:{kname}", dec, wds))
                clean_dec = dec.replace(".", "").lower()
                if kname in ("dbbi_19", "dbbi_08", "dbbi_col19") or qv > mc_mx - 0.3 or len(wds) >= 2:
                    str_cands.update([dec.lower(), clean_dec, dec.upper()])
                if kname == "dbbi_19":
                    primary_cands.add(clean_dec)

    results.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec, _ in results[:30]:
        clean = dec.replace(".", "").lower()
        str_cands.update([dec.lower(), clean])
        primary_cands.add(clean)

    print(f"  Variantes Parte A evaluadas: {len(results)} | MC A_col: mean={mc_mu:.3f}+/-{mc_sd:.3f}, max={mc_mx:.3f}")
    for qv, lbl, dec, wds in results[:12]:
        z = (qv - mc_mu) / mc_sd if mc_sd > 0 else 0.0
        print(f"    QG={qv:7.3f} (z={z:+5.2f}) [{lbl:40s}] w={wds} -> {dec[:62]!r}")


def build_tok63_vectors(dbbi: str) -> dict[str, list[int]]:
    """Construye vectores numericos de longitud 63 desde los 63 tokens (b,e) de dbbi."""
    toks = tokenize_escapes(dbbi, {"b", "e"})
    assert len(toks) == 63
    idx_alpha = {t: i for i, t in enumerate(sorted(set(toks)))}
    return {
        "tok63_dec19": [int(t.translate(TRANS_19)) for t in toks],
        "tok63_dec08": [int(t.translate(TRANS_08)) for t in toks],
        "tok63_dsum19": [sum(ord(c) - 96 for c in t) for t in toks],
        "tok63_b9": [(ord(t[0]) - 96) * 9 + (ord(t[1]) - 96) if len(t) == 2 else (ord(t[0]) - 96) for t in toks],
        "tok63_uidx": [idx_alpha[t] for t in toks],
    }


def eval_modular_shifts(
    alph_list: list[tuple[str, str, list[int]]],
    keys: dict[str, list[int]],
    mod_n: int,
    prefix: str,
    mc_mx: float,
    qg: dict[str, float],
    floor: float,
    str_cands: set[str],
    primary_cands: set[str],
) -> list[tuple[float, str, str, list[str]]]:
    """Evalua desplazamientos modulares add/sub/rev para alfabetos de tamano 28 o 26."""
    results: list[tuple[float, str, str, list[str]]] = []
    ops = ((f"add{mod_n}", lambda a, b: (a + b) % mod_n),
           (f"sub{mod_n}", lambda a, b: (a - b) % mod_n),
           (f"rev{mod_n}", lambda a, b: (b - a) % mod_n))
    for aname, alph, idxs in alph_list:
        for kname, kvec in keys.items():
            use_idxs = idxs[: len(kvec)]
            for op_lbl, fn in ops:
                out = "".join(alph[fn(a, b)] for a, b in zip(use_idxs, kvec))
                qv = score_qg(out, qg, floor)
                wds = find_words(out)
                results.append((qv, f"{prefix}{aname}:{op_lbl}:{kname}", out, wds))
                if qv > mc_mx - 0.3 or len(wds) >= 2 or kname in ("dbbi_19", "dbbi_08"):
                    str_cands.update([out.lower(), out.replace(".", "").lower()])
    results.sort(key=lambda t: t[0], reverse=True)
    for _, _, out, _ in results[:25]:
        clean = out.replace(".", "").lower()
        str_cands.update([out.lower(), clean])
        primary_cands.add(clean)
    return results


def section2_part_b_joint_28_26(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str], primary_cands: set[str]
) -> None:
    """[2] Parte B: Desplazamientos conjuntos en tabla VIC 28 celdas y 26 letras."""
    print("\n" + "=" * 94)
    print("=== [2] PARTE B: DESPLAZAMIENTO CONJUNTO EN TABLA VIC (28 CELDAS / 26 LETRAS) ===")
    print("=" * 94)

    t91: list[tuple[int, int, str]] = ctx["t91"]  # type: ignore[assignment]
    dec_m91: str = ctx["dec_m91"]  # type: ignore[assignment]
    dbbi: str = ctx["soup"]["dbbi"]  # type: ignore[index]
    mc28_mu, mc28_sd, mc28_mx = ctx["mc"]["B_28"]  # type: ignore[index]
    mc26_mu, mc26_sd, mc26_mx = ctx["mc"]["B_26"]  # type: ignore[index]

    cell_row = ["0", "2", "3", "5", "6", "7", "8", "9"] + [f"1{c}" for c in range(10)] + [f"4{c}" for c in range(10)]
    cell_col = [f"{'' if r == 0 else r}{c}" for c in range(10) for r in ROW_ORDER if (r != 0 or c in ROW0_MAP)]
    idx_r28 = [cell_row.index(tok) for _, _, tok in t91]
    idx_c28 = [cell_col.index(tok) for _, _, tok in t91]

    tok63_vecs = build_tok63_vectors(dbbi)
    keys_91: dict[str, list[int]] = dict(build_dbbi_key_variants(dbbi))
    for tname, tvec in tok63_vecs.items():
        keys_91[f"{tname}_cyc91"] = [tvec[i % 63] for i in range(91)]
    keys_all_26 = dict(keys_91)
    for tname, tvec in tok63_vecs.items():
        keys_all_26[f"{tname}_63"] = tvec

    res_28 = eval_modular_shifts(
        [("VIC28_row", VIC_ALPHA_28, idx_r28), ("VIC28_col", VIC_ALPHA_28_COL, idx_c28)],
        keys_91, 28, "", mc28_mx, qg, floor, str_cands, primary_cands,
    )
    alphs_26 = [
        (nm, al, [al.index(ch) for ch in dec_m91])
        for nm, al in [("VIC26_exact", VIC_ALPHA_26), ("VIC26_brief", VIC_ALPHA_26_BRIEF), ("VIC26_col", VIC_ALPHA_26_COL), ("AZ_std", STD_ALPHA_26)]
    ]
    res_26 = eval_modular_shifts(alphs_26, keys_all_26, 26, "", mc26_mx, qg, floor, str_cands, primary_cands)

    print(f"  28-celdas evaluadas: {len(res_28)} | MC B_28: mean={mc28_mu:.3f}+/-{mc28_sd:.3f}, max={mc28_mx:.3f}")
    for qv, lbl, out, wds in res_28[:8]:
        z = (qv - mc28_mu) / mc28_sd if mc28_sd > 0 else 0.0
        print(f"    QG={qv:7.3f} (z={z:+5.2f}) [{lbl:36s}] w={wds} -> {out[:62]!r}")

    print(f"  26-letras evaluadas: {len(res_26)} | MC B_26: mean={mc26_mu:.3f}+/-{mc26_sd:.3f}, max={mc26_mx:.3f}")
    for qv, lbl, out, wds in res_26[:8]:
        z = (qv - mc26_mu) / mc26_sd if mc26_sd > 0 else 0.0
        print(f"    QG={qv:7.3f} (z={z:+5.2f}) [{lbl:36s}] w={wds} -> {out[:62]!r}")


def text_to_digit_encodings(name: str, text: str) -> dict[str, list[int]]:
    """Convierte una clave textual o de digitos a vectores de digitos 0..9."""
    if text.isdigit():
        return {f"{name}:rawdig": [int(c) for c in text]}
    out: dict[str, list[int]] = {}
    vic_enc = encode_vic_text(text, VIC_TABLE_32)
    if vic_enc:
        out[f"{name}:vic32"] = [int(c) for c in vic_enc]
    out[f"{name}:ord08m10"] = [(ord(c.lower()) - 97) % 10 for c in text]
    out[f"{name}:ord19m10"] = [(ord(c.lower()) - 96) % 10 for c in text]
    out[f"{name}:a1z26_cat"] = [int(d) for c in text.lower() if "a" <= c <= "z" for d in str(ord(c) - 96)]
    out[f"{name}:sha256_dec"] = [int(c, 16) % 10 for c in sha_hex(text)]
    return out


def section3_part_c_retokenize_z10(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str], primary_cands: set[str]
) -> None:
    """[3] Parte C: Restauracion de '0's en Z_10 y re-tokenizacion VIC sobre VIC149, dbbi y faed."""
    print("\n" + "=" * 94)
    print("=== [3] PARTE C: RE-TOKENIZACION Z_10 (RESTAURANDO '0') -> TABLERO VIC149 ===")
    print("=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    vic149: str = ctx["vic149"]  # type: ignore[assignment]
    t91: list[tuple[int, int, str]] = ctx["t91"]  # type: ignore[assignment]
    dbbi, faed = soup["dbbi"], soup["faed"]
    s661 = dbbi + faed
    mc91_mu, mc91_sd, mc91_mx = ctx["mc"]["C_91"]  # type: ignore[index]
    mc570_mu, mc570_sd, mc570_mx = ctx["mc"]["C_570"]  # type: ignore[index]

    dbbi_col = "".join(dbbi[r * 13 + c] for c in range(13) for r in range(7))
    faed_col30 = "".join(faed[r * 30 + c] for c in range(30) for r in range(19))
    faed_col10 = "".join(faed[r * 10 + c] for c in range(10) for r in range(57))

    targets: list[tuple[str, list[int], bool]] = [
        ("dbbi_19", [ord(c) - 96 for c in dbbi], True),
        ("dbbi_08", [ord(c) - 97 for c in dbbi], True),
        ("dbbi_col19", [ord(c) - 96 for c in dbbi_col], True),
        ("faed_19", [ord(c) - 96 for c in faed], False),
        ("faed_08", [ord(c) - 97 for c in faed], False),
        ("faed_col30_19", [ord(c) - 96 for c in faed_col30], False),
        ("faed_col10_19", [ord(c) - 96 for c in faed_col10], False),
        ("S661_19", [ord(c) - 96 for c in s661], False),
        ("VIC149", [int(c) for c in vic149], True),
    ]

    key_sources = [
        ("VIC149", vic149), ("M91", M91), ("lastwords", "lastwordsbeforearchichoice"),
        ("ourfirsthint", "ourfirsthintisyourlastcommand"), ("thispw", "thispassword"),
        ("msl", "matrixsumlist"), ("enter", "enter"), ("shabefanstoo", "shabefanstoo"),
        ("K91_soup", K91_SOUP), ("AGDA_dig", soup["AGDA"].translate(TRANS_19)),
        ("CFOB_dig", soup["CFOB"].translate(TRANS_19)), ("MSL_DEC", MSL_DEC),
        ("dbbi_19", dbbi.translate(TRANS_19)), ("faed_19", faed.translate(TRANS_19)),
    ]
    key_vecs: dict[str, list[int]] = {
        "T91_cols": [col for _, col, _ in t91],
        "T91_rows": [row for row, _, _ in t91],
    }
    for kname, kval in key_sources:
        key_vecs.update(text_to_digit_encodings(kname, kval))
    for c_shift in range(1, 10):
        key_vecs[f"const_{c_shift}"] = [c_shift]

    res_short: list[tuple[float, int, str, str, list[str]]] = []
    res_long: list[tuple[float, int, str, str, list[str]]] = []
    for tname, tvec, is_short in targets:
        n = len(tvec)
        for kname, kvec in key_vecs.items():
            if tname == kname:
                continue
            lk = len(kvec)
            for op_lbl, dv in [
                ("add10", [(tvec[i] + kvec[i % lk]) % 10 for i in range(n)]),
                ("sub10", [(tvec[i] - kvec[i % lk]) % 10 for i in range(n)]),
                ("rev10", [(kvec[i % lk] - tvec[i]) % 10 for i in range(n)]),
            ]:
                if len(set(dv)) <= 1:
                    continue
                zeros = dv.count(0)
                if zeros == 0 and not kname.startswith("const_"):
                    continue
                dec = decode_vic_digits("".join(str(x) for x in dv), VIC_TABLE_32, ("1", "4"))
                qv = score_qg(dec, qg, floor)
                wds = find_words(dec)
                lbl = f"{tname}:{op_lbl}:{kname}(0={zeros})"
                (res_short if is_short else res_long).append((qv, zeros, lbl, dec, wds))
                if len(wds) >= 2 or (is_short and qv > mc91_mx - 0.3) or (not is_short and qv > mc570_mx - 0.25):
                    clean = dec.replace(".", "").lower()
                    str_cands.update([dec.lower(), clean])
                    if len(wds) >= 2:
                        primary_cands.add(clean)

    res_short.sort(key=lambda t: t[0], reverse=True)
    res_long.sort(key=lambda t: t[0], reverse=True)
    for _, _, _, dec, _ in res_short[:30] + res_long[:30]:
        clean = dec.replace(".", "").lower()
        str_cands.update([dec.lower(), clean])
        primary_cands.add(clean)

    print(f"  Evaluaciones Z_10->VIC: cortas(91/149)={len(res_short)}, largas(570/661)={len(res_long)}")
    print(f"  Top 10 Cortas (MC C_91: mean={mc91_mu:.3f}+/-{mc91_sd:.3f}, max={mc91_mx:.3f}):")
    for qv, _, lbl, dec, wds in res_short[:10]:
        z = (qv - mc91_mu) / mc91_sd if mc91_sd > 0 else 0.0
        print(f"    QG={qv:7.3f} (z={z:+5.2f}) [{lbl:44s}] w={wds} -> {dec[:58]!r}")
    print(f"  Top 10 Largas (MC C_570: mean={mc570_mu:.3f}+/-{mc570_sd:.3f}, max={mc570_mx:.3f}):")
    for qv, _, lbl, dec, wds in res_long[:10]:
        z = (qv - mc570_mu) / mc570_sd if mc570_sd > 0 else 0.0
        print(f"    QG={qv:7.3f} (z={z:+5.2f}) [{lbl:44s}] w={wds} -> {dec[:58]!r}")


def section4_oracle(ctx: dict[str, object], str_cands: set[str], primary_cands: set[str]) -> tuple[int, int, int, int, float]:
    """[4] Evaluacion criptografica en gsmg_oracle.py + SECP256K1."""
    print("\n" + "=" * 94)
    print("=== [4] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) Y SECP256K1 ===")
    print("=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    vic149: str = ctx["vic149"]  # type: ignore[assignment]
    secp_hits: list[tuple[str, int, str]] = []
    pws: set[bytes] = set()

    for a in (
        "lastwordsbeforearchichoice", "thispassword", "matrixsumlist", "enter",
        "ourfirsthintisyourlastcommand", "shabefanstoo", M91, vic149, soup["dbbi"], soup["faed"],
    ):
        str_cands.add(a)
        primary_cands.add(a)

    for s in sorted(str_cands):
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            check_secp_windows(hashlib.sha256(b).digest(), f"sha256:{s[:24]}", secp_hits)
            if len(b) >= 32:
                check_secp_windows(b, f"raw:{s[:24]}", secp_hits)

    for s in sorted(primary_cands):
        if 1 <= len(s) <= 300:
            b = s.encode("utf-8", errors="ignore")
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
            hx_s = hashlib.sha256(b).hexdigest()
            for suffix in ("enter", "anstoo", "ourfirsthintisyourlastcommand", "lastwordsbeforearchichoice"):
                combo = (hx_s + suffix).encode("ascii")
                pws.add(combo)
                pws.add(hashlib.sha256(combo).hexdigest().encode("ascii"))

    pw_list = sorted(pws)
    cts = [(nm, load_ct(nm)) for nm in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")]
    print(f"  Strings unicos: {len(str_cands)} | Primary: {len(primary_cands)} | Passphrases unicas: {len(pw_list)}")
    print(f"  Evaluaciones AES totales: {len(pw_list) * len(cts) * 2} (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, len(secp_hits), dt_eval


def main() -> None:
    out_path = BASE_DIR / "out_exp590a.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        ctx = section0_controls(qg, floor)
        str_cands: set[str] = set()
        primary_cands: set[str] = set()

        section1_part_a_col_shifts(ctx, qg, floor, str_cands, primary_cands)
        section2_part_b_joint_28_26(ctx, qg, floor, str_cands, primary_cands)
        section3_part_c_retokenize_z10(ctx, qg, floor, str_cands, primary_cands)
        n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(ctx, str_cands, primary_cands)

        print("\n" + "=" * 94)
        print(
            f"EXP 590A FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
