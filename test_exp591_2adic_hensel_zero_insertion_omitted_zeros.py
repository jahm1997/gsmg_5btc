"""
EXP 591: 2-Adic Hensel Lifting con INSERCION de Ceros (L -> L + k) sobre Ceros Omitidos/Eliminados:
  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - ct_phase2 (648), ct_phase3 (4090), ct_phase32 (447) + decodificadores nativos de sopa.
      - Control Positivo CFOB_no_zeros: CFOB.replace('o','') (22->29 con 7 '0's, c<=2; mas subcontrol 27->29 con 2 '0's)
        recupera exactamente b'thispassword' (12/12 a..z).
      - Control Positivo AGDA_no_zeros: AGDA.replace('o','') (60->63 con 3 '0's en [6,31,51])
        recupera exactamente b'lastwordsbeforearchichoice' (26/26 a..z).
      - Ablacion Contrafactual [ABL 1]: 10 cadenas aleatorias de 60 digitos en 1..9 -> 0 falsos positivos a..z.
  [1] Reglas Deterministas Estructurales de Insercion de '0' en dbbi (91), clean70 (70) y faed (570):
      - Antes/despues de 'b' (91+25=116 == len(P4)), 'e' (91+18=109), 15/17 'b' en muros (106/108),
        21 celdas de muro (112), 3 'a's (94), 10 posiciones de 'o' en AGDA+CFOB (91+10=101 == 101 unos Genesis).
      - Restauracion RLE / Bijective Base-9 con prefijos 'b', 'e', 'a' -> int(s_dec)->bytes (1..9 y 0..8).
  [2] Barrido Exhaustivo de Insercion de 1, 2 y 3 Ceros (91->92,93,94 y 70->71,72,73) en 1..9 y 0..8:
      - 1-cero (92 / 71 slots), 2-ceros (C(93,2)=4,278 / C(72,2)=2,556), 3-ceros (C(94,3)=134,044 / C(73,3)=62,196).
  [3] Busqueda en Arbol Hensel 2-Adico con Insercion de Ceros (LSB->MSB, 10^(8B) == 0 mod 2^(8B)) para k<=25, c<=2:
      - DFS exacto hasta profundidad exhaustiva + Beam estratificado por k en dbbi, clean70, dbbi_col_major,
        dbbi[::-1], tok63 y faed (1..9 y 0..8) hacia a..z, a..z0..9_ y ASCII imprimible 0x20..0x7e.
  [4] Oraculo Criptografico (gsmg_oracle.py) sobre ct_salphaseion, ct_p32_trailing, ct_cosmic + SECP256K1.
"""

from __future__ import annotations

import hashlib
import itertools
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (  # noqa: E402
    GENESIS_14X14,
    extract_clean70,
)
from test_exp561_dbbi_msl_colperm_bijective9_autokey_and_9x9 import (  # noqa: E402
    bijective9_to_int,
    int_to_min_bytes,
)
from test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis import (  # noqa: E402
    LASTWORDS,
    ascii_stats,
    decode_abba_bytes,
    decode_bigint_ascii,
    load_ct,
    load_soup,
    tokenize_dbbi,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import TeeLogger  # noqa: E402

TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")

AZ_SET = frozenset(range(97, 123))
ALNUM_SET = frozenset(list(range(97, 123)) + list(range(48, 58)) + [95])
PRINT_SET = frozenset(range(32, 127))

# Tabla de puntaje heuristico para priorizar sufixos plausibles en el beam
ETAOIN_BYTES = frozenset(b"etaoinshrdlu")
BSCORE = [0] * 256
for _b in range(256):
    if _b in ETAOIN_BYTES:
        BSCORE[_b] = 5
    elif 97 <= _b <= 122:
        BSCORE[_b] = 4
    elif 48 <= _b <= 57 or _b in (32, 95):
        BSCORE[_b] = 3
    elif 65 <= _b <= 90:
        BSCORE[_b] = 2
    elif 32 <= _b <= 126:
        BSCORE[_b] = 1


def _build_8step_patterns(max_c: int = 2) -> dict[int, list[tuple[int, int, int, tuple[int, ...], tuple[tuple[int, int], ...]]]]:
    """Precomputa transiciones validas de 8 digitos LSB->MSB con <= max_c ceros consecutivos."""
    pats: dict[int, list[tuple[int, int, int, tuple[int, ...], tuple[tuple[int, int], ...]]]] = {
        c: [] for c in range(max_c + 1)
    }

    def gen(step: int, cz_start: int, cz: int, r: int, offs: list[int], digs: list[tuple[int, int]]) -> None:
        if step == 8:
            pats[cz_start].append((r, 8 - r, cz, tuple(offs), tuple(digs)))
            return
        gen(step + 1, cz_start, 0, r, offs, digs + [(len(digs), step)])
        if cz < max_c:
            gen(step + 1, cz_start, cz + 1, r + 1, offs + [step], digs)

    for cs in range(max_c + 1):
        gen(0, cs, cs, 0, [], [])
    return pats


PATS_8_C2 = _build_8step_patterns(max_c=2)


def _check_leaf_bytes(val: int, valid_set: frozenset[int]) -> tuple[int, bytes]:
    """Calcula la racha LSB de bytes en valid_set y los bytes big-endian completos."""
    if val <= 0:
        return 0, b""
    nb = (val.bit_length() + 7) // 8
    bs = val.to_bytes(nb, "big")
    streak = 0
    for j in range(nb):
        if bs[nb - 1 - j] in valid_set:
            streak += 1
        else:
            break
    return streak, bs


def hensel_insert_dfs(
    digs: str,
    max_k: int,
    max_c: int,
    valid_set: frozenset[int],
    max_nodes: int = 1_500_000,
) -> dict[str, object]:
    """
    Solver exacto 2-adico Hensel con insercion de ceros (L -> L+k) de derecha a izquierda (LSB->MSB).
    Como 10^(8B) == 0 (mod 2^(8B)), al alcanzar la posicion decimal m = 8B el byte B-1 queda congelado.
    """
    n = len(digs)
    d_vals = [int(c) for c in digs]
    pow10 = [10**m for m in range(n + max_k + 2)]
    nodes = 0
    max_lsb = 0
    best_sample: tuple[int, int, tuple[int, ...], bytes, bytes] = (0, 0, (), b"", b"")
    sols: list[tuple[int, list[int], bytes]] = []
    aborted = False

    def dfs(idx: int, m: int, val: int, k_ins: int, cz: int, zpos: list[int]) -> None:
        nonlocal nodes, max_lsb, best_sample, aborted
        if nodes >= max_nodes:
            aborted = True
            return
        nodes += 1
        if m > 0 and (m & 7) == 0:
            b_idx = (m >> 3) - 1
            bv = (val >> (8 * b_idx)) & 0xFF
            if bv not in valid_set:
                return
            if b_idx + 1 > max_lsb:
                max_lsb = b_idx + 1
                nb = max(b_idx + 1, (val.bit_length() + 7) // 8)
                full_b = val.to_bytes(nb, "big")
                best_sample = (b_idx + 1, k_ins, tuple(zpos), full_b[-(b_idx + 1) :], full_b)
        if idx == 0:
            streak, bs = _check_leaf_bytes(val, valid_set)
            if streak > max_lsb:
                max_lsb = streak
                best_sample = (streak, k_ins, tuple(zpos), bs[-streak:] if streak else b"", bs)
            if bs and streak == len(bs):
                sols.append((k_ins, list(zpos), bs))
            return

        dfs(idx - 1, m + 1, val + d_vals[idx - 1] * pow10[m], k_ins, 0, zpos)
        if not aborted and k_ins < max_k and cz < max_c:
            zpos.append(m)
            dfs(idx, m + 1, val, k_ins + 1, cz + 1, zpos)
            zpos.pop()

    dfs(n, 0, 0, 0, 0, [])
    return {
        "nodes": nodes,
        "aborted": aborted,
        "max_lsb": max_lsb,
        "best_sample": best_sample,
        "sols": sols,
    }


def hensel_insert_beam(
    digs: str,
    max_k: int,
    valid_set: frozenset[int],
    beam_per_k: int = 200,
) -> dict[str, object]:
    """
    Beam search 2-adico por bloques de 8 digitos (m = 8B) estratificado por k insertados (max_c=2).
    Cubre k<=25 manteniendo cobertura completa de colas con <= 5 digitos restantes y salidas directas en 6..8.
    """
    n = len(digs)
    d_vals = [int(c) for c in digs]
    pow10 = [10**m for m in range(n + max_k + 4)]
    max_c = 2

    # Estado: (neg_score, idx, cz, k_ins, val, zpos_tuple)
    beam: list[tuple[int, int, int, int, int, tuple[int, ...]]] = [(0, n, 0, 0, 0, ())]
    sols_map: dict[tuple[int, bytes], list[int]] = {}
    max_lsb = 0
    best_sample: tuple[int, int, tuple[int, ...], bytes, bytes] = (0, 0, (), b"", b"")
    total_expansions = 0

    def run_tail_dfs(
        start_idx: int,
        m0: int,
        start_val: int,
        start_k: int,
        start_cz: int,
        start_zpos: tuple[int, ...],
        limit_m: int | None = None,
    ) -> None:
        nonlocal max_lsb, best_sample, total_expansions
        stack = [(start_idx, m0, start_val, start_k, start_cz, start_zpos)]
        while stack:
            c_idx, c_m, c_val, c_k, c_cz, c_zp = stack.pop()
            total_expansions += 1
            if c_m > m0 and (c_m & 7) == 0:
                b_idx = (c_m >> 3) - 1
                if ((c_val >> (8 * b_idx)) & 0xFF) not in valid_set:
                    continue
                if b_idx + 1 > max_lsb:
                    max_lsb = b_idx + 1
                    nb = max(b_idx + 1, (c_val.bit_length() + 7) // 8)
                    full_b = c_val.to_bytes(nb, "big")
                    best_sample = (b_idx + 1, c_k, c_zp, full_b[-(b_idx + 1) :], full_b)
            if c_idx == 0:
                streak, bs = _check_leaf_bytes(c_val, valid_set)
                if streak > max_lsb:
                    max_lsb = streak
                    best_sample = (streak, c_k, c_zp, bs[-streak:] if streak else b"", bs)
                if bs and streak == len(bs):
                    sols_map.setdefault((c_k, bs), list(c_zp))
                continue
            if limit_m is not None and c_m >= limit_m:
                continue
            if limit_m is not None and c_idx > (limit_m - c_m):
                continue
            if c_k < max_k and c_cz < max_c:
                # Si estamos en modo acotado (6..8 -> 0), solo insertar cero si aun quedan digitos suficientes
                if limit_m is None or c_idx <= (limit_m - c_m - 1):
                    stack.append((c_idx, c_m + 1, c_val, c_k + 1, c_cz + 1, c_zp + (c_m,)))
            stack.append((c_idx - 1, c_m + 1, c_val + d_vals[c_idx - 1] * pow10[c_m], c_k, 0, c_zp))

    max_blocks = (n + max_k) // 8 + 1
    for b in range(max_blocks):
        m0 = 8 * b
        shift = 8 * b
        p10 = pow10[m0 : m0 + 8]
        next_by_k: dict[int, dict[tuple[int, int], tuple[int, int, int, int, int, tuple[int, ...]]]] = {}

        for neg_sc, idx, cz, k_ins, val, zpos in beam:
            if idx <= 5:
                run_tail_dfs(idx, m0, val, k_ins, cz, zpos, limit_m=None)
                continue

            if idx <= 8:
                run_tail_dfs(idx, m0, val, k_ins, cz, zpos, limit_m=m0 + 8)

            rem_k = max_k - k_ins
            for r, d_cons, cz_end, offs, d_pairs in PATS_8_C2[cz]:
                if r > rem_k or d_cons >= idx:
                    continue
                total_expansions += 1
                nv = val
                for d_off, step in d_pairs:
                    nv += d_vals[idx - 1 - d_off] * p10[step]
                bv = (nv >> shift) & 0xFF
                if bv in valid_set:
                    nk = k_ins + r
                    nsc = neg_sc - BSCORE[bv]
                    n_idx = idx - d_cons
                    nzp = zpos + tuple(m0 + s for s in offs)
                    if b + 1 > max_lsb:
                        max_lsb = b + 1
                        nb = max(b + 1, (nv.bit_length() + 7) // 8)
                        full_b = nv.to_bytes(nb, "big")
                        best_sample = (b + 1, nk, nzp, full_b[-(b + 1) :], full_b)
                    bucket = next_by_k.setdefault(nk, {})
                    dedup_key = (n_idx, nv)
                    prev = bucket.get(dedup_key)
                    cand_item = (nsc, n_idx, cz_end, nk, nv, nzp)
                    if prev is None or (nsc, cz_end) < (prev[0], prev[2]):
                        bucket[dedup_key] = cand_item

        if not next_by_k:
            break
        beam = []
        for nk in sorted(next_by_k):
            lst = list(next_by_k[nk].values())
            if len(lst) > beam_per_k:
                lst.sort(key=lambda t: (t[0], t[1], t[2], t[4]))
                beam.extend(lst[:beam_per_k])
            else:
                beam.extend(lst)

    sols = [(k_ins, zpos, bs) for (k_ins, bs), zpos in sorted(sols_map.items(), key=lambda it: (it[0][0], it[0][1]))]
    return {
        "expansions": total_expansions,
        "max_lsb": max_lsb,
        "best_sample": best_sample,
        "sols": sols,
    }


def register_bytes(
    label: str,
    bs: bytes,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
    keep_bytes: bool = False,
    is_primary: bool = False,
) -> tuple[float, int, int, int]:
    """Evalua metricas ASCII/SECP256K1 sobre bytes y registra candidatos relevantes."""
    if not bs:
        return 0.0, 0, 0, 0
    pr, lo, n, run = ascii_stats(bs)
    ratio = pr / max(1, n)
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            w = bs[off : off + 32]
            ok, who = gsmg_oracle.check_secp256k1_privkey(w)
            if ok:
                secp_hits.append((f"{label}@off{off}", str(who), w.hex()))
    if keep_bytes or ratio >= 0.72 or run >= 7 or len(bs) == 32:
        byte_cands.add(bs)
    if pr == n and 3 <= n <= 180:
        asc = bs.decode("ascii")
        str_cands.add(asc)
        if is_primary and n >= 6:
            primary_cands.add(asc)
    return ratio, run, lo, n


def section0_controls(soup: dict[str, str]) -> None:
    """[0] Controles positivos reales, CFOB_no_o, AGDA_no_o y ablacion contrafactual sobre 10 cadenas aleatorias."""
    print("=" * 94)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION CONTRAFACTUAL (/strict-compliance) ===")
    print("=" * 94)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 is not None and res_p2.get("racha") == 648, f"Fallo CTRL 1 p2: {res_p2}"

    pw_p3 = b"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), pw_p3, md="sha256")
    assert res_p3 is not None and res_p3.get("racha") == 4090, f"Fallo CTRL 1 p3: {res_p3}"

    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 is not None and res_p32.get("racha") == 447, f"Fallo CTRL 1 p32: {res_p32}"

    assert decode_bigint_ascii(soup["agda"].translate(TRANS_19)) == LASTWORDS.encode("ascii")
    assert decode_bigint_ascii(soup["cfob"].translate(TRANS_19)) == b"thispassword"
    assert decode_abba_bytes(soup["abba1"]) == b"matrixsumlist"
    assert decode_abba_bytes(soup["abba2"]) == b"enter"
    assert sum(sum(r) for r in GENESIS_14X14) == 101
    p4_full = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip().split("z")[4]
    assert len(p4_full) == 116
    print(
        f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | ct_phase3 racha={res_p3['racha']} "
        f"| ct_phase32 racha={res_p32['racha']} | Genesis_ones=101 | len(P4)=116"
    )

    # [CTRL 2a] CFOB_no_zeros: CFOB.replace('o', '') tiene 22 chars (7 'o's eliminadas: [2,9,13,14,19,23,24])
    cfob_str = soup["cfob"]
    cfob_o_idx = [i for i, ch in enumerate(cfob_str) if ch == "o"]
    assert len(cfob_str) == 29 and cfob_o_idx == [2, 9, 13, 14, 19, 23, 24]
    cfob_no_o = cfob_str.replace("o", "").translate(TRANS_19)
    assert len(cfob_no_o) == 22

    r_cfob_dfs = hensel_insert_dfs(cfob_no_o, max_k=7, max_c=2, valid_set=AZ_SET)
    assert len(r_cfob_dfs["sols"]) == 1 and r_cfob_dfs["sols"][0][2] == b"thispassword"
    k_cfob, lsb_cfob, bs_cfob = r_cfob_dfs["sols"][0]
    msb_cfob = sorted(28 - m for m in lsb_cfob)
    assert msb_cfob == cfob_o_idx

    r_cfob_beam = hensel_insert_beam(cfob_no_o, max_k=25, valid_set=AZ_SET, beam_per_k=250)
    assert any(s[2] == b"thispassword" and s[0] == 7 for s in r_cfob_beam["sols"])

    # Subcontrol 27->29 (eliminando exactamente 2 'o's de CFOB)
    cfob_27 = "".join(c for i, c in enumerate(cfob_str) if i not in cfob_o_idx[:2]).translate(TRANS_19)
    assert len(cfob_27) == 27
    r_cfob27 = hensel_insert_dfs(cfob_27, max_k=2, max_c=2, valid_set=AZ_SET)
    assert len(r_cfob27["sols"]) == 1 and r_cfob27["sols"][0][2] == b"thispassword"
    print(
        f"  [CTRL 2a PASS] CFOB_no_o ({len(cfob_no_o)}->29, k={k_cfob} '0's en LSB={lsb_cfob} / MSB={msb_cfob}): "
        f"DFS({r_cfob_dfs['nodes']} nodos) & Beam(k<=25, {len(r_cfob_beam['sols'])} sol) -> {bs_cfob!r} (12/12 a..z); "
        f"subcontrol 27->29 ({r_cfob27['nodes']} nodos) -> {r_cfob27['sols'][0][2]!r}!"
    )

    # [CTRL 2b] AGDA_no_zeros: AGDA.replace('o', '') (60 -> 63)
    agda_str = soup["agda"]
    agda_o_idx = [i for i, ch in enumerate(agda_str) if ch == "o"]
    assert len(agda_str) == 63 and agda_o_idx == [6, 31, 51]
    agda_no_o = agda_str.replace("o", "").translate(TRANS_19)
    assert len(agda_no_o) == 60

    r_agda_dfs = hensel_insert_dfs(agda_no_o, max_k=3, max_c=2, valid_set=AZ_SET)
    assert len(r_agda_dfs["sols"]) == 1 and r_agda_dfs["sols"][0][2] == b"lastwordsbeforearchichoice"
    k_agda, lsb_agda, bs_agda = r_agda_dfs["sols"][0]
    msb_agda = sorted(62 - m for m in lsb_agda)
    assert msb_agda == agda_o_idx

    r_agda_beam = hensel_insert_beam(agda_no_o, max_k=25, valid_set=AZ_SET, beam_per_k=250)
    assert any(s[2] == b"lastwordsbeforearchichoice" and s[0] == 3 for s in r_agda_beam["sols"])
    print(
        f"  [CTRL 2b PASS] AGDA_no_o ({len(agda_no_o)}->63, k={k_agda} '0's en LSB={lsb_agda} / MSB={msb_agda}): "
        f"DFS({r_agda_dfs['nodes']} nodos) & Beam(k<=25, {len(r_agda_beam['sols'])} sol) -> {bs_agda!r} (26/26 a..z)!"
    )

    # [ABL 1] 10 cadenas aleatorias de 60 digitos en 1..9 (DFS k<=5 + Beam k<=25)
    dfs_fp = 0
    beam_fp = 0
    max_dfs_lsb = 0
    max_beam_lsb = 0
    for seed in range(100, 110):
        rng = random.Random(seed)
        r60 = "".join(str(rng.randint(1, 9)) for _ in range(60))
        rd = hensel_insert_dfs(r60, max_k=5, max_c=2, valid_set=AZ_SET)
        rb = hensel_insert_beam(r60, max_k=25, valid_set=AZ_SET, beam_per_k=150)
        dfs_fp += len(rd["sols"])
        beam_fp += len(rb["sols"])
        max_dfs_lsb = max(max_dfs_lsb, int(rd["max_lsb"]))
        max_beam_lsb = max(max_beam_lsb, int(rb["max_lsb"]))
    assert dfs_fp == 0 and beam_fp == 0
    print(
        f"  [ABL 1 PASS] 10 cadenas aleatorias 60d en 1..9: DFS(k<=5) FP={dfs_fp}/10 (max_lsb={max_dfs_lsb}), "
        f"Beam(k<=25) FP={beam_fp}/10 (max_lsb={max_beam_lsb}). Cero sobreajuste."
    )


def _insert_zeros_at_positions(s: str, positions: list[int], count_each: int = 1, after: bool = False) -> str:
    """Inserta `count_each` ceros antes (o despues) de cada indice 0-based `positions` en `s`."""
    pos_counts = Counter(positions)
    out: list[str] = []
    for idx, ch in enumerate(s):
        c = pos_counts.get(idx, 0)
        if not after and c:
            out.append("0" * (c * count_each))
        out.append(ch)
        if after and c:
            out.append("0" * (c * count_each))
    if not after and pos_counts.get(len(s), 0):
        out.append("0" * (pos_counts[len(s)] * count_each))
    return "".join(out)


def _rle_zero_insert(s: str, trigger: str, after: bool = False) -> str:
    """Inserta 1 cero por cada corrida contigua de `trigger` (o len(corrida) ceros si RLE)."""
    out: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == trigger:
            j = i
            while j < n and s[j] == trigger:
                j += 1
            run_s = s[i:j]
            out.append((run_s + "0") if after else ("0" + run_s))
            i = j
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def _prefix_zero_variants(s: str, prefix: str, mode_19: bool) -> list[tuple[str, str]]:
    """Aplica reglas de restauracion donde `prefix` ('b'/'e'/'a') actua como prefijo de cero."""
    variants: list[tuple[str, str]] = []
    trans = TRANS_19 if mode_19 else TRANS_08

    # 1) prefix + x -> '0' + x (consumiendo prefix)
    out1: list[str] = []
    i = 0
    while i < len(s):
        if s[i] == prefix and i + 1 < len(s):
            out1.append("0" + s[i + 1].translate(trans))
            i += 2
        else:
            out1.append(s[i].translate(trans))
            i += 1
    variants.append((f"pref({prefix}):p+x->0+x", "".join(out1)))

    # 2) prefix + x -> x + '0' (consumiendo prefix)
    out2: list[str] = []
    i = 0
    while i < len(s):
        if s[i] == prefix and i + 1 < len(s):
            out2.append(s[i + 1].translate(trans) + "0")
            i += 2
        else:
            out2.append(s[i].translate(trans))
            i += 1
    variants.append((f"pref({prefix}):p+x->x+0", "".join(out2)))

    # 3) prefix + x -> prefix + '0' + x (insercion pura tras prefijo cuando sigue no-prefijo)
    out3: list[str] = []
    i = 0
    while i < len(s):
        if s[i] == prefix and i + 1 < len(s):
            out3.append(s[i].translate(trans) + "0" + s[i + 1].translate(trans))
            i += 2
        else:
            out3.append(s[i].translate(trans))
            i += 1
    variants.append((f"pref({prefix}):p+x->p0x", "".join(out3)))

    # 4) RLE prefix + x -> '0' * val(x) (al menos 1 cero)
    out4: list[str] = []
    i = 0
    while i < len(s):
        if s[i] == prefix and i + 1 < len(s):
            val_x = int(s[i + 1].translate(trans))
            out4.append("0" * max(1, val_x))
            i += 2
        else:
            out4.append(s[i].translate(trans))
            i += 1
    variants.append((f"rle({prefix}):p+x->0*x", "".join(out4)))
    return variants


def section1_deterministic_rules(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[1] Reglas deterministas estructurales de insercion de ceros en dbbi, clean70 y faed."""
    print("\n" + "=" * 94)
    print("=== [1] REGLAS DETERMINISTAS ESTRUCTURALES DE INSERCION DE '0' (dbbi / clean70 / faed) ===")
    print("=" * 94)

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    agda_cfob = soup["agda"] + soup["cfob"]
    o_agda_cfob = [i for i, ch in enumerate(agda_cfob) if ch == "o"]  # 10 posiciones < 91
    assert len(o_agda_cfob) == 10 and all(p < 91 for p in o_agda_cfob)
    o_agda_cfob_comp = []
    seen_non_o = 0
    for ch in agda_cfob:
        if ch == "o":
            o_agda_cfob_comp.append(seen_non_o)
        else:
            seen_non_o += 1

    c4610_walls = [r * 13 + c for r in range(7) for c in (4, 6, 10)]
    canon_walls = [r * 13 + c for r in range(7) for c in ((4, 6, 10) if r < 5 else (4, 6, 11))]
    b_walls_15 = [i for i in c4610_walls if dbbi[i] == "b"]
    b_walls_17 = [i for i in canon_walls if dbbi[i] == "b"]
    assert len(b_walls_15) == 15 and len(b_walls_17) == 17

    dbbi_col_7x13 = "".join(dbbi[r * 13 + c] for c in range(13) for r in range(7))
    dbbi_rev = dbbi[::-1]

    ranked: list[tuple[float, int, int, int, str, str, bytes]] = []
    rule_count = 0

    def eval_rule(src_name: str, rlabel: str, dig_raw: str, is_primary: bool = False) -> None:
        nonlocal rule_count
        for mname, trans in (("1..9", TRANS_19), ("0..8", TRANS_08)):
            s_dec = dig_raw.translate(trans)
            bs = decode_bigint_ascii(s_dec)
            rule_count += 1
            lbl = f"1:{src_name}:{rlabel}:{mname}"
            ratio, run, lo, n = register_bytes(
                lbl, bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=is_primary, is_primary=is_primary
            )
            ranked.append((ratio, run, lo, len(s_dec), lbl, s_dec, bs))
            if is_primary and mname == "1..9":
                str_cands.add(s_dec)
                primary_cands.add(s_dec)

        # Evaluar tambien Bijective Base-9 -> Base-10 (valor entero base-9 de los digitos sin cero)
        if "0" not in dig_raw:
            return
        # Si hay '0', probar Base-9 estandar sobre la version 0..8 con ceros insertados
        s08_z = dig_raw.translate(TRANS_08)
        bs_b9 = int_to_min_bytes(int(s08_z, 9), "big")
        rule_count += 1
        lbl_b9 = f"1:{src_name}:{rlabel}:b9_08"
        ratio9, run9, lo9, _ = register_bytes(
            lbl_b9, bs_b9, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=is_primary
        )
        ranked.append((ratio9, run9, lo9, len(s08_z), lbl_b9, s08_z, bs_b9))

    # A. Reglas especificas sobre dbbi (91)
    b_pos = [i for i, c in enumerate(dbbi) if c == "b"]
    e_pos = [i for i, c in enumerate(dbbi) if c == "e"]
    a_pos = [i for i, c in enumerate(dbbi) if c == "a"]
    assert len(b_pos) == 25 and len(e_pos) == 18 and len(a_pos) == 3

    special_pos_sets = [
        ("b25", b_pos, True),
        ("e18", e_pos, True),
        ("bwalls15", b_walls_15, True),
        ("bwalls17", b_walls_17, False),
        ("walls21_c4610", c4610_walls, True),
        ("walls21_canon", canon_walls, True),
        ("a3", a_pos, True),
        ("agda_cfob_o10_idx", o_agda_cfob, True),
        ("agda_cfob_o10_comp", o_agda_cfob_comp, True),
        ("agda_o3", [6, 31, 51], True),
    ]
    for tag, plist, isp in special_pos_sets:
        for cnt in (1, 2):
            for aft in (False, True):
                side = "after" if aft else "before"
                cand = _insert_zeros_at_positions(dbbi, plist, count_each=cnt, after=aft)
                eval_rule("dbbi", f"{tag}_{side}_x{cnt}(len={len(cand)})", cand, is_primary=(isp and cnt == 1))

    # Insercion tal que los '0's queden exactamente en las posiciones 0..100 de agda+cfob
    rem_pos = list(dbbi)
    out_101 = []
    o_set_101 = set(o_agda_cfob)
    src_i = 0
    for pos_101 in range(101):
        if pos_101 in o_set_101:
            out_101.append("0")
        else:
            out_101.append(rem_pos[src_i])
            src_i += 1
    assert src_i == 91
    eval_rule("dbbi", "agda_cfob_exact101_slots", "".join(out_101), is_primary=True)

    # Todas las 9 letras en dbbi, clean70, faed + RLE + col_major + rev
    sources = [
        ("dbbi", dbbi),
        ("clean70_canon", clean70_canon),
        ("clean70_c4610", clean70_c4610),
        ("dbbi_col_7x13", dbbi_col_7x13),
        ("dbbi_rev", dbbi_rev),
        ("faed", faed),
    ]
    for sname, sstr in sources:
        for ch in "abcdefghi":
            idx_ch = [i for i, c in enumerate(sstr) if c == ch]
            if not idx_ch:
                continue
            for cnt in (1, 2):
                for aft in (False, True):
                    side = "after" if aft else "before"
                    cand = _insert_zeros_at_positions(sstr, idx_ch, count_each=cnt, after=aft)
                    eval_rule(sname, f"ch_{ch}_{side}_x{cnt}(len={len(cand)})", cand, is_primary=(sname == "dbbi" and ch in "bea" and cnt == 1))
            if ch in ("b", "e", "a"):
                eval_rule(sname, f"rle_run1_{ch}_before", _rle_zero_insert(sstr, ch, after=False))
                eval_rule(sname, f"rle_run1_{ch}_after", _rle_zero_insert(sstr, ch, after=True))

        # Prefijos b, e, a -> '0' / RLE / Bijective Base-9
        for pref in ("b", "e", "a"):
            for m_flag in (True, False):
                mtag = "1..9" if m_flag else "0..8"
                for vname, s_dec in _prefix_zero_variants(sstr, pref, m_flag):
                    bs = decode_bigint_ascii(s_dec)
                    rule_count += 1
                    lbl = f"1:{sname}:{vname}:{mtag}"
                    ratio, run, lo, _ = register_bytes(
                        lbl, bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=(sname in ("dbbi", "clean70_canon"))
                    )
                    ranked.append((ratio, run, lo, len(s_dec), lbl, s_dec, bs))

        # Bijective Base-9 -> Base-10 (valor entero de cadena sin ceros, reinterpretado en decimal)
        if sname in ("dbbi", "clean70_canon", "clean70_c4610", "faed"):
            val_bij = bijective9_to_int([ord(c) - 96 for c in sstr])
            bij_dec = str(val_bij)
            bs_bij = decode_bigint_ascii(bij_dec)
            rule_count += 1
            lbl = f"1:{sname}:bij9->b10->bytes"
            r_b, run_b, lo_b, _ = register_bytes(lbl, bs_bij, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)
            ranked.append((r_b, run_b, lo_b, len(bij_dec), lbl, bij_dec, bs_bij))

    # AGDA+CFOB posiciones en clean70 y faed (periodico mod 92)
    o_c70 = [p for p in o_agda_cfob if p < 70]
    eval_rule("clean70_canon", "agda_cfob_lt70_before", _insert_zeros_at_positions(clean70_canon, o_c70, 1, False), is_primary=True)
    eval_rule("faed", "agda_cfob_prefix10_before", _insert_zeros_at_positions(faed, o_agda_cfob, 1, False), is_primary=True)
    o_faed_mod92 = [i for i in range(len(faed)) if (i % 92) in set(o_agda_cfob)]
    eval_rule("faed", "agda_cfob_mod92_before", _insert_zeros_at_positions(faed, o_faed_mod92, 1, False), is_primary=True)

    ranked.sort(key=lambda t: (t[0], t[2], t[1], t[3]), reverse=True)
    for _, _, _, _, lbl, _, bs in ranked[:120]:
        byte_cands.add(bs)

    print(f"  Total reglas deterministas evaluadas en Seccion [1]: {rule_count}")
    # Resumen especifico de las reglas clave pedidas en dbbi
    key_prefixes = (
        "1:dbbi:b25_before_x1", "1:dbbi:b25_after_x1",
        "1:dbbi:e18_before_x1", "1:dbbi:e18_after_x1",
        "1:dbbi:bwalls15_before_x1", "1:dbbi:walls21_c4610_before_x1",
        "1:dbbi:a3_before_x1", "1:dbbi:agda_cfob_o10_idx_before_x1",
        "1:dbbi:agda_cfob_exact101_slots",
    )
    print("  Resumen reglas canonicas clave sobre dbbi (1..9):")
    for kp in key_prefixes:
        hits_kp = [t for t in ranked if t[4].startswith(kp) and t[4].endswith(":1..9")]
        if hits_kp:
            ratio, run, lo, dlen, lbl, _, bs = hits_kp[0]
            print(f"    {lbl:52s} -> {dlen:3d}d -> {len(bs):2d}B ascii={ratio*100:5.1f}% lo={lo:2d} run={run:2d} {bs[:28]!r}")

    print("  Top 10 global Seccion [1]:")
    for ratio, run, lo, dlen, lbl, _, bs in ranked[:10]:
        print(f"    {ratio*100:5.1f}% lo={lo:2d} run={run:2d} ({dlen:3d}d->{len(bs):3d}B) [{lbl:48s}] -> {bs[:32]!r}")


def _exhaustive_k_zero_insert(
    label: str,
    digs: str,
    k: int,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> dict[str, object]:
    """
    Barrido exhaustivo de insertar k ceros en digs (len L -> L+k) usando la identidad algebraica exacta:
    Para splits 0 <= a_1 <= ... <= a_k <= L:
      val = pref[L] + sum_{j=1..k} pref[a_j] * (10^(L+k+1-j-a_j) - 10^(L+k-j-a_j))
    """
    n = len(digs)
    pow10 = [10**m for m in range(n + k + 2)]
    pref = [0] * (n + 1)
    for i in range(1, n + 1):
        pref[i] = int(digs[:i], 10)
    base_val = pref[n]

    terms = [
        [pref[a] * (pow10[n + k + 1 - j - a] - pow10[n + k - j - a]) for a in range(n + 1)]
        for j in range(1, k + 1)
    ]

    # Verificar equivalencia exacta contra int(str) en puntos limite
    test_tup = tuple([0] * k)
    assert base_val + sum(terms[j][test_tup[j]] for j in range(k)) == int("0" * k + digs, 10)
    test_tup2 = tuple(min(n, j * 13 + 3) for j in range(k))
    s_chk = []
    last = 0
    for a in test_tup2:
        s_chk.append(digs[last:a] + "0")
        last = a
    s_chk.append(digs[last:])
    assert base_val + sum(terms[j][test_tup2[j]] for j in range(k)) == int("".join(s_chk), 10)

    count = 0
    sum_ratio = 0.0
    best_ratio = -1.0
    best_lo = -1
    best_run = -1
    top_items: list[tuple[float, int, int, tuple[int, ...], bytes]] = []

    if k == 1:
        t0 = terms[0]
        for a1 in range(n + 1):
            v = base_val + t0[a1]
            bs = v.to_bytes((v.bit_length() + 7) // 8, "big") if v > 0 else b"\x00"
            pr, lo, blen, run = ascii_stats(bs)
            ratio = pr / max(1, blen)
            count += 1
            sum_ratio += ratio
            if ratio > best_ratio:
                best_ratio = ratio
            if lo > best_lo:
                best_lo = lo
            if run > best_run:
                best_run = run
            top_items.append((ratio, lo, run, (a1,), bs))
    elif k == 2:
        t0, t1 = terms[0], terms[1]
        for a1 in range(n + 1):
            v1 = base_val + t0[a1]
            for a2 in range(a1, n + 1):
                v = v1 + t1[a2]
                bs = v.to_bytes((v.bit_length() + 7) // 8, "big") if v > 0 else b"\x00"
                pr, lo, blen, run = ascii_stats(bs)
                ratio = pr / max(1, blen)
                count += 1
                sum_ratio += ratio
                if ratio > best_ratio or ratio >= 0.52 or lo >= 10 or run >= 6 or len(top_items) < 25:
                    if ratio > best_ratio:
                        best_ratio = ratio
                    top_items.append((ratio, lo, run, (a1, a2), bs))
                if ratio > best_ratio:
                    best_ratio = ratio
                if lo > best_lo:
                    best_lo = lo
                if run > best_run:
                    best_run = run
    elif k == 3:
        t0, t1, t2 = terms[0], terms[1], terms[2]
        for a1 in range(n + 1):
            v1 = base_val + t0[a1]
            for a2 in range(a1, n + 1):
                v2 = v1 + t1[a2]
                for a3 in range(a2, n + 1):
                    v = v2 + t2[a3]
                    bs = v.to_bytes((v.bit_length() + 7) // 8, "big") if v > 0 else b"\x00"
                    pr, lo, blen, run = ascii_stats(bs)
                    ratio = pr / blen
                    count += 1
                    sum_ratio += ratio
                    if ratio > best_ratio:
                        best_ratio = ratio
                        top_items.append((ratio, lo, run, (a1, a2, a3), bs))
                    elif ratio >= 0.60 or lo > best_lo or run > best_run:
                        top_items.append((ratio, lo, run, (a1, a2, a3), bs))
                    if lo > best_lo:
                        best_lo = lo
                    if run > best_run:
                        best_run = run
    else:
        raise ValueError(f"k no soportado en barrido exhaustivo: {k}")

    top_items.sort(key=lambda t: (t[0], t[2], t[1]), reverse=True)
    for ratio, lo, run, splits, bs in top_items[:25]:
        register_bytes(f"2:{label}:k{k}:{splits}", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)

    return {
        "count": count,
        "mean_pr": sum_ratio / max(1, count),
        "max_pr": best_ratio,
        "max_lo": best_lo,
        "max_run": best_run,
        "top": top_items[:5],
    }


def section2_exhaustive_sweep(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[2] Barrido exhaustivo de insercion de 1, 2 y 3 ceros en dbbi (91) y clean70 (70)."""
    print("\n" + "=" * 94)
    print("=== [2] BARRIDO EXHAUSTIVO DE INSERCION DE 1, 2 Y 3 CEROS (91->92,93,94 | 70->71,72,73) ===")
    print("=" * 94)

    targets = [
        ("dbbi(1..9)", soup["dbbi"].translate(TRANS_19)),
        ("dbbi(0..8)", soup["dbbi"].translate(TRANS_08)),
        ("c70canon(1..9)", clean70_canon.translate(TRANS_19)),
        ("c70canon(0..8)", clean70_canon.translate(TRANS_08)),
        ("c70_4610(1..9)", clean70_c4610.translate(TRANS_19)),
        ("c70_4610(0..8)", clean70_c4610.translate(TRANS_08)),
    ]

    for tname, dstr in targets:
        print(f"  [{tname}] (L={len(dstr)}):")
        for k in (1, 2, 3):
            t_k = time.time()
            res = _exhaustive_k_zero_insert(tname, dstr, k, str_cands, byte_cands, primary_cands, secp_hits)
            dt_k = time.time() - t_k
            top_desc = ""
            if res["top"]:
                r0, lo0, run0, sp0, bs0 = res["top"][0]
                top_desc = f"best={sp0} ({r0*100:.1f}%, lo={lo0}, run={run0}, {bs0[:22]!r})"
            print(
                f"    k={k} (N={res['count']:6d}, {dt_k:4.2f}s): max_pr={res['max_pr']*100:5.1f}% "
                f"mean={res['mean_pr']*100:4.1f}% max_lo={res['max_lo']:2d} max_run={res['max_run']:2d} | {top_desc}"
            )


def section3_hensel_zero_insertion(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[3] Arbol Hensel 2-Adico con insercion de ceros (LSB->MSB) para k<=25, c<=2."""
    print("\n" + "=" * 94)
    print("=== [3] BUSQUEDA EN ARBOL HENSEL 2-ADICO CON INSERCION DE CEROS (k<=25, c<=2, LSB->MSB) ===")
    print("=" * 94)

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    dbbi_col_7x13 = "".join(dbbi[r * 13 + c] for c in range(13) for r in range(7))
    dbbi_col_13x7 = "".join(dbbi[r * 7 + c] for c in range(7) for r in range(13))
    dbbi_rev = dbbi[::-1]
    tok63 = tokenize_dbbi(dbbi)
    uniq_toks = list(dict.fromkeys(tok63))
    tok63_sum19 = "".join(str(((sum(ord(c) - 96 for c in t) - 1) % 9) + 1) for t in tok63)
    assert len(tok63_sum19) == 63

    # Fuentes: (nombre, digs, es_largo_faed)
    sources: list[tuple[str, str, bool]] = [
        ("dbbi_19", dbbi.translate(TRANS_19), False),
        ("dbbi_08", dbbi.translate(TRANS_08), False),
        ("c70canon_19", clean70_canon.translate(TRANS_19), False),
        ("c70canon_08", clean70_canon.translate(TRANS_08), False),
        ("c70_4610_19", clean70_c4610.translate(TRANS_19), False),
        ("c70_4610_08", clean70_c4610.translate(TRANS_08), False),
        ("dbbi_col7x13_19", dbbi_col_7x13.translate(TRANS_19), False),
        ("dbbi_col7x13_08", dbbi_col_7x13.translate(TRANS_08), False),
        ("dbbi_col13x7_19", dbbi_col_13x7.translate(TRANS_19), False),
        ("dbbi_rev_19", dbbi_rev.translate(TRANS_19), False),
        ("dbbi_rev_08", dbbi_rev.translate(TRANS_08), False),
        ("tok63_sum19", tok63_sum19, False),
        ("faed_19", faed.translate(TRANS_19), True),
        ("faed_08", faed.translate(TRANS_08), True),
    ]

    alphabets = [
        ("AZ", AZ_SET, 8, 250, 150),
        ("ALNUM", ALNUM_SET, 5, 160, 100),
        ("PRINT", PRINT_SET, 4, 100, 50),
    ]

    all_sols: list[tuple[str, str, int, list[int], bytes]] = []
    deepest_by_alpha: dict[str, list[tuple[int, str, int, bytes]]] = {a[0]: [] for a in alphabets}

    for sname, digs, is_faed in sources:
        for aname, vset, dfs_k, bpk_short, bpk_faed in alphabets:
            t_s = time.time()
            # DFS exacto para k pequeno (solo en longitudes <= 91 para 100% exhaustividad; faed usa beam)
            dfs_info = ""
            if not is_faed:
                rd = hensel_insert_dfs(digs, max_k=dfs_k, max_c=2, valid_set=vset, max_nodes=1_200_000)
                dfs_info = (
                    f"DFS(k<={dfs_k}):n={rd['nodes']}{'*' if rd['aborted'] else ''},"
                    f"lsb={rd['max_lsb']},sol={len(rd['sols'])}"
                )
                for k_sol, zp_sol, bs_sol in rd["sols"]:
                    all_sols.append((sname, aname, k_sol, zp_sol, bs_sol))
                    register_bytes(
                        f"3:dfs_sol:{sname}:{aname}", bs_sol, str_cands, byte_cands, primary_cands, secp_hits,
                        keep_bytes=True, is_primary=True,
                    )
                if rd["best_sample"][3]:
                    register_bytes(
                        f"3:dfs_tail:{sname}:{aname}", rd["best_sample"][3], str_cands, byte_cands, primary_cands, secp_hits,
                        keep_bytes=True,
                    )
                if rd["best_sample"][4]:
                    register_bytes(
                        f"3:dfs_full:{sname}:{aname}", rd["best_sample"][4], str_cands, byte_cands, primary_cands, secp_hits,
                        keep_bytes=True,
                    )
            else:
                dfs_info = "DFS:skip(570d)"

            bpk = bpk_faed if is_faed else bpk_short
            rb = hensel_insert_beam(digs, max_k=25, valid_set=vset, beam_per_k=bpk)
            dt_s = time.time() - t_s
            b_lsb, b_k, _, b_tail, b_full = rb["best_sample"]
            deepest_by_alpha[aname].append((int(b_lsb), sname, int(b_k), bytes(b_tail)))
            for k_sol, zp_sol, bs_sol in rb["sols"]:
                all_sols.append((sname, f"{aname}_beam", k_sol, zp_sol, bs_sol))
                register_bytes(
                    f"3:beam_sol:{sname}:{aname}", bs_sol, str_cands, byte_cands, primary_cands, secp_hits,
                    keep_bytes=True, is_primary=True,
                )
            if b_tail:
                register_bytes(
                    f"3:beam_tail:{sname}:{aname}", b_tail, str_cands, byte_cands, primary_cands, secp_hits,
                    keep_bytes=True,
                )
            if b_full:
                register_bytes(
                    f"3:beam_full:{sname}:{aname}", b_full, str_cands, byte_cands, primary_cands, secp_hits,
                    keep_bytes=True,
                )
            print(
                f"  [{sname:16s} | {aname:5s}] {dfs_info:34s} | "
                f"Beam(k<=25,bpk={bpk:3d}): max_lsb={b_lsb:2d} (k={b_k:2d}) sols={len(rb['sols'])} "
                f"dt={dt_s:4.2f}s tail={b_tail[-20:]!r}"
            )

    print(f"\n  [Resumen Seccion 3] Soluciones completas encontradas: {len(all_sols)}")
    for sname, aname, k_sol, zp_sol, bs_sol in all_sols[:20]:
        print(f"    [SOL] {sname} ({aname}) k={k_sol} zpos={zp_sol} -> {bs_sol!r}")
    for aname in ("AZ", "ALNUM", "PRINT"):
        top_d = sorted(deepest_by_alpha[aname], reverse=True)[:3]
        print(
            f"  Top-3 LSB streak ({aname}): "
            + " ; ".join(f"{sn}: {ml}B (k={kk}, tail={tl[-16:]!r})" for ml, sn, kk, tl in top_d)
        )


def section4_oracle(
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> tuple[int, int, int, int, float]:
    """[4] Evaluacion criptografica en Oraculo AES (gsmg_oracle.py) y SECP256K1."""
    print("\n" + "=" * 94)
    print("=== [4] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) Y SECP256K1 ===")
    print("=" * 94)

    pws: set[bytes] = set()
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 300:
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

    for s in sorted(str_cands):
        if 1 <= len(s) <= 300:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(primary_cands):
        if not s or len(s) > 200:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
        for comb in (
            f"479484{s}ciaobellao",
            f"479484{s}ciaobellao8686",
            f"{LASTWORDS}{s}",
            f"{s}{LASTWORDS}",
        ):
            cb = comb.encode("utf-8", errors="ignore")
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Strings unicos: {len(str_cands)} | Bytes unicos: {len(byte_cands)} | Primary: {len(primary_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)} -> {n_evals} evals AES (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES_Hits={hits} | SECP256K1_Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt_eval


def main() -> None:
    out_path = BASE_DIR / "out_exp591.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        dbbi = soup["dbbi"]
        rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
        clean70_canon, _ = extract_clean70(
            rows, [(4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 11), (4, 6, 11)]
        )
        clean70_c4610, _ = extract_clean70(rows, [(4, 6, 10)] * 7)

        section0_controls(soup)

        str_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        primary_cands: set[str] = set()
        secp_hits: list[tuple[str, str, str]] = []

        section1_deterministic_rules(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
        section2_exhaustive_sweep(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
        section3_hensel_zero_insertion(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
        n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(str_cands, byte_cands, primary_cands, secp_hits)

        print("\n" + "=" * 94)
        print(
            f"EXP 591 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
