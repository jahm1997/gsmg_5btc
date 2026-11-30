"""
EXP 592B: Full Reverse Stream `[::-1]` & 180-deg Matrix Inversion of `P0`, `dbbi`, `faed`,
          `S661`, `clean70`, and `VIC149` + Reversed Ciphertext Variants (/strict-compliance).

  [0] Positive & Counterfactual Ablation Controls (`/strict-compliance`):
      - ct_phase2 (648), ct_phase3 (4090, PHASE31_HEXG[::-1]), ct_phase32 (447, VIC149->M91)
      - Synthetic reverse+mirror roundtrip + 200x Monte Carlo baselines
  [1] Left-Absorbing Escape Tokenization (`s[::-1]`): dbbi_rev, faed_rev, S661_rev, clean70_rev, P0_rev
      - (b,e), (g,i), and all C(9,2)=36 escape pairs: counts, unique tokens, grid ICs, Polybius 5x5, VIC
  [2] Reverse Value Mirroring (`a..i -> 9..1 / 8..0`), Matrix Rotations & Reverse Differences:
      - Value mirror (10-v, 8-v), rot180, transpose+reverse (`T[::-1]`, `[::-1].T`), diffs, `cumsum[::-1]`, `matrixsumlist`
  [3] Reverse Coupling (`M91[::-1]`, `K91_soup[::-1]`, `VIC149[::-1]`) & Reversed Ciphertexts:
      - VIC149[::-1] (45 pairs, left-absorbing, mirrored), 91/570 couplings, `H2+H1` / `blk_rev` / `byte_rev` CTs
  [4] Cryptographic Oracle (`gsmg_oracle.py`, ~3,500 passphrases + reversed CT variants) + SECP256K1.
"""
from __future__ import annotations

import base64, hashlib, itertools, random, sys, time
from collections import Counter
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (  # noqa: E402
    VIC149, VIC_ALPHA_28, VIC_TABLE_32, build_vic_table_for_straddles, decode_vic_digits, load_ct, load_quadgrams, score_qg,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    ALPHA_9, GENESIS_14X14, TeeLogger, ascii_metrics, extract_clean70, index_of_coincidence, periodic_mean_ic, tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M91, MSL_DEC, PHASE0_TEXT, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE31_HASH, PHASE31_HEXG, PHASE32_ANS, decode_abba, decode_bigint_ascii, load_soup, sha_hex,
)
from test_exp589_k91_soup_6blocks_sha256_bef_and_s661_532tokens import K91_SHA256, K91_SOUP, build_polybius_alpha, find_words, mean_std  # noqa: E402
from test_exp590a_vic149_checkerboard_z10_derangement_on_m91_and_dbbi import VIC_ALPHA_28_COL, parse_vic149_tokens  # noqa: E402

TRANS_19, TRANS_08 = str.maketrans("abcdefghio", "1234567890"), str.maketrans("abcdefghio", "0123456789")
TRANS_MIR_ALPHA, TRANS_MIR_91 = str.maketrans("abcdefghi", "ihgfedcba"), str.maketrans("abcdefghi", "987654321")
TRANS_MIR_80, D2L = str.maketrans("abcdefghi", "876543210"), str.maketrans("0123456789", "oabcdefghi")


def factor_dims(n: int, min_dim: int = 2) -> list[tuple[int, int]]:
    return [(r, n // r) for r in range(min_dim, n // min_dim + 1) if n % r == 0]


def grid_ic(seq: list[str] | str, rows: int, cols: int) -> tuple[float, float]:
    mat = [seq[r * cols : (r + 1) * cols] for r in range(rows)]
    c_ics = [index_of_coincidence([mat[r][c] for r in range(rows)]) for c in range(cols)]
    r_ics = [index_of_coincidence(mat[r]) for r in range(rows)]
    return sum(c_ics) / len(c_ics), sum(r_ics) / len(r_ics)


def tokenize_left_absorb_ltr(s: str, escapes: frozenset[str] | set[str]) -> list[str]:
    """Escaneo LTR donde un escape en i absorbe s[i-1] libre."""
    toks, used_prev = [], False
    for ch in s:
        if ch in escapes and toks and not used_prev and len(toks[-1]) == 1:
            toks[-1] += ch; used_prev = True
        else:
            toks.append(ch); used_prev = False
    return toks


def check_buffer(bs: bytes, label: str, byte_cands: set[bytes], str_cands: set[str], primary_cands: set[str], secp_hits: list[tuple[str, int, str]], keep_raw: bool = False) -> None:
    """Verifica ventanas SECP256K1 y registra buffers notables o imprimibles."""
    if not bs:
        return
    if keep_raw:
        byte_cands.add(bs)
    for off in range(max(0, len(bs) - 31)):
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            secp_hits.append((label, off, wallet or "?"))
    ratio, pr, _, run = ascii_metrics(bs)
    if (ratio >= 0.80 and len(bs) >= 6) or run >= 9 or bs.startswith(b"Salted__"):
        byte_cands.add(bs)
        if pr == len(bs) and 4 <= len(bs) <= 750:
            s_asc = bs.decode("ascii")
            str_cands.add(s_asc)
            if len(s_asc) >= 8:
                primary_cands.add(s_asc)


def encode_vic_custom(text: str, table: dict[str, str]) -> str:
    inv = {v: k for k, v in reversed(list(table.items()))}
    return "".join(inv.get(ch.upper(), "") for ch in text)


def section0_controls(qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)."""
    print("=" * 94 + "\n=== [0] CONTROLES POSITIVOS Y ABLACIONES (/strict-compliance) ===\n" + "=" * 94)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), PHASE31_HASH.encode(), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode(), md="sha256")
    assert res_p2 and res_p2.get("racha") == 648 and res_p3 and res_p3.get("racha") == 4090
    assert res_p32 and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    hexg_rev = bytes.fromhex(PHASE31_HEXG[2:])[::-1]
    assert hexg_rev.startswith(b"The Times 03/Jan/2009")
    print(f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} (HEXG[::-1]='{hexg_rev[:28].decode()}'...) | ct_phase32={res_p32['racha']}")

    soup = load_soup()
    dbbi, abba1, faed = soup["dbbi"], soup["abba1"], soup["faed"]
    s661 = dbbi + faed
    assert len(soup["raw"]) == 1075 and len(dbbi) == 91 and len(faed) == 570 and len(s661) == 661
    assert decode_abba(abba1) == b"matrixsumlist" and decode_abba(soup["abba2"]) == b"enter"
    assert decode_bigint_ascii(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_ascii(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert base64.b64decode(soup["H1_64"] + soup["H2_64"]) == load_ct("ct_salphaseion.txt")
    rows_7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    c70_canon, _ = extract_clean70(rows_7, [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)])
    c70_c4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))
    m91_dec = decode_vic_digits(VIC149, VIC_TABLE_32, ("1", "4"))
    assert len(c70_canon) == 70 and len(c70_c4610) == 70 and m91_dec.lower() == M91
    print(f"  [CTRL 2 PASS] Sopa 1075B ok | dbbi(91)+faed(570)=S661(661) | clean70(70) | VIC149->M91(91, QG={score_qg(m91_dec, qg, floor):.3f})")

    ctrl_pt = "OURFIRSTHINTISYOURLASTCOMMANDINREVERSESTREAM"
    ctrl_tbl = build_vic_table_for_straddles("2", "5", VIC_ALPHA_28, zero_free=True)
    a9_fwd = encode_vic_custom(ctrl_pt, ctrl_tbl).translate(str.maketrans("123456789", "abcdefghi"))
    a9_rev_mir = a9_fwd[::-1].translate(TRANS_MIR_ALPHA)
    wrong_toks = tokenize_escapes(a9_rev_mir, {"b", "e"})
    assert decode_vic_digits(a9_rev_mir.translate(TRANS_MIR_ALPHA)[::-1].translate(TRANS_19), ctrl_tbl, ("2", "5")) == ctrl_pt
    print(f"  [CTRL 3 PASS] Roundtrip stream reverso + espejo a..i<->i..a: {len(a9_fwd)} chars -> {ctrl_pt[:24]}... (100% exacto; sin revertir tok={len(wrong_toks)})")

    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), PHASE2_ANS[::-1].encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS)[::-1].encode(), md="sha256") is None
    rng = random.Random(592)
    s_list, d_list, vic_chars = list(s661), list(dbbi), list(VIC149)
    t_be_base = tokenize_escapes(s661[::-1], {"b", "e"})
    u25, alpha_j, eta_j = sorted(set(t_be_base)), build_polybius_alpha("", "J"), build_polybius_alpha("ETAOINSHRDLCUMWFGYPBVKJXZ", "J")
    u25_fdesc, t_shuf = [t for t, _ in Counter(t_be_base).most_common()], list(t_be_base)
    k_vec, vic_chars = [ord(c) - 97 if "a" <= c <= "z" else int(c) for c in K91_SOUP[::-1]], list(VIC149)
    mc_tok_be, mc_ic13, mc_ic19_tok, mc_poly_az, mc_poly_eta, mc_91_qg, mc_vic_qg, mc_vic45 = [], [], [], [], [], [], [], []
    vic_tbls_45 = [((s1, s2), build_vic_table_for_straddles(s1, s2, VIC_ALPHA_28, False)) for s1, s2 in itertools.combinations("0123456789", 2)]
    for idx_mc in range(200):
        rng.shuffle(s_list); ss = "".join(s_list)
        mc_tok_be.append(len(tokenize_escapes(ss, {"b", "e"}))); mc_ic13.append(periodic_mean_ic(ss, 13))
        rng.shuffle(t_shuf); mc_ic19_tok.append(grid_ic(t_shuf, 28, 19)[0])
        mc_poly_az.append(score_qg("".join(dict(zip(u25, alpha_j))[t] for t in t_shuf), qg, floor))
        mc_poly_eta.append(score_qg("".join(dict(zip(u25_fdesc, eta_j))[t] for t in t_shuf), qg, floor))
        rng.shuffle(d_list); d_vec = [ord(c) - 97 for c in d_list]
        mc_91_qg.append(max(score_qg("".join(chr(97 + (a + sgn * b) % 26) for a, b in zip(k_vec, d_vec)), qg, floor) for sgn in (1, -1)))
        rng.shuffle(vic_chars); v_s = "".join(vic_chars)
        mc_vic_qg.append(score_qg(decode_vic_digits(v_s, VIC_TABLE_32, ("1", "4")), qg, floor))
        if idx_mc < 50:
            mc_vic45.append(max(score_qg(decode_vic_digits(v_s, tbl, pair), qg, floor) for pair, tbl in vic_tbls_45))

    mc = {k: (*mean_std(v), max(v)) for k, v in [("tok_be", mc_tok_be), ("ic13", mc_ic13), ("ic19_tok", mc_ic19_tok), ("poly_az", mc_poly_az), ("poly_eta", mc_poly_eta), ("cpl91_qg", mc_91_qg), ("vic_qg", mc_vic_qg), ("vic45", mc_vic45)]}
    print(f"  [ABL 1 PASS] SHA[::-1] falla ct_phase2 | MC 200x: tok(b,e)={mc['tok_be'][0]:.1f}+/-{mc['tok_be'][1]:.1f}, IC13={mc['ic13'][0]:.4f}, tokIC19={mc['ic19_tok'][0]:.4f}(max={mc['ic19_tok'][2]:.4f}), PolyAZ={mc['poly_az'][0]:.3f}, PolyETA={mc['poly_eta'][0]:.3f}(max={mc['poly_eta'][2]:.3f}), Cpl91={mc['cpl91_qg'][0]:.3f}, VIC45_max(50x)={mc['vic45'][0]:.3f}(max={mc['vic45'][2]:.3f})")
    return {"soup": soup, "c70_canon": c70_canon, "c70_c4610": c70_c4610, "mc": mc}


def section1_reverse_tokenization(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str], primary_cands: set[str],
) -> None:
    """[1] Tokenizacion Left-Absorbing sobre streams invertidos `[::-1]` y grillas."""
    print("\n" + "=" * 94 + "\n=== [1] TOKENIZACION LEFT-ABSORBING (`s[::-1]`) SOBRE P0, dbbi, faed, S661 Y clean70 ===\n" + "=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    mc: dict[str, tuple[float, float, float]] = ctx["mc"]  # type: ignore[assignment]
    dbbi, faed, p0 = soup["dbbi"], soup["faed"], soup["P0"]
    s661 = dbbi + faed
    dbbi_r, faed_r, s661_r, p0_r = dbbi[::-1], faed[::-1], s661[::-1], p0[::-1]
    c70_r, c70_4610_r = str(ctx["c70_canon"])[::-1], str(ctx["c70_c4610"])[::-1]

    print(f"  Empalme S661[::-1][565:575] = '{faed_r[-5:]}' + '{dbbi_r[:5]}' = '{s661_r[565:575]}'")
    for name, s in [("dbbi_rev", dbbi_r), ("c70_canon_r", c70_r), ("c70_4610_r", c70_4610_r), ("faed_rev", faed_r), ("S661_rev", s661_r), ("P0_rev", p0_r)]:
        t_be, t_gi, t_4 = tokenize_escapes(s, {"b", "e"}), tokenize_escapes(s, {"g", "i"}), tokenize_escapes(s, {"b", "e", "g", "i"})
        t_ltr = tokenize_left_absorb_ltr(s[::-1], {"b", "e"})
        print(
            f"    {name:12s} len={len(s):3d} | (b,e): n={len(t_be):3d} u={len(set(t_be)):2d} IC={index_of_coincidence(t_be):.4f} "
            f"| (g,i): n={len(t_gi):3d} u={len(set(t_gi)):2d} IC={index_of_coincidence(t_gi):.4f} "
            f"| 4esc: n={len(t_4):3d} u={len(set(t_4)):2d} | ltr_abs(b,e)={len(t_ltr)}(u={len(set(t_ltr))})"
        )
        for seq in (t_be, t_gi, t_4, t_ltr):
            str_cands.update(["".join(seq), "-".join(seq), "".join(seq[::-1])])
        primary_cands.update([s, "".join(t_be), "-".join(t_be), "-".join(t_ltr)])

    print("\n  [1.1] Pares clave entre las 36 combinaciones (c1, c2) sobre dbbi[::-1], faed[::-1], S661[::-1]:")
    best_grid_ic: list[tuple[float, str, int, int, int, int, float]] = []
    for c1, c2 in itertools.combinations(ALPHA_9, 2):
        esc = frozenset((c1, c2))
        td, tf, ts = tokenize_escapes(dbbi_r, esc), tokenize_escapes(faed_r, esc), tokenize_escapes(s661_r, esc)
        n_s, u_s, delta, ic_s = len(ts), len(set(ts)), len(td) + len(tf) - len(ts), index_of_coincidence(ts)
        dims = factor_dims(n_s, min_dim=4)
        top_g = (0.0, 0, 0)
        for r, c in dims:
            cic, ric = grid_ic(ts, r, c)
            best_grid_ic.append((max(cic, ric), f"S661r({c1},{c2})", r, c, n_s, u_s, ic_s))
            if max(cic, ric) > top_g[0]:
                top_g = (max(cic, ric), r, c)
        pair = f"({c1},{c2})"
        if pair in ("(b,e)", "(g,i)", "(c,g)", "(e,g)", "(h,e)", "(c,a)") or u_s <= 24 or delta != 0 or any(n_s % d == 0 for d in (13, 19, 25, 26, 32, 50)):
            dim_s = ",".join(f"{r}x{c}" for r, c in dims[:4]) or "-"
            g_tag = f"{top_g[0]:.4f}@{top_g[1]}x{top_g[2]}" if top_g[1] else "-"
            print(f"    {pair}: dbbi_r={len(td):2d}(u={len(set(td)):2d}) + faed_r={len(tf):3d}(u={len(set(tf)):2d}) -> S661_r={n_s:3d}(u={u_s:2d}, d={delta:+d}, IC={ic_s:.4f}, dims=[{dim_s}], maxGridIC={g_tag})")
        if u_s <= 25:
            str_cands.add("-".join(ts))

    best_grid_ic.sort(key=lambda t: t[0], reverse=True)
    print("  [1.2] Top 6 ICs por dimension de grilla exacta en S661[::-1] (36 pares):")
    for gic, lbl, r, c, ns, us, ics in best_grid_ic[:6]:
        print(f"    IC={gic:.4f} [{lbl:12s} {r:3d}x{c:<3d}] len={ns} uniq={us} globalIC={ics:.4f}")
    for sname, sraw in [("dbbi_rev(91)", dbbi_r), ("c70_rev(70)", c70_r), ("faed_rev(570)", faed_r), ("S661_rev(661)", s661_r)]:
        pics = sorted(((periodic_mean_ic(sraw, p), p) for p in range(2, min(46, len(sraw) // 2))), reverse=True)[:4]
        print(f"    CharIC {sname:13s}: " + ", ".join(f"p={p:2d}:{v:.4f}" for v, p in pics))

    poly_res: list[tuple[float, str, str, list[str]]] = []
    kw_specs = [("AZ", ""), ("K91", K91_SOUP), ("lastwords", "lastwordsbeforearchichoice"), ("msl", "matrixsumlist"), ("ETAOIN", "ETAOINSHRDLCUMWFGYPBVKJXZ")]
    for plbl, ts in [("rev_be_532", tokenize_escapes(s661_r, {"b", "e"})), ("rev_gi_515", tokenize_escapes(s661_r, {"g", "i"})), ("rev_cg_526", tokenize_escapes(s661_r, {"c", "g"}))]:
        cnt = Counter(ts)
        u_lex = sorted(cnt)
        orders = [("lex", u_lex), ("fdesc", [t for t, _ in cnt.most_common()]), ("first", list(dict.fromkeys(ts))), ("revlex", u_lex[::-1])]
        for oname, t_ord in orders:
            for kw_name, kw in kw_specs:
                for omit in ("J", "Q"):
                    mp = dict(zip(t_ord, build_polybius_alpha(kw, omit)))
                    s_out = "".join(mp[t] for t in ts)
                    for rlbl, txt in [("fwd", s_out), ("back", s_out[::-1])]:
                        qv = score_qg(txt, qg, floor)
                        poly_res.append((qv, f"{plbl}:{oname}:{kw_name}_{omit}:{rlbl}", txt, find_words(txt) if qv > -7.2 else []))
    poly_res.sort(key=lambda t: t[0], reverse=True)
    for _, _, txt, _ in poly_res[:40]:
        str_cands.update([txt.lower(), sha_hex(txt.lower())]); primary_cands.add(txt.lower())
    poly_kw = [r for r in poly_res if "ETAOIN" not in r[1]]
    poly_eta = [r for r in poly_res if "ETAOIN" in r[1]]
    mu_p, sd_p, mx_p = mc["poly_az"]
    mu_e, sd_e, mx_e = mc["poly_eta"]
    print(f"  [1.3] Polybius 5x5 sobre S661[::-1] ({len(poly_res)} evals | MC_AZ={mu_p:.3f}(max={mx_p:.3f}) | MC_ETA={mu_e:.3f}(max={mx_e:.3f})):")
    for qv, lbl, txt, ws in poly_kw[:2]:
        print(f"    [AZ/KW ] QG={qv:7.3f} (z={(qv-mu_p)/max(1e-9,sd_p):+5.2f}) [{lbl:32s}] -> {txt[:44]!r} words={ws}")
    for qv, lbl, txt, ws in poly_eta[:2]:
        print(f"    [ETAOIN] QG={qv:7.3f} (z={(qv-mu_e)/max(1e-9,sd_e):+5.2f}) [{lbl:32s}] -> {txt[:44]!r} words={ws}")

    vic_res: list[tuple[float, str, str]] = []
    for sname, s_src in [("S661_rev", s661_r), ("faed_rev", faed_r), ("dbbi_rev", dbbi_r), ("P0_rev", p0_r)]:
        for dmode, tr in [("19", TRANS_19), ("08", TRANS_08)]:
            digs = s_src.translate(tr)
            for s1, s2 in itertools.combinations("123456789", 2):
                for zfree in (True, False):
                    tbl = VIC_TABLE_32 if (not zfree and s1 == "1" and s2 == "4") else build_vic_table_for_straddles(s1, s2, VIC_ALPHA_28, zero_free=zfree)
                    dec = decode_vic_digits(digs, tbl, (s1, s2))
                    vic_res.append((score_qg(dec, qg, floor), f"{sname}({dmode}):{'z9' if zfree else 'z10'}({s1},{s2})", dec))
    vic_res.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec in vic_res[:20]:
        cl = dec.replace(".", "").lower()
        str_cands.update([dec.lower(), cl, sha_hex(cl)])
        primary_cands.add(cl)
    print("  [1.4] Top 4 VIC Straddling Checkerboard sobre streams `[::-1]` (36 pares x 1..9/0..8):")
    for qv, lbl, dec in vic_res[:4]:
        print(f"    QG={qv:7.3f} [{lbl:30s}] -> {dec[:54]!r}")


def section2_mirror_rotations_diffs(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str],
    byte_cands: set[bytes], primary_cands: set[str], secp_hits: list[tuple[str, int, str]],
) -> None:
    """[2] Espejo de digitos (9..1 / 8..0), rotaciones 180/90, transpose+reverse y diferencias inversas."""
    print("\n" + "=" * 94 + "\n=== [2] ESPEJO DE VALORES (9..1 / 8..0), ROTACIONES 180/90 Y DIFERENCIAS INVERSAS ===\n" + "=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    dbbi, faed, abba1 = soup["dbbi"], soup["faed"], soup["abba1"]
    c70_canon, c70_4610 = str(ctx["c70_canon"]), str(ctx["c70_c4610"])

    print("  [2.1] Espejo de valores (`a=9..i=1`, `a=8..i=0`, `e=5` centro fijo) + `[::-1]`:")
    mirror_top_b, mirror_top_v = [], []
    for sname, sraw in [("dbbi", dbbi), ("c70_canon", c70_canon), ("c70_4610", c70_4610), ("faed", faed), ("S661", dbbi + faed)]:
        for rtag, seq in [("fwd", sraw), ("rev", sraw[::-1])]:
            s_mir, d91, d80 = seq.translate(TRANS_MIR_ALPHA), seq.translate(TRANS_MIR_91), seq.translate(TRANS_MIR_80)
            str_cands.update([s_mir, d91, d80])
            if sname in ("dbbi", "c70_canon", "faed"):
                primary_cands.update([s_mir, d91, d80])
            for dtag, dstr, base in [("9..1_b10", d91, 10), ("8..0_b10", d80, 10), ("8..0_b9", d80, 9)]:
                val = int(dstr, base)
                bs = val.to_bytes((val.bit_length() + 7) // 8, "big") if val > 0 else b"\x00"
                check_buffer(bs, f"{sname}_{rtag}:{dtag}", byte_cands, str_cands, primary_cands, secp_hits)
                r, _, _, run = ascii_metrics(bs)
                mirror_top_b.append((r, run, f"{sname}_{rtag}:{dtag}", bs))
            for dtag, dstr in [("9..1", d91), ("8..0", d80)]:
                dec14 = decode_vic_digits(dstr, VIC_TABLE_32, ("1", "4"))
                mirror_top_v.append((score_qg(dec14, qg, floor), f"{sname}_{rtag}:{dtag}:vic32", dec14))
                for s1, s2 in (("9", "6"), ("8", "5"), ("2", "5")):
                    dec = decode_vic_digits(dstr, build_vic_table_for_straddles(s1, s2, VIC_ALPHA_28, zero_free=(dtag == "9..1")), (s1, s2))
                    mirror_top_v.append((score_qg(dec, qg, floor), f"{sname}_{rtag}:{dtag}:vic({s1},{s2})", dec))
            if sname == "dbbi":
                t_he, t_ca = tokenize_escapes(s_mir, {"h", "e"}), tokenize_escapes(s_mir, {"c", "a"})
                print(f"    dbbi_{rtag}_mir: len(h,e)={len(t_he)}(u={len(set(t_he))}) | len(c,a)={len(t_ca)}(u={len(set(t_ca))}) | d91[:18]={d91[:18]}")

    mirror_top_b.sort(key=lambda t: (t[0], t[1]), reverse=True)
    mirror_top_v.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec in mirror_top_v[:12]:
        str_cands.update([dec.lower(), dec.replace(".", "").lower()])
    print("    Top 3 BigInt->bytes en espejos:", [(f"{r*100:.1f}%", run, lbl, bs[:24]) for r, run, lbl, bs in mirror_top_b[:3]])
    print("    Top 3 VIC en espejos:         ", [(f"{q:.3f}", lbl, dec[:36]) for q, lbl, dec in mirror_top_v[:3]])

    print("\n  [2.2] Rotaciones matriciales (`rot180`, `T[::-1]`, `[::-1].T`, `fliplr`, `flipud`) + `matrixsumlist`:")
    shape_specs = [
        ("dbbi", dbbi, [(7, 13), (13, 7)]), ("c70", c70_canon, [(7, 10), (10, 7), (14, 5)]),
        ("faed", faed, [(19, 30), (30, 19), (57, 10), (15, 38)]),
        ("S640", c70_4610 + faed, [(64, 10), (32, 20), (80, 8)]), ("P0", soup["P0"], [(15, 51), (17, 45), (9, 85)]),
    ]
    msl_bytes = np.array([ord(c) for c in "matrixsumlist"], dtype=np.int64)
    rot_msl_hits, rot_vic_hits = [], []
    for sname, sraw, shapes in shape_specs:
        for R, C in shapes:
            mat = np.array(list(sraw)).reshape((R, C))
            transforms = {"rot180": mat[::-1, ::-1], "rot180_col": mat[::-1, ::-1].T, "T_rev": mat.T[::-1], "rev_T": mat[::-1].T, "fliplr": mat[:, ::-1], "flipud": mat[::-1, :]}
            for tname, tmat in transforms.items():
                tstr = "".join(tmat.ravel().tolist())
                str_cands.add(tstr)
                if sname in ("dbbi", "c70"):
                    primary_cands.add(tstr)
                for mname, tr in [("19", TRANS_19), ("08", TRANS_08), ("91", TRANS_MIR_91)]:
                    dvec = np.array([int(c) for c in tstr.translate(tr)], dtype=np.int64).reshape(tmat.shape)
                    for arr in (dvec.sum(axis=1), dvec.sum(axis=0)):
                        str_cands.update(["".join(str(int(x)) for x in arr), "".join(chr(97 + int(x) % 26) for x in arr)])
                        if len(arr) == 13 and sname == "dbbi":
                            for mlbl, mb in [("msl", msl_bytes), ("msl_rev", msl_bytes[::-1])]:
                                for olbl, oarr in [("sub", mb - arr), ("xor", mb ^ arr), ("add", mb + arr)]:
                                    bs = bytes(int(x) % 256 for x in oarr)
                                    r, _, _, run = ascii_metrics(bs)
                                    rot_msl_hits.append((r, run, f"dbbi({R}x{C}):{tname}:{mname}:{mlbl}:{olbl}", bs))
                                    check_buffer(bs, f"rot_msl:{tname}:{olbl}", byte_cands, str_cands, primary_cands, secp_hits, keep_raw=(r == 1.0))
                        if len(arr) in (32, 64) and sname == "S640":
                            hex64 = "".join(f"{int(x) % 16:x}" for x in arr)
                            str_cands.add(hex64); primary_cands.add(hex64)
                if sname in ("dbbi", "faed") and tname in ("rot180", "T_rev", "rev_T"):
                    dec = decode_vic_digits(tstr.translate(TRANS_19), VIC_TABLE_32, ("1", "4"))
                    rot_vic_hits.append((score_qg(dec, qg, floor), f"{sname}({R}x{C}):{tname}:vic19", dec))

    for albl, aseq in [("abba1_inv", abba1.translate(str.maketrans("ab", "ba"))), ("abba1_rev", abba1[::-1]), ("abba1_rev_inv", abba1[::-1].translate(str.maketrans("ab", "ba")))]:
        check_buffer(decode_abba(aseq), albl, byte_cands, str_cands, primary_cands, secp_hits, keep_raw=True)
    g14_r180 = np.array(GENESIS_14X14, dtype=np.int64)[::-1, ::-1]
    dbbi_g180_1 = "".join(c for c, b in zip(dbbi[::-1], g14_r180[np.triu_indices(14, k=1)]) if b == 1)
    str_cands.update(["tsilmusxirtam", dbbi_g180_1, dbbi_g180_1[::-1]]); primary_cands.add("tsilmusxirtam")

    rot_msl_hits.sort(key=lambda t: (t[0], t[1]), reverse=True)
    rot_vic_hits.sort(key=lambda t: t[0], reverse=True)
    print("    Top 4 matrixsumlist sobre dbbi rotado:")
    for r, run, lbl, bs in rot_msl_hits[:4]:
        print(f"      {r*100:5.1f}% run={run:2d} [{lbl:40s}] -> {bs!r}")
    print("    Top 3 VIC sobre matrices rotadas:")
    for qv, lbl, dec in rot_vic_hits[:3]:
        print(f"      QG={qv:7.3f} [{lbl:32s}] -> {dec[:50]!r}")

    print("\n  [2.3] Diferencias adyacentes inversas y sumas acumuladas desde el final (cumsum[::-1]):")
    diff_res: list[tuple[float, str, str]] = []
    for sname, sraw in [("dbbi", dbbi), ("dbbi_rev", dbbi[::-1]), ("c70", c70_canon), ("faed", faed), ("faed_rev", faed[::-1])]:
        for base_lbl, tr in [("19", TRANS_19), ("08", TRANS_08), ("mir91", TRANS_MIR_91)]:
            v = np.array([int(c) for c in sraw.translate(tr)], dtype=np.int64)
            for oname, vec in [("adj_bwd", v[:-1] - v[1:]), ("adj_fwd", v[1:] - v[:-1]), ("rev_cum", np.cumsum(v[::-1])[::-1]), ("fwd_cum", np.cumsum(v))]:
                d10, d9 = "".join(str(int(x) % 10) for x in vec), "".join(str(int(x) % 9) for x in vec)
                s26 = "".join(chr(97 + int(x) % 26) for x in vec)
                str_cands.update([d10, d9, s26])
                diff_res.append((score_qg(s26, qg, floor), f"{sname}:{base_lbl}:{oname}:m26", s26))
                dec_v = decode_vic_digits(d10, VIC_TABLE_32, ("1", "4"))
                diff_res.append((score_qg(dec_v, qg, floor), f"{sname}:{base_lbl}:{oname}:vic", dec_v))
                if oname in ("rev_cum", "adj_bwd"):
                    check_buffer(decode_bigint_ascii(d10), f"{sname}:{base_lbl}:{oname}:b10", byte_cands, str_cands, primary_cands, secp_hits)
                    if sname in ("dbbi", "dbbi_rev"):
                        primary_cands.update([s26, dec_v.lower(), dec_v.replace(".", "").lower()])
    diff_res.sort(key=lambda t: t[0], reverse=True)
    for _, _, txt in diff_res[:10]:
        primary_cands.add(txt.replace(".", "").lower())
    for qv, lbl, txt in diff_res[:4]:
        print(f"    QG={qv:7.3f} [{lbl:34s}] -> {txt[:50]!r}")


def section3_reverse_couplings_and_cts(
    ctx: dict[str, object], qg: dict[str, float], floor: float, str_cands: set[str],
    byte_cands: set[bytes], primary_cands: set[str], secp_hits: list[tuple[str, int, str]],
) -> dict[str, list[tuple[str, bytes]]]:
    """[3] Acoplamientos inversos (M91[::-1], K91[::-1], VIC149[::-1]) y estructura inversa de CTs."""
    print("\n" + "=" * 94 + "\n=== [3] ACOPLAMIENTOS INVERSOS (`VIC149[::-1]`, `M91[::-1]`, `K91[::-1]`) Y CTs INVERTIDOS ===\n" + "=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    mc: dict[str, tuple[float, float, float]] = ctx["mc"]  # type: ignore[assignment]
    dbbi, faed = soup["dbbi"], soup["faed"]
    dbbi_r, faed_r, vic_r = dbbi[::-1], faed[::-1], VIC149[::-1]

    t_vr_14 = tokenize_escapes(vic_r, {"1", "4"})
    dec_vr_raw = decode_vic_digits(vic_r, VIC_TABLE_32, ("1", "4"))
    dec_vr_tokrev = "".join(VIC_TABLE_32.get(t[::-1], "?") for t in t_vr_14)
    vic_mir9 = VIC149.translate(str.maketrans("0123456789", "9876543210"))
    vic_mir10 = VIC149.translate(str.maketrans("0123456789", "0987654321"))
    assert "".join(VIC_TABLE_32[t[2]] for t in parse_vic149_tokens(VIC149)[::-1]).lower() == M91[::-1]

    vic_scan: list[tuple[float, str, str, list[str]]] = [
        (score_qg(dec_vr_raw, qg, floor), "VIC149_rev:vic32(1,4)", dec_vr_raw, find_words(dec_vr_raw)),
        (score_qg(dec_vr_tokrev, qg, floor), "VIC149_rev:tok[::-1](1,4)", dec_vr_tokrev, find_words(dec_vr_tokrev)),
    ]
    for vname, vdigs in [("VIC149_rev", vic_r), ("VIC149_mir9", vic_mir9), ("VIC149_mir9_rev", vic_mir9[::-1]), ("VIC149_mir10_rev", vic_mir10[::-1])]:
        for s1, s2 in itertools.combinations("0123456789", 2):
            for aname, alpha in [("VIC28", VIC_ALPHA_28), ("VIC28_rev", VIC_ALPHA_28[::-1]), ("VIC28_col", VIC_ALPHA_28_COL)]:
                dec = decode_vic_digits(vdigs, build_vic_table_for_straddles(s1, s2, alpha, zero_free=False), (s1, s2))
                qv = score_qg(dec, qg, floor)
                vic_scan.append((qv, f"{vname}:{aname}({s1},{s2})", dec, find_words(dec) if qv > -6.8 else []))
    for vtag, vdigs in [("VIC149", VIC149), ("VIC149_rev", vic_r)]:
        for klbl, ksrc in [("S661r", (faed_r + dbbi_r)[:149]), ("faed_r", faed_r[:149]), ("2xdbbi_r", (dbbi_r * 2)[:149])]:
            for base_lbl, tr in [("19", TRANS_19), ("08", TRANS_08), ("mir91", TRANS_MIR_91)]:
                kd, vd = [int(c) for c in ksrc.translate(tr)], [int(c) for c in vdigs]
                for op, dv in [("sub10", [(a - b) % 10 for a, b in zip(vd, kd)]), ("add10", [(a + b) % 10 for a, b in zip(vd, kd)])]:
                    dec = decode_vic_digits("".join(str(x) for x in dv), VIC_TABLE_32, ("1", "4"))
                    vic_scan.append((score_qg(dec, qg, floor), f"{vtag}^{klbl}({base_lbl}):{op}", dec, find_words(dec)))
    vic_scan.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec, _ in vic_scan[:25]:
        cl = dec.replace(".", "").lower()
        str_cands.update([dec.lower(), cl, sha_hex(cl)]); primary_cands.add(cl)
    str_cands.update([vic_r, vic_mir9, vic_mir9[::-1], M91[::-1], K91_SOUP[::-1], K91_SHA256[::-1]])
    primary_cands.update([vic_r, M91[::-1], K91_SOUP[::-1], K91_SHA256[::-1]])

    mu_v, sd_v, mx_v = mc["vic45"]
    print(f"  [3.1] VIC149[::-1] (len=149, tok(1,4)={len(t_vr_14)}, uniq={len(set(t_vr_14))}) | Scan {len(vic_scan)} decodes (MC45_max={mu_v:.3f}+/-{sd_v:.3f}, max={mx_v:.3f}):")
    print(f"    vic32(VIC149_rev): QG={score_qg(dec_vr_raw, qg, floor):.3f} -> {dec_vr_raw[:54]!r}")
    print(f"    tok[::-1](1,4):    QG={score_qg(dec_vr_tokrev, qg, floor):.3f} -> {dec_vr_tokrev[:54]!r}")
    for qv, lbl, dec, ws in vic_scan[:4]:
        print(f"    Top QG={qv:7.3f} (z={(qv-mu_v)/max(1e-9,sd_v):+5.2f}) [{lbl:32s}] -> {dec[:44]!r} words={ws}")

    d_variants = {
        "dbbi": dbbi, "dbbi_rev": dbbi_r, "dbbi_mir": dbbi.translate(TRANS_MIR_ALPHA),
        "dbbi_rev_mir": dbbi_r.translate(TRANS_MIR_ALPHA),
        "dbbi_rot90": "".join(np.array(list(dbbi)).reshape(7, 13).T[::-1].ravel().tolist()),
    }
    k_variants = {"M91": M91, "M91_rev": M91[::-1], "K91": K91_SOUP, "K91_rev": K91_SOUP[::-1], "K91sha": K91_SHA256, "K91sha_rev": K91_SHA256[::-1]}
    cpl_qg, cpl_bytes, best_match91 = [], [], (0, "")
    for dn, ds in d_variants.items():
        d08, d19, dord = [ord(c) - 97 for c in ds], [ord(c) - 96 for c in ds], [ord(c) for c in ds]
        for kn, ks in k_variants.items():
            m_cnt = sum(a == b for a, b in zip(ds, ks))
            if m_cnt > best_match91[0]:
                best_match91 = (m_cnt, f"{dn}<->{kn}")
            k26, kord = [ord(c) - 97 if "a" <= c <= "z" else int(c) for c in ks], [ord(c) for c in ks]
            for dtag, dv in [("08", d08), ("19", d19)]:
                for op, vals in [("add26", [(a + b) % 26 for a, b in zip(k26, dv)]), ("sub26", [(a - b) % 26 for a, b in zip(k26, dv)]), ("rev26", [(b - a) % 26 for a, b in zip(k26, dv)])]:
                    txt = "".join(chr(97 + x) for x in vals)
                    cpl_qg.append((score_qg(txt, qg, floor), f"{dn}({dtag}):{op}:{kn}", txt, find_words(txt)))
            for op, bs in [
                ("xor", bytes(a ^ b for a, b in zip(kord, dord))), ("sub", bytes((a - b) % 256 for a, b in zip(kord, dord))),
                ("rsub", bytes((b - a) % 256 for a, b in zip(kord, dord))), ("xor_08", bytes(a ^ b for a, b in zip(kord, d08))),
                ("sub_08", bytes((a - b) % 256 for a, b in zip(kord, d08))),
            ]:
                check_buffer(bs, f"{dn}:{op}:{kn}", byte_cands, str_cands, primary_cands, secp_hits)
                r, _, _, run = ascii_metrics(bs)
                cpl_bytes.append((r, run, f"{dn}:{op}:{kn}", bs))

    h576_rev = "".join(sha_hex(t) for t in ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef", "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", MSL_DEC, "ciaobellao"]).translate(D2L)[::-1][:570]
    for klbl, ks570 in [("6xK91_rev", (K91_SOUP * 7)[::-1][:570]), ("7xK91rev", (K91_SOUP[::-1] * 7)[:570]), ("7xM91rev", (M91[::-1] * 7)[:570]), ("H576_d2l_rev", h576_rev)]:
        f08, k26 = [ord(c) - 97 for c in faed_r], [ord(c) - 97 if "a" <= c <= "z" else int(c) for c in ks570]
        for op, vals in [("sub26", [(a - b) % 26 for a, b in zip(f08, k26)]), ("rev26", [(b - a) % 26 for a, b in zip(f08, k26)])]:
            txt = "".join(chr(97 + x) for x in vals)
            cpl_qg.append((score_qg(txt, qg, floor), f"faed_rev:{op}:{klbl}", txt, find_words(txt)))

    cpl_qg.sort(key=lambda t: t[0], reverse=True)
    cpl_bytes.sort(key=lambda t: (t[0], t[1]), reverse=True)
    for _, _, txt, _ in cpl_qg[:25]:
        str_cands.update([txt, txt[::-1], sha_hex(txt)]); primary_cands.add(txt)
    mu91, sd91, mx91 = mc["cpl91_qg"]
    print(f"  [3.2] Couplings 91/570 invertidos (max match={best_match91[0]}/91 en {best_match91[1]} | MC91={mu91:.3f}+/-{sd91:.3f}, max={mx91:.3f}):")
    for qv, lbl, txt, ws in cpl_qg[:4]:
        print(f"    QG={qv:7.3f} (z={(qv-mu91)/max(1e-9,sd91):+5.2f}) [{lbl:32s}] -> {txt[:44]!r} words={ws}")
    for r, run, lbl, bs in cpl_bytes[:3]:
        print(f"    Byte {r*100:5.1f}% run={run:2d} [{lbl:28s}] -> {bs[:44]!r}")

    print("\n  [3.3] Estructura Base64 / Bytes / Bloques de CTs y Variantes Invertidas (`H2+H1`, `blk_rev`, `byte_rev`):")
    ct_variants: dict[str, list[tuple[str, bytes]]] = {}
    salph_raw, p32t_raw = load_ct("ct_salphaseion.txt"), load_ct("ct_p32_trailing.txt")
    h1, h2 = soup["H1_64"], soup["H2_64"]
    b_h2h1 = base64.b64decode(h2 + h1)
    assert b"Salted__" + b_h2h1[56:64] + b_h2h1[:48] + b_h2h1[64:96] == b"Salted__" + salph_raw[8:16] + salph_raw[16:][32:] + salph_raw[16:][:32]
    p32_h1 = b"".join((BASE_DIR / "ct_p32_trailing.txt").read_bytes().split()).decode("ascii")[:64]
    assert p32_h1.endswith("z") and h1.endswith("z")

    for cname in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        b64_s = b"".join((BASE_DIR / cname).read_bytes().split()).decode("ascii")
        raw = load_ct(cname)
        salt, enc = raw[8:16], raw[16:]
        blks = [enc[i : i + 16] for i in range(0, len(enc), 16)]
        b64_rev_ok, b64_rev_bs = False, b""
        try:
            b64_rev_bs = base64.b64decode(b64_s[::-1], validate=True)
            b64_rev_ok = True
            check_buffer(b64_rev_bs, f"{cname}:b64_rev", byte_cands, str_cands, primary_cands, secp_hits)
        except Exception:
            pass
        print(f"    {cname:20s}: len={len(raw):4d}B ({len(blks):2d} blks, rep={len(blks)-len(set(blks))}, ent={gsmg_oracle.entropia_shannon(enc):.3f}) | salt={salt.hex()} | b64_rev_dec={b64_rev_ok} (Salted={b64_rev_bs.startswith(b'Salted__')})")
        mid = (len(blks) // 2) * 16
        ct_variants[cname] = [
            ("blk_rev", b"Salted__" + salt + b"".join(blks[::-1])),
            ("blk_rev_revsalt", b"Salted__" + salt[::-1] + b"".join(blks[::-1])),
            ("revsalt", b"Salted__" + salt[::-1] + enc),
            ("byte_rev", b"Salted__" + salt + enc[::-1]),
            ("h2_h1_swap", b"Salted__" + salt + (enc[32:] + enc[:32] if len(enc) == 80 else enc[mid:] + enc[:mid])),
        ]
    for xtag, bx in [("salph^p32t", bytes(a ^ b for a, b in zip(salph_raw[16:], p32t_raw[16:]))), ("salph^p32t_rev", bytes(a ^ b for a, b in zip(salph_raw[16:], p32t_raw[16:][::-1])))]:
        check_buffer(bx, xtag, byte_cands, str_cands, primary_cands, secp_hits)
    print(f"    Cruce salph vs p32t (ambos 128B b64 con 'z' en idx 63): H1_salph[:10]={h1[:10]} | H1_p32t[:10]={p32_h1[:10]} | b64(H2+H1) == swap ok")
    return ct_variants


def eval_oracle_batch(ct_items: list[tuple[str, bytes]], pws: list[bytes], tag: str) -> int:
    """Evalua una lista de passphrases contra pares (nombre_ct, bytes_ct) en sha256/md5."""
    hits = 0
    for pw in pws:
        for cname, ct_raw in ct_items:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [{tag}] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    return hits


def section4_oracle(
    ctx: dict[str, object], ct_variants: dict[str, list[tuple[str, bytes]]],
    str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str], secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    """[4] Evaluacion en gsmg_oracle.py (~3,500 passphrases + CTs invertidos) + SECP256K1."""
    print("\n" + "=" * 94 + "\n=== [4] ORACULO CRIPTOGRAFICO (`gsmg_oracle.py`) + VARIANTES INVERTIDAS Y SECP256K1 ===\n" + "=" * 94)

    soup: dict[str, str] = ctx["soup"]  # type: ignore[assignment]
    core_tokens = [
        PHASE0_TEXT, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS, "matrixsumlist",
        "lastwordsbeforearchichoice", "thispassword", "shabef", "sha256", "ourfirsthintisyourlastcommand",
        "enter", "shabefanstoo", "479484matrixsumlistciaobellao", "479484", "ciaobellao",
        "salphaseion", "cosmicduality", M91, K91_SOUP, K91_SHA256, VIC149, soup["dbbi"],
        soup["faed"], soup["dbbi"] + soup["faed"], soup["P0"], str(ctx["c70_canon"]),
        soup["dbbi"].translate(TRANS_MIR_ALPHA), soup["dbbi"][::-1].translate(TRANS_MIR_ALPHA), soup["faed"][::-1].translate(TRANS_MIR_ALPHA),
    ]
    core_pws: set[bytes] = set()
    for s in core_tokens:
        for var in (s, s[::-1]):
            b = var.encode("utf-8", errors="ignore"); hx = sha_hex(b)
            core_pws.update([b, hx.encode(), hx[::-1].encode(), hashlib.md5(b).hexdigest().encode()])
    rev_ct_targets: set[bytes] = set(core_pws)
    for s in sorted(primary_cands)[:250]:
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore"); hx = sha_hex(b)
            core_pws.update([b, hx.encode(), hx[::-1].encode()])
            if len(rev_ct_targets) < 480:
                rev_ct_targets.update([b, hx.encode()])

    pws_set: set[bytes] = set(core_pws)
    for b in sorted(byte_cands):
        if len(pws_set) < 3550 and 1 <= len(b) <= 800:
            pws_set.update([b, sha_hex(b).encode()])
    for s in sorted(str_cands):
        if len(pws_set) >= 3550:
            break
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore"); hx = sha_hex(b)
            pws_set.update([b, hx.encode(), sha_hex(s[::-1]).encode(), hx[::-1].encode()])

    pw_list, core_list = sorted(pws_set), sorted(rev_ct_targets)
    cts_std = [(fn, load_ct(fn)) for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")]
    cts_rev_96 = [(f"{fn}:{vn}", raw) for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt") for vn, raw in ct_variants[fn]]
    cts_rev_cos = [(f"ct_cosmic.txt:{vn}", raw) for vn, raw in ct_variants["ct_cosmic.txt"]]
    n_evals = (len(pw_list) * len(cts_std) + len(core_list) * len(cts_rev_96) + len(core_list[:120]) * len(cts_rev_cos)) * 2
    print(f"  Pool: str={len(str_cands)} | bytes={len(byte_cands)} | primary={len(primary_cands)} | core_rev={len(core_list)}")
    print(f"  Evaluando {len(pw_list)} passphrases unicas en 3 CTs estandar + CTs invertidos (total={n_evals} evals)")

    t0 = time.time()
    hits = (
        eval_oracle_batch(cts_std, pw_list, "ORACLE HIT!")
        + eval_oracle_batch(cts_rev_96, core_list, "ORACLE HIT REV-CT!")
        + eval_oracle_batch(cts_rev_cos, core_list[:120], "ORACLE HIT REV-CT!")
    )
    dt = time.time() - t0
    print(f"  Oraculo finalizado en {dt:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt


def main() -> None:
    tee = TeeLogger(BASE_DIR / "out_exp592b.txt")
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        ctx = section0_controls(qg, floor)
        str_cands, byte_cands, primary_cands, secp_hits = set(), set(), set(), []
        section1_reverse_tokenization(ctx, qg, floor, str_cands, primary_cands)
        section2_mirror_rotations_diffs(ctx, qg, floor, str_cands, byte_cands, primary_cands, secp_hits)
        ct_variants = section3_reverse_couplings_and_cts(ctx, qg, floor, str_cands, byte_cands, primary_cands, secp_hits)
        n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(ctx, ct_variants, str_cands, byte_cands, primary_cands, secp_hits)
        print("\n" + "=" * 94)
        print(f"EXP 592B FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} | Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}")
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
