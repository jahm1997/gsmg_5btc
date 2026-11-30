"""
EXP 588A: Analisis Determinista de S661 = dbbi (91) + faed (570) tras Remover abba1 (104)
          Continuidad en Frontera 91, Reducciones Dimensionales Exactas (640/658/660),
          Alineamiento Deslizante dbbi <-> faed y Oraculo Criptografico (/strict-compliance).

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - AES controles reales: ct_phase2 (648), ct_phase32 (447, VIC149), ct_phase3 (4090)
      - Sopa 1.075 chars: abba1 -> 'matrixsumlist', abba2 -> 'enter', H1+H2 == ct_salphaseion.txt
      - Ablacion 1 bit en abba1 + calibracion Monte Carlo (200 shuffles de S661, dbbi y faed)
  [1] Continuidad y Tokenizacion en Frontera 91 (S661 = dbbi + faed):
      - Inspeccion del empalme dbbi[-5:] + faed[:5] ('eeabe' + 'faedg')
      - Todos los 36 pares de escapes (c1, c2) + 4-escape unificado (b,e,g,i) y 3-escapes
      - Straddling Checkerboard VIC sobre S661 (36 pares x 1..9 / 0..8) y factorizaciones de tokens
  [2] Reducciones Dimensionales y Estructurales de S661 (SIN BigInt->bytes sobre dbbi):
      - [2.1] S661 - 21 muros (C04,C06,C10 y canonico) -> S640: (64,10), (10,64), (80,8), (8,80), (32,20), (20,32)
              Sumas fila/col (matrixsumlist), 80 bytes de bits paridad/primos vs salph_ct/p32_ct, y diferencias
      - [2.2] S661 - 3 'a's de dbbi [16,44,88] (1-idx [17,45,89]) -> S658 = 14 x 47 (cruce GENESIS_14X14)
      - [2.3] S661 - 1 char -> S660 (66x10, 60x11, 12x55, 15x44, 20x33, 22x30) + barrido IC periodos 2..80
      - [2.4] Autocorrelacion / IC y alineamiento deslizante de dbbi (91) sobre faed (570) y S661
  [3] Oraculo Criptografico (gsmg_oracle.py, ~2.000 candidatos) + SECP256K1.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (
    GENESIS_14X14,
    extract_clean70,
)
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import (
    VIC149,
    VIC_ALPHA_28,
    VIC_TABLE_32,
    build_vic_table_for_straddles,
    decode_vic_digits,
    load_ct,
    load_quadgrams,
    score_qg,
)

ALPHA_9 = "abcdefghi"
PRIME_CHARS = frozenset("bceg")
TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")
PRINT_SET = frozenset(range(32, 127))
B64_SET = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")


class TeeLogger:
    """Duplica la salida estandar a un archivo UTF-8 sin alterar consola."""

    def __init__(self, out_path: Path):
        self.terminal = sys.stdout
        self.log = out_path.open("w", encoding="utf-8")

    def write(self, message: str) -> None:
        self.terminal.write(message)
        self.log.write(message)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def decode_abba(s: str) -> bytes:
    """Decodifica flujo binario 'a'=0, 'b'=1 en bloques de 8 bits."""
    bits = s.replace("a", "0").replace("b", "1")
    return bytes(int(bits[j : j + 8], 2) for j in range(0, len(bits), 8))


def decode_bigint_decimal(dec_str: str) -> bytes:
    """Decodificador decimal BigInt -> Hex -> bytes (solo para sumas / AGDA / CFOB)."""
    clean = dec_str.lstrip("0")
    if not clean:
        return b"\x00"
    hx = hex(int(clean, 10))[2:]
    return bytes.fromhex(("0" + hx) if len(hx) % 2 else hx)


def ascii_metrics(bs: bytes) -> tuple[float, int, int, int]:
    """Retorna (ratio_imprimible, pr_count, az_count, max_racha)."""
    if not bs:
        return 0.0, 0, 0, 0
    pr = sum(32 <= b <= 126 for b in bs)
    az = sum((97 <= b <= 122) or (65 <= b <= 90) for b in bs)
    run = gsmg_oracle.racha_imprimible(bs)
    return pr / len(bs), pr, az, run


def index_of_coincidence(s: str) -> float:
    """Calcula el Indice de Coincidencia de Friedman."""
    n = len(s)
    if n < 2:
        return 0.0
    cnt = Counter(s)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def periodic_mean_ic(s: str, period: int) -> float:
    """Calcula el IC medio por columnas para un periodo dado."""
    if period <= 0 or period >= len(s):
        return 0.0
    cols = [s[c::period] for c in range(period)]
    valid = [index_of_coincidence(col) for col in cols if len(col) >= 2]
    return sum(valid) / len(valid) if valid else 0.0


def lag_match_ic(s: str, lag: int) -> float:
    """Fraccion de coincidencias s[i] == s[i + lag]."""
    n = len(s)
    if lag <= 0 or lag >= n:
        return 0.0
    matches = sum(s[i] == s[i + lag] for i in range(n - lag))
    return matches / (n - lag)


def tokenize_escapes(s: str, escapes: frozenset[str] | set[str]) -> list[str]:
    """Tokenizacion greedy izquierda-a-derecha bajo conjunto de caracteres escape."""
    toks: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] in escapes and i + 1 < n:
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def bits_to_bytes(bits: list[int] | np.ndarray, msb_first: bool = True) -> bytes:
    """Empaqueta una secuencia de bits (multiplo de 8) en bytes."""
    n = len(bits) - (len(bits) % 8)
    out = bytearray(n // 8)
    for j in range(0, n, 8):
        val = 0
        if msb_first:
            for k in range(8):
                val = (val << 1) | int(bits[j + k])
        else:
            for k in range(8):
                val |= int(bits[j + k]) << k
        out[j // 8] = val
    return bytes(out)


def check_secp_windows(bs: bytes, label: str, secp_hits: list[tuple[str, int, str]]) -> None:
    """Verifica todas las ventanas de 32 bytes contra las claves privadas premio."""
    if len(bs) < 32:
        return
    for off in range(len(bs) - 31):
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            secp_hits.append((label, off, wallet or "?"))


def register_bytes(
    bs: bytes,
    label: str,
    byte_pool: dict[bytes, str],
    str_pool: set[str],
    notable_bytes: list[tuple[float, int, float, str, bytes]],
    secp_hits: list[tuple[str, int, str]],
    keep_raw: bool = False,
) -> None:
    """Registra bytes deterministas, revisa SECP256K1, ASCII, Base64 y baja entropia."""
    if not bs:
        return
    check_secp_windows(bs, label, secp_hits)
    ratio, pr, az, run = ascii_metrics(bs)
    ent = gsmg_oracle.entropia_shannon(bs) if len(bs) >= 16 else 8.0
    low_ent_thresh = min(6.6, math.log2(len(bs)) - 0.85) if len(bs) >= 16 else -1.0
    if keep_raw:
        byte_pool.setdefault(bs, label)
    if (ratio >= 0.85 and len(bs) >= 8) or run >= 10 or bs.startswith(b"Salted__") or (len(bs) >= 32 and ent < low_ent_thresh):
        byte_pool.setdefault(bs, label)
        notable_bytes.append((ratio, run, ent, label, bs))
        if pr == len(bs):
            s_asc = bs.decode("ascii")
            str_pool.add(s_asc)
            if len(s_asc) >= 16 and len(s_asc) % 4 == 0 and all(c in B64_SET for c in bs):
                try:
                    dec = base64.b64decode(s_asc, validate=True)
                    if dec.startswith(b"Salted__") or ascii_metrics(dec)[0] >= 0.85:
                        byte_pool.setdefault(dec, f"{label}:b64")
                        notable_bytes.append((1.0, len(dec), gsmg_oracle.entropia_shannon(dec), f"{label}:b64", dec))
                except Exception:
                    pass


def char_array(s: str, mode: str) -> np.ndarray:
    """Convierte cadena a..i a vector entero determinista."""
    if mode == "d19":
        return np.array([ord(c) - 96 for c in s], dtype=np.int64)
    if mode == "d08":
        return np.array([ord(c) - 97 for c in s], dtype=np.int64)
    if mode == "par":
        return np.array([(ord(c) - 96) % 2 for c in s], dtype=np.int64)
    if mode == "prime":
        return np.array([1 if c in PRIME_CHARS else 0 for c in s], dtype=np.int64)
    raise ValueError(f"Modo invalido: {mode}")


def pearson_r(a: np.ndarray, b: np.ndarray) -> float:
    """Correlacion de Pearson segura ante varianza cero."""
    if len(a) != len(b) or len(a) < 2:
        return 0.0
    da = a.astype(np.float64) - float(np.mean(a))
    db = b.astype(np.float64) - float(np.mean(b))
    den = float(np.sqrt(np.sum(da * da) * np.sum(db * db)))
    return float(np.sum(da * db) / den) if den > 1e-12 else 0.0


def longest_common_substring(a: str, b: str) -> tuple[int, str, int, int]:
    """Encuentra el substring comun contiguo mas largo entre a y b."""
    m, n = len(a), len(b)
    dp = [0] * (n + 1)
    best_len, best_i, best_j = 0, 0, 0
    for i in range(1, m + 1):
        new_dp = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                val = dp[j - 1] + 1
                new_dp[j] = val
                if val > best_len:
                    best_len, best_i, best_j = val, i - val, j - val
        dp = new_dp
    return best_len, a[best_i : best_i + best_len], best_i, best_j


def section0_controls(qg: dict[str, float], floor: float) -> tuple[dict[str, str], dict[str, float]]:
    """[0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)."""
    print("=" * 92)
    print("=== [0] CONTROLES POSITIVOS Y ABLACIONES (/strict-compliance) ===")
    print("=" * 92)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 is not None and res_p2.get("racha") == 648
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 is not None and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    pw_p3 = b"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), pw_p3, md="sha256")
    assert res_p3 is not None and res_p3.get("racha") == 4090
    print(f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']} | ct_phase3 racha={res_p3['racha']}")

    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    assert len(raw_soup) == 1075
    p0, agda, cfob, p3, p4 = raw_soup.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
    s661 = dbbi + faed
    assert len(dbbi) == 91 and len(abba1) == 104 and len(faed) == 570 and len(s661) == 661
    assert set(s661) == set(ALPHA_9)
    assert decode_abba(abba1) == b"matrixsumlist"
    assert decode_abba(p4[:40]) == b"enter"
    assert decode_bigint_decimal(agda.translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_decimal(cfob.translate(TRANS_19)) == b"thispassword"
    h1_64, h2_64 = p3[35:] + "z", p4[40:104]
    assert base64.b64decode(h1_64 + h2_64) == load_ct("ct_salphaseion.txt")
    print(
        f"  [CTRL 2 PASS] Sopa 1075B -> dbbi(91) + abba1(104->'matrixsumlist') + faed(570) -> S661(661, a..i sin 'o') | "
        f"H1(64)+abba2(40->'enter')+H2(64) == ct_salphaseion(96B)"
    )

    # Ablacion 1: mutar 1 bit en abba1 rompe 'matrixsumlist'
    mut_abba1 = ("b" if abba1[0] == "a" else "a") + abba1[1:]
    mut_bytes = decode_abba(mut_abba1)
    assert mut_bytes != b"matrixsumlist"

    # Ablacion 2: baseline Monte Carlo (200 shuffles) sobre S661 y (dbbi, faed)
    rng = random.Random(588)
    mc_tok_be, mc_tok_gi, mc_tok_4 = [], [], []
    mc_ic13, mc_ic10, mc_ic8, mc_ic14 = [], [], [], []
    mc_lcs, mc_match, mc_cdiff = [], [], []
    d_list, f_list, s_list = list(dbbi), list(faed), list(s661)
    for _ in range(200):
        rng.shuffle(s_list)
        ss = "".join(s_list)
        mc_tok_be.append(len(tokenize_escapes(ss, {"b", "e"})))
        mc_tok_gi.append(len(tokenize_escapes(ss, {"g", "i"})))
        mc_tok_4.append(len(tokenize_escapes(ss, {"b", "e", "g", "i"})))
        mc_ic13.append(periodic_mean_ic(ss, 13))
        mc_ic10.append(periodic_mean_ic(ss, 10))
        mc_ic8.append(periodic_mean_ic(ss, 8))
        mc_ic14.append(periodic_mean_ic(ss, 14))

        rng.shuffle(d_list)
        rng.shuffle(f_list)
        ds, fs = "".join(d_list), "".join(f_list)
        d9 = [ord(c) - 97 for c in ds]
        f9 = [ord(c) - 97 for c in fs]
        best_m, best_cd = 0, 0
        for off in range(len(fs) - len(ds) + 1):
            m_cnt = sum(d9[k] == f9[off + k] for k in range(91))
            if m_cnt > best_m:
                best_m = m_cnt
            cur_d, prev_d = 0, -1
            for k in range(91):
                dv = (f9[off + k] - d9[k]) % 9
                cur_d = cur_d + 1 if dv == prev_d else 1
                prev_d = dv
                if cur_d > best_cd:
                    best_cd = cur_d
        mc_match.append(best_m)
        mc_cdiff.append(best_cd)
        mc_lcs.append(longest_common_substring(ds, fs)[0])

    def mean_std(xs: list[float] | list[int]) -> tuple[float, float]:
        mu = sum(xs) / len(xs)
        sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))
        return mu, sd

    ic13_m, ic13_s = mean_std(mc_ic13)
    m_m, m_s = mean_std(mc_match)
    cd_m, cd_s = mean_std(mc_cdiff)
    lcs_m, lcs_s = mean_std(mc_lcs)
    print(
        f"  [ABL 1 PASS] Mutacion abba1[0] rompe 'matrixsumlist'->{mut_bytes!r} | MC 200x S661: "
        f"IC13={ic13_m:.4f}+/-{ic13_s:.4f}, max_match={m_m:.2f}+/-{m_s:.2f} (max={max(mc_match)}), "
        f"max_LCS={lcs_m:.2f} (max={max(mc_lcs)}), max_cdiff9={cd_m:.2f} (max={max(mc_cdiff)})"
    )

    soup = {
        "raw": raw_soup, "p0": p0, "dbbi": dbbi, "abba1": abba1, "faed": faed, "s661": s661,
        "agda": agda, "cfob": cfob, "p3": p3, "p4": p4, "abba2": p4[:40], "h1": h1_64, "h2": h2_64,
    }
    mc_stats = {
        "ic13_mean": ic13_m, "ic13_std": ic13_s,
        "ic10_mean": mean_std(mc_ic10)[0], "ic10_std": mean_std(mc_ic10)[1],
        "ic8_mean": mean_std(mc_ic8)[0], "ic8_std": mean_std(mc_ic8)[1],
        "ic14_mean": mean_std(mc_ic14)[0], "ic14_std": mean_std(mc_ic14)[1],
        "match_mean": m_m, "match_std": m_s, "match_max": float(max(mc_match)),
        "cdiff_mean": cd_m, "cdiff_std": cd_s, "cdiff_max": float(max(mc_cdiff)),
        "lcs_mean": lcs_m, "lcs_std": lcs_s, "lcs_max": float(max(mc_lcs)),
    }
    return soup, mc_stats


def section1_boundary_and_tokenization(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    str_pool: set[str],
    primary_pool: set[str],
) -> None:
    """[1] Continuidad y Tokenizacion en Frontera 91 (S661 = dbbi + faed)."""
    print("\n" + "=" * 92)
    print("=== [1] CONTINUIDAD EN FRONTERA 91 Y TOKENIZACION DE S661 (dbbi + faed) ===")
    print("=" * 92)

    dbbi, faed, s661 = soup["dbbi"], soup["faed"], soup["s661"]
    print(f"  Empalme S661[86:96] = dbbi[-5:] ('{dbbi[-5:]}') + faed[:5] ('{faed[:5]}') = '{s661[86:96]}'")
    print(f"  Observacion critica en indice 90..91: dbbi[90]='{dbbi[-1]}', faed[0]='{faed[0]}' -> par de frontera '{dbbi[-1]}{faed[0]}'")
    print(f"  Frecuencias S661 (N={len(s661)}): " + ", ".join(f"{c}:{s661.count(c)}" for c in ALPHA_9))

    rows_36: list[tuple[int, int, int, int, int, str, str, str]] = []
    for c1, c2 in itertools.combinations(ALPHA_9, 2):
        esc = frozenset((c1, c2))
        t_d = tokenize_escapes(dbbi, esc)
        t_f = tokenize_escapes(faed, esc)
        t_s = tokenize_escapes(s661, esc)
        delta = len(t_d) + len(t_f) - len(t_s)
        seam_note = f"{t_d[-1]}|{t_f[0]}"
        rows_36.append((len(t_s), len(t_d), len(t_f), delta, len(set(t_s)), f"({c1},{c2})", seam_note, t_s[len(t_d) - 1]))

    print("\n  [1.1] Pares clave entre las 36 combinaciones (c1, c2) de escapes sobre S661:")
    key_pairs = {"(b,e)", "(g,i)", "(e,g)", "(b,g)", "(b,i)", "(e,i)", "(f,g)", "(d,g)"}
    for n_s, n_d, n_f, delta, n_u, pair, seam_note, tok_cross in rows_36:
        divs = [d for d in (7, 10, 11, 13, 14, 16, 20, 25, 26, 30, 32, 50) if n_s % d == 0]
        if pair in key_pairs or delta != 0 or divs:
            div_str = ",".join(map(str, divs)) if divs else "-"
            if pair in key_pairs or n_s in (498, 499, 500) or (delta > 0 and divs):
                print(
                    f"    {pair}: dbbi={n_d:2d} + faed={n_f:3d} -> S661={n_s:3d} (delta={delta:+d}, uniq={n_u:2d}, "
                    f"cruce={seam_note}->{tok_cross!r}, divs=[{div_str}])"
                )

    td_be = tokenize_escapes(dbbi, {"b", "e"})
    tf_gi = tokenize_escapes(faed, {"g", "i"})
    print(
        f"    Hibrido dbbi(b,e) + faed(g,i): {len(td_be)} + {len(tf_gi)} = {len(td_be) + len(tf_gi)} tokens "
        f"(sin cruce en frontera 90..91 porque dbbi termina en 'be', dejando 'f' de faed libre)."
    )

    # Detalle explicito (b,e), (g,i) y 4-escape (b,e,g,i)
    for esc_name, esc_set in [
        ("2-esc(b,e)", {"b", "e"}),
        ("2-esc(g,i)", {"g", "i"}),
        ("3-esc(b,e,g)", {"b", "e", "g"}),
        ("3-esc(b,e,i)", {"b", "e", "i"}),
        ("3-esc(e,g,i)", {"e", "g", "i"}),
        ("4-esc(b,e,g,i)", {"b", "e", "g", "i"}),
    ]:
        td = tokenize_escapes(dbbi, esc_set)
        tf = tokenize_escapes(faed, esc_set)
        ts = tokenize_escapes(s661, esc_set)
        delta = len(td) + len(tf) - len(ts)
        cnt_ts = Counter(ts)
        top6 = cnt_ts.most_common(6)
        ic_tok = sum(v * (v - 1) for v in cnt_ts.values()) / (len(ts) * (len(ts) - 1))
        print(
            f"    {esc_name:16s}: dbbi={len(td):2d}, faed={len(tf):3d}, S661={len(ts):3d} (delta={delta:+d}, uniq={len(cnt_ts):2d}) "
            f"| dbbi_end={td[-2:]} + faed_ini={tf[:2]} | top={top6}"
        )
        best_p, best_pic = 0, 0.0
        for p in range(2, 45):
            cols = [ts[c::p] for c in range(p)]
            vals = []
            for col in cols:
                if len(col) >= 2:
                    cnt = Counter(col)
                    vals.append(sum(v * (v - 1) for v in cnt.values()) / (len(col) * (len(col) - 1)))
            if vals:
                mp = sum(vals) / len(vals)
                if mp > best_pic:
                    best_pic, best_p = mp, p
        print(f"      -> Top IC periodico sobre flujo de tokens {esc_name}: p={best_p:2d} (IC={best_pic:.4f}, global_tokIC={ic_tok:.4f})")
        str_pool.add("".join(ts))
        str_pool.add("-".join(ts))
        primary_pool.add("-".join(ts))

    # [1.2] Straddling Checkerboard VIC exacto (36 pares x 1..9 / 0..8) sobre S661
    print("\n  [1.2] Straddling Checkerboard VIC (FUBCDORA.LETHINGKYMVPS.JQZXW) sobre S661 y S661_rev:")
    s661_19 = s661.translate(TRANS_19)
    s661_08 = s661.translate(TRANS_08)
    vic_res: list[tuple[float, str, str]] = []
    for sname, digs in [("S661_19", s661_19), ("S661_08", s661_08), ("S661_19_rev", s661_19[::-1])]:
        for s1, s2 in itertools.combinations("123456789", 2):
            for zfree in (True, False):
                if not zfree and s1 == "1" and s2 == "4":
                    tbl = VIC_TABLE_32
                    tag = "vic32(1,4)"
                else:
                    tbl = build_vic_table_for_straddles(s1, s2, VIC_ALPHA_28, zero_free=zfree)
                    tag = f"vic{'9' if zfree else '10'}({s1},{s2})"
                dec = decode_vic_digits(digs, tbl, (s1, s2))
                qval = score_qg(dec, qg, floor)
                vic_res.append((qval, f"{sname}:{tag}", dec))
                if (s1, s2) in (("1", "4"), ("2", "5"), ("7", "9")) or qval > -6.5:
                    str_pool.add(dec.lower())
                    str_pool.add(dec.replace(".", "").lower())

    vic_res.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec in vic_res[:15]:
        str_pool.add(dec.lower())
        primary_pool.add(dec.lower())
    print(f"    Evaluadas {len(vic_res)} decodificaciones VIC en S661 | Top 6 Quadgrams:")
    for qval, lbl, dec in vic_res[:6]:
        print(f"      QG={qval:7.3f} [{lbl:26s}] -> {dec[:66]!r}")


def section2_dimensional_and_sliding(
    soup: dict[str, str],
    mc_stats: dict[str, float],
    qg: dict[str, float],
    floor: float,
    str_pool: set[str],
    byte_pool: dict[bytes, str],
    primary_pool: set[str],
    notable_bytes: list[tuple[float, int, float, str, bytes]],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[2] Reducciones Dimensionales (S640, S658, S660) y Alineamiento Deslizante dbbi <-> faed."""
    print("\n" + "=" * 92)
    print("=== [2] REDUCCIONES DIMENSIONALES (640 / 658 / 660) Y ALINEAMIENTO dbbi <-> faed ===")
    print("=" * 92)

    dbbi, faed, s661 = soup["dbbi"], soup["faed"], soup["s661"]
    salph_raw = load_ct("ct_salphaseion.txt")
    salph_ct = salph_raw[16:]
    p32_raw = load_ct("ct_p32_trailing.txt")
    p32_ct = p32_raw[16:]
    abba1_bits = [0 if c == "a" else 1 for c in soup["abba1"]]
    abba2_bits = [0 if c == "a" else 1 for c in soup["abba2"]]
    assert len(salph_ct) == 80 and len(p32_ct) == 80

    # --- [2.1] S661 - 21 muros (C04,C06,C10 y canonico) -> S640 ---
    print("\n  [2.1] Reduccion S661 - 21 muros = S640 (640 = 64x10 = 80x8 = 32x20 = 16x40):")
    clean70_c4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))
    rows_7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    w_canon = [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)]
    clean70_canon, _ = extract_clean70(rows_7, w_canon)
    s640_c4610 = clean70_c4610 + faed
    s640_canon = clean70_canon + faed
    assert len(s640_c4610) == 640 and len(s640_canon) == 640

    for vname, s640 in [("S640_c4610", s640_c4610), ("S640_canon", s640_canon)]:
        str_pool.add(s640)
        primary_pool.add(s640)
        t_be = tokenize_escapes(s640, {"b", "e"})
        t_gi = tokenize_escapes(s640, {"g", "i"})
        t_4 = tokenize_escapes(s640, {"b", "e", "g", "i"})
        print(f"    {vname}: len=640 | tok(b,e)={len(t_be)} | tok(g,i)={len(t_gi)} | tok(b,e,g,i)={len(t_4)}")

    shapes_640 = [(64, 10), (10, 64), (80, 8), (8, 80), (32, 20), (20, 32), (16, 40), (40, 16)]
    sum_qg_top: list[tuple[float, str, str]] = []
    bit80_top: list[tuple[float, int, float, str, bytes]] = []
    diff_qg_top: list[tuple[float, str, str]] = []

    for vname, s640 in [("S640_c4610", s640_c4610), ("S640_canon", s640_canon)]:
        vecs = {m: char_array(s640, m) for m in ("d19", "d08", "par", "prime")}
        for mname, vec in vecs.items():
            for R, C in shapes_640:
                mat = vec.reshape((R, C))
                rsums = mat.sum(axis=1).tolist()
                csums = mat.sum(axis=0).tolist()
                for axis_lbl, arr in [("rsum", rsums), ("csum", csums)]:
                    # 1) Sumas mod 26 / mod 10 / mod 9+1 / bytes directo / matrixsumlist dec->BigInt->bytes
                    s_m26 = "".join(chr(97 + (x % 26)) for x in arr)
                    s_m26_1 = "".join(chr(97 + ((x - 1) % 26)) for x in arr)
                    s_dec = "".join(str(abs(x)) for x in arr)
                    str_pool.update([s_m26, s_m26_1, s_dec])
                    if len(arr) in (10, 20, 32, 40, 64, 80):
                        sum_qg_top.append((score_qg(s_m26, qg, floor), f"{vname}:{R}x{C}:{mname}:{axis_lbl}:m26", s_m26))
                        sum_qg_top.append((score_qg(s_m26_1, qg, floor), f"{vname}:{R}x{C}:{mname}:{axis_lbl}:m26_1", s_m26_1))
                    b_dir = bytes(x % 256 for x in arr)
                    register_bytes(b_dir, f"{vname}:{R}x{C}:{mname}:{axis_lbl}:dirB", byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=(len(b_dir) in (16, 32, 64, 80)))
                    b_big = decode_bigint_decimal(s_dec)
                    register_bytes(b_big, f"{vname}:{R}x{C}:{mname}:{axis_lbl}:mslBig", byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=(len(b_big) <= 80))

                # 2) Diferencias entre filas / columnas / mitades
                if mname in ("d19", "d08"):
                    d_col = (mat[:, 1:] - mat[:, :-1]).ravel()
                    d_row = (mat[1:, :] - mat[:-1, :]).ravel()
                    d_half = (mat[: R // 2, :] - mat[R // 2 :, :]).ravel()
                    for dlbl, darr in [("dcol", d_col), ("drow", d_row), ("dhalf", d_half)]:
                        if len(darr) >= 16:
                            txt_a = "".join(chr(97 + (int(x) % 26)) for x in darr)
                            diff_qg_top.append((score_qg(txt_a, qg, floor), f"{vname}:{R}x{C}:{mname}:{dlbl}:m26", txt_a))
                            if score_qg(txt_a, qg, floor) > -6.0:
                                str_pool.add(txt_a)

                # 3) Flujo binario de 640 bits -> 80 bytes (paridad / primos)
                if mname in ("par", "prime") and (R, C) in ((64, 10), (10, 64), (80, 8), (8, 80), (32, 20), (20, 32)):
                    for ord_lbl, seq_bits in [("row", mat.ravel().tolist()), ("col", mat.T.ravel().tolist())]:
                        for inv_lbl, b_seq in [("pos", seq_bits), ("inv", [1 - b for b in seq_bits])]:
                            for msb_lbl, msb in [("msb", True), ("lsb", False)]:
                                bs80 = bits_to_bytes(b_seq, msb_first=msb)
                                tag = f"{vname}:{R}x{C}:{mname}:{ord_lbl}:{inv_lbl}:{msb_lbl}"
                                register_bytes(bs80, tag, byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=True)
                                r0, _, _, run0 = ascii_metrics(bs80)
                                bit80_top.append((r0, run0, gsmg_oracle.entropia_shannon(bs80), tag, bs80))

                                # XOR / Sub / Add contra ct_salphaseion[16:] (80B) y ct_p32_trailing[16:] (80B)
                                for ct_lbl, ct80 in [("salph80", salph_ct), ("p32t80", p32_ct)]:
                                    x_bs = bytes(a ^ b for a, b in zip(bs80, ct80))
                                    s_bs = bytes((a - b) % 256 for a, b in zip(ct80, bs80))
                                    for op_lbl, res_b in [("xor", x_bs), ("sub", s_bs)]:
                                        rx, _, _, runx = ascii_metrics(res_b)
                                        entx = gsmg_oracle.entropia_shannon(res_b)
                                        bit80_top.append((rx, runx, entx, f"{tag}^{ct_lbl}:{op_lbl}", res_b))
                                        register_bytes(res_b, f"{tag}^{ct_lbl}:{op_lbl}", byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=(rx >= 0.70 or entx < 5.8))

                    # Tambien paridad por fila de 80x8 / 64x10 / 32x20 -> bytes compactos (10B, 8B, 4B)
                    row_par = [int(x % 2) for x in mat.sum(axis=1)]
                    col_par = [int(x % 2) for x in mat.sum(axis=0)]
                    for p_lbl, p_bits in [("rpar", row_par), ("cpar", col_par)]:
                        if len(p_bits) >= 8:
                            bp = bits_to_bytes(p_bits, msb_first=True)
                            register_bytes(bp, f"{vname}:{R}x{C}:{mname}:{p_lbl}", byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=True)

    sum_qg_top.sort(key=lambda t: t[0], reverse=True)
    diff_qg_top.sort(key=lambda t: t[0], reverse=True)
    bit80_top.sort(key=lambda t: (t[0], t[1], -t[2]), reverse=True)
    for _, _, txt in sum_qg_top[:10] + diff_qg_top[:10]:
        primary_pool.add(txt)
    print("    Top 4 Sumas (matrixsumlist mod 26) en S640:")
    for qval, lbl, txt in sum_qg_top[:4]:
        print(f"      QG={qval:7.3f} [{lbl:36s}] -> {txt[:56]!r}")
    print("    Top 4 Diferencias en S640:")
    for qval, lbl, txt in diff_qg_top[:4]:
        print(f"      QG={qval:7.3f} [{lbl:36s}] -> {txt[:56]!r}")
    print("    Top 5 Flujos Binarios 80-bytes (640 bits -> 80B & XOR vs 80B CT):")
    for r0, run0, ent0, lbl, bs in bit80_top[:5]:
        print(f"      {r0*100:5.1f}% run={run0:2d} ent={ent0:.3f} [{lbl:44s}] -> {bs[:32]!r}")
    bit80_lowent = sorted(bit80_top, key=lambda t: t[2])
    print("    Top 3 Menor Entropia Shannon en 80-bytes:")
    for r0, run0, ent0, lbl, bs in bit80_lowent[:3]:
        print(f"      ent={ent0:.3f} ascii={r0*100:5.1f}% run={run0:2d} [{lbl:44s}] -> {bs[:32]!r}")

    # --- [2.2] S661 - 3 'a's de dbbi -> S658 = 14 x 47 ---
    print("\n  [2.2] Reduccion S661 - 3 'a's de dbbi = S658 (14 x 47 = 658, espejo 14 filas Genesis):")
    a_idx_dbbi = [i for i, ch in enumerate(dbbi) if ch == "a"]
    a_idx_s661 = [i for i, ch in enumerate(s661) if ch == "a"]
    print(f"    Indices 'a' en dbbi (0-idx): {a_idx_dbbi} (1-idx: {[i+1 for i in a_idx_dbbi]}) | total 'a' en S661: {len(a_idx_s661)}")

    s658_variants = [
        ("S658_drop_dbbi3a", "".join(ch for i, ch in enumerate(s661) if i not in set(a_idx_dbbi))),
        ("S658_drop_first3", s661[3:]),
        ("S658_drop_last3", s661[:-3]),
        ("S658_drop_seam3", s661[:89] + s661[92:]),
    ]
    g14 = np.array(GENESIS_14X14, dtype=np.int64)
    g_rsum = g14.sum(axis=1)
    g_csum = g14.sum(axis=0)
    for sname, s658 in s658_variants:
        assert len(s658) == 658
        str_pool.add(s658)
        primary_pool.add(s658)
        best_corr = (0.0, "")
        for mname in ("d19", "d08", "par", "prime"):
            v = char_array(s658, mname)
            for R, C in ((14, 47), (47, 14)):
                mat = v.reshape((R, C))
                rs14 = mat.sum(axis=1) if R == 14 else mat.sum(axis=0)
                for g_lbl, g_vec in [("G_rsum", g_rsum), ("G_csum", g_csum)]:
                    r_val = pearson_r(rs14, g_vec)
                    if abs(r_val) > abs(best_corr[0]):
                        best_corr = (r_val, f"{R}x{C}:{mname} vs {g_lbl}")
                if R == 14 and mname in ("d19", "par", "prime"):
                    s14_m26 = "".join(chr(97 + (int(x) % 26)) for x in rs14)
                    s14_dec = "".join(str(int(x)) for x in rs14)
                    str_pool.update([s14_m26, s14_dec])
                    b14 = decode_bigint_decimal(s14_dec)
                    register_bytes(b14, f"{sname}:{mname}:14rsum_Big", byte_pool, str_pool, notable_bytes, secp_hits, keep_raw=True)
        ic14 = periodic_mean_ic(s658, 14)
        ic47 = periodic_mean_ic(s658, 47)
        t_be = tokenize_escapes(s658, {"b", "e"})
        print(
            f"    {sname:18s}: tok(b,e)={len(t_be):3d} | IC14={ic14:.4f} IC47={ic47:.4f} | "
            f"max |r| vs Genesis14={best_corr[0]:+.4f} ({best_corr[1]})"
        )

    # --- [2.3] S661 - 1 char -> S660 y barrido IC periodos 2..80 ---
    print("\n  [2.3] Reduccion S661 - 1 char = S660 (66x10, 60x11, 12x55, 15x44, 20x33, 22x30) + Barrido IC:")
    divisors_660 = [10, 11, 12, 15, 20, 22, 30, 33, 44, 55, 60, 66]
    s660_canon = [
        ("S660_drop0(d)", s661[1:]),
        ("S660_drop90(e_seam)", s661[:90] + s661[91:]),
        ("S660_drop91(f_seam)", s661[:91] + s661[92:]),
        ("S660_dropLast(c)", s661[:-1]),
    ]
    for lbl, s660 in s660_canon:
        assert len(s660) == 660
        str_pool.add(s660)
        primary_pool.add(s660)
        p_ics = [(periodic_mean_ic(s660, p), p) for p in divisors_660]
        p_ics.sort(reverse=True)
        top3 = ", ".join(f"p={p}:{v:.4f}" for v, p in p_ics[:3])
        print(f"    {lbl:20s}: tok(b,e)={len(tokenize_escapes(s660, {'b','e'})):3d} | top_IC=[{top3}]")
        for R in (66, 60, 12, 15, 20, 22, 30, 33, 44, 55, 10, 11):
            C = 660 // R
            for mname in ("d19", "par", "prime"):
                mat = char_array(s660, mname).reshape((R, C))
                rs_str = "".join(chr(97 + (int(x) % 26)) for x in mat.sum(axis=1))
                str_pool.add(rs_str)

    # Barrido rapido sobre las 661 deleciones de 1 char para los divisores de 660
    best_del_ic = (0.0, -1, "", 0)
    for drop_i in range(661):
        cand660 = s661[:drop_i] + s661[drop_i + 1 :]
        for p in divisors_660:
            v = periodic_mean_ic(cand660, p)
            if v > best_del_ic[0]:
                best_del_ic = (v, drop_i, s661[drop_i], p)
    print(
        f"    Barrido exhaustivo 661 deleciones x 12 divisores 660: max IC={best_del_ic[0]:.4f} "
        f"al eliminar idx={best_del_ic[1]} ('{best_del_ic[2]}') en periodo p={best_del_ic[3]}"
    )

    # Barrido de periodo IC (p=2..80) en S661, faed y S640
    for s_lbl, s_val in [("S661", s661), ("faed", faed), ("S640_c4610", s640_c4610)]:
        ics = [(periodic_mean_ic(s_val, p), p) for p in range(2, 81)]
        ics.sort(reverse=True)
        top_str = ", ".join(f"p={p:2d}:{v:.4f}" for v, p in ics[:5])
        print(f"    Top 5 IC periodico (p=2..80) en {s_lbl:10s}: [{top_str}]")

    # --- [2.4] Autocorrelacion y Alineamiento Deslizante dbbi (91) <-> faed (570) / S661 ---
    print("\n  [2.4] Autocorrelacion y Alineamiento Deslizante dbbi (91) <-> faed (570) / S661:")
    lags_s661 = [(lag_match_ic(s661, lag), lag) for lag in range(1, 331)]
    lags_s661.sort(reverse=True)
    print(
        "    Top 5 Autocorrelacion S661 (lag 1..330): "
        + ", ".join(f"lag={lg}:{v:.4f}" for v, lg in lags_s661[:5])
    )

    d9 = [ord(c) - 97 for c in dbbi]
    d9_rev = d9[::-1]
    f9 = [ord(c) - 97 for c in faed]

    best_match = (0, -1, "")
    best_cdiff9 = (0, -1, 0, "")
    best_csum9 = (0, -1, 0, "")
    match_scores: list[tuple[int, int]] = []
    for off in range(len(faed) - 91 + 1):
        sub_f = faed[off : off + 91]
        sub_f9 = f9[off : off + 91]
        m_fwd = sum(d9[k] == sub_f9[k] for k in range(91))
        m_rev = sum(d9_rev[k] == sub_f9[k] for k in range(91))
        match_scores.append((m_fwd, off))
        if m_fwd > best_match[0]:
            best_match = (m_fwd, off, "fwd")
        if m_rev > best_match[0]:
            best_match = (m_rev, off, "rev")

        # Substring mas largo de diferencia constante mod 9 y suma constante mod 9
        cur_d, prev_d, st_d = 0, -1, 0
        cur_s, prev_s, st_s = 0, -1, 0
        for k in range(91):
            dv = (sub_f9[k] - d9[k]) % 9
            if dv == prev_d:
                cur_d += 1
            else:
                cur_d, prev_d, st_d = 1, dv, k
            if cur_d > best_cdiff9[0]:
                best_cdiff9 = (cur_d, off, dv, f"{dbbi[st_d:k+1]}->{sub_f[st_d:k+1]}")

            sv = (sub_f9[k] + d9[k]) % 9
            if sv == prev_s:
                cur_s += 1
            else:
                cur_s, prev_s, st_s = 1, sv, k
            if cur_s > best_csum9[0]:
                best_csum9 = (cur_s, off, sv, f"{dbbi[st_s:k+1]}+{sub_f[st_s:k+1]}")

    lcs_len, lcs_txt, lcs_i, lcs_j = longest_common_substring(dbbi, faed)
    lcs_r_len, lcs_r_txt, lcs_ri, lcs_rj = longest_common_substring(dbbi[::-1], faed)

    z_match = (best_match[0] - mc_stats["match_mean"]) / max(1e-9, mc_stats["match_std"])
    z_lcs = (lcs_len - mc_stats["lcs_mean"]) / max(1e-9, mc_stats["lcs_std"])
    z_cd = (best_cdiff9[0] - mc_stats["cdiff_mean"]) / max(1e-9, mc_stats["cdiff_std"])

    print(
        f"    Max match dbbi vs faed: {best_match[0]}/91 ({best_match[2]} @ off={best_match[1]}, "
        f"z={z_match:+.2f} vs MC mean={mc_stats['match_mean']:.2f} max={mc_stats['match_max']:.0f})"
    )
    print(
        f"    LCS dbbi vs faed: len={lcs_len} ('{lcs_txt}' dbbi[{lcs_i}]==faed[{lcs_j}], "
        f"z={z_lcs:+.2f} vs MC mean={mc_stats['lcs_mean']:.2f} max={mc_stats['lcs_max']:.0f}) | "
        f"rev LCS={lcs_r_len} ('{lcs_r_txt}')"
    )
    print(
        f"    Max diff constante mod 9: len={best_cdiff9[0]} (@ off={best_cdiff9[1]}, delta={best_cdiff9[2]}, "
        f"'{best_cdiff9[3]}', z={z_cd:+.2f} vs MC mean={mc_stats['cdiff_mean']:.2f} max={mc_stats['cdiff_max']:.0f})"
    )
    print(
        f"    Max suma constante mod 9: len={best_csum9[0]} (@ off={best_csum9[1]}, sum={best_csum9[2]}, '{best_csum9[3]}')"
    )

    # Extraer top ventanas alineadas para el oraculo
    match_scores.sort(reverse=True)
    for _, off in match_scores[:10]:
        sub_f = faed[off : off + 91]
        sub_f9 = f9[off : off + 91]
        diff_a = "".join(chr(97 + (sub_f9[k] - d9[k]) % 9) for k in range(91))
        diff_26 = "".join(chr(97 + (sub_f9[k] - d9[k]) % 26) for k in range(91))
        str_pool.update([sub_f, diff_a, diff_26])
        primary_pool.add(diff_a)
    str_pool.update([lcs_txt, lcs_r_txt])

    # Substrings repetidos (len >= 5) en S661 entre dbbi y faed
    seen_5: dict[str, list[int]] = {}
    for pos in range(len(s661) - 4):
        seen_5.setdefault(s661[pos : pos + 5], []).append(pos)
    cross_repeats = [(k, ps) for k, ps in seen_5.items() if any(p < 91 for p in ps) and any(p >= 91 for p in ps)]
    print(f"    5-gramas exactos compartidos entre dbbi (<91) y faed (>=91): {len(cross_repeats)} | Muestra: {cross_repeats[:6]}")


def section3_oracle(
    soup: dict[str, str],
    str_pool: set[str],
    byte_pool: dict[bytes, str],
    primary_pool: set[str],
    notable_bytes: list[tuple[float, int, float, str, bytes]],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    """[3] Evaluacion en Oraculo AES (gsmg_oracle.py, ~2.000 candidatos) + SECP256K1."""
    print("\n" + "=" * 92)
    print("=== [3] ORACULO CRIPTOGRAFICO (gsmg_oracle.py) Y VERIFICACION SECP256K1 ===")
    print("=" * 92)

    s661, dbbi, faed = soup["s661"], soup["dbbi"], soup["faed"]
    seed_tokens = [
        s661, s661.translate(TRANS_19), s661.translate(TRANS_08), s661[::-1],
        "matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword",
        "ourfirsthintisyourlastcommand", "shabef", "shabefanstoo",
        "6108766549978798108108736759668", "479484", "ciaobellao",
        "479484matrixsumlistciaobellao",
    ]
    for tok in seed_tokens:
        str_pool.add(tok)
        primary_pool.add(tok)

    # Combinaciones deterministas clave con S661 / S640 / S658 / tokens de sopa
    base_slices = [
        s661,
        "".join(ch for i, ch in enumerate(s661) if i not in {16, 44, 88}),
        "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10)) + faed,
        s661[:90] + s661[91:],
        faed,
        dbbi,
    ]
    for bs in base_slices:
        par_bits_01 = "".join(str((ord(c) - 96) % 2) for c in bs)
        prime_bits_01 = "".join("1" if c in PRIME_CHARS else "0" for c in bs)
        primary_pool.update([bs, bs.translate(TRANS_19), bs.translate(TRANS_08), par_bits_01, prime_bits_01])
        for cmd in ("matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand", "shabef", "shabefanstoo"):
            primary_pool.add(bs + cmd)
            primary_pool.add(cmd + bs)
            primary_pool.add(hashlib.sha256(bs.encode()).hexdigest() + hashlib.sha256(cmd.encode()).hexdigest())

    # Seleccionar ~2,000 passphrases unicas y deterministas (priorizando primary_pool y bytes notables)
    pws_set: set[bytes] = set()
    for s in sorted(primary_pool):
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws_set.add(b)
            pws_set.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            if len(s) <= 200:
                pws_set.add(hashlib.md5(b).hexdigest().encode("ascii"))
    for bs, _lbl in sorted(byte_pool.items(), key=lambda kv: (len(kv[0]), kv[0])):
        if 1 <= len(bs) <= 800:
            pws_set.add(bs)
            pws_set.add(hashlib.sha256(bs).hexdigest().encode("ascii"))
    for s in sorted(str_pool):
        if len(pws_set) >= 2100:
            break
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws_set.add(b)
            pws_set.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    pw_list = sorted(pws_set)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    print(f"  Pool strings={len(str_pool)} | bytes={len(byte_pool)} | notables={len(notable_bytes)}")
    print(f"  Passphrases unicas evaluadas: {len(pw_list)} -> {len(pw_list) * len(cts) * 2} evals AES (3 CTs x 2 KDFs)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:64]!r} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo finalizado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, len(secp_hits), dt_eval


def main() -> None:
    out_path = BASE_DIR / "out_exp588a.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        qg, floor = load_quadgrams()
        soup, mc_stats = section0_controls(qg, floor)

        str_pool: set[str] = set()
        byte_pool: dict[bytes, str] = {}
        primary_pool: set[str] = set()
        notable_bytes: list[tuple[float, int, float, str, bytes]] = []
        secp_hits: list[tuple[str, int, str]] = []

        section1_boundary_and_tokenization(soup, qg, floor, str_pool, primary_pool)
        section2_dimensional_and_sliding(
            soup, mc_stats, qg, floor, str_pool, byte_pool, primary_pool, notable_bytes, secp_hits
        )
        n_pws, n_evals, hits, n_secp, dt_eval = section3_oracle(
            soup, str_pool, byte_pool, primary_pool, notable_bytes, secp_hits
        )

        print("\n" + "=" * 92)
        print(
            f"EXP 588A FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 92)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
