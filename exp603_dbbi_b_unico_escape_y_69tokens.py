#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 603 — Auditoria intra-columna del 15/36 (exp602), 'b' como unico escape de dbbi
(voraz vs lookahead, continuo vs sincronizado por fila) y cruce 69<->69 con Bloque 0 A69
(/strict-compliance).
"""

from __future__ import annotations

import base64
import hashlib
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

A69_FWD = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
A69_REV = A69_FWD[::-1]
ALPHA9 = "abcdefghi"
HEX16 = "0123456789abcdef"


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def mutual_info(xs: list[str], ys: list[str]) -> float:
    n = len(xs)
    cx, cy = Counter(xs), Counter(ys)
    cxy = Counter(zip(xs, ys))
    return sum((v / n) * math.log2((v * n) / (cx[x] * cy[y])) for (x, y), v in cxy.items())


def cond_entropy(xs: list[str], ys: list[str]) -> float:
    """H(Y | X) en bits."""
    n = len(xs)
    cx = Counter(xs)
    cxy = Counter(zip(xs, ys))
    return -sum((v / n) * math.log2(v / cx[x]) for (x, y), v in cxy.items())


def run_positive_controls() -> None:
    print("=== [0] CONTROLES POSITIVOS OBLIGATORIOS ===")
    assert len(A69_FWD) == 69 and len(A69_REV) == 69
    for fname, pw in (
        ("ct_phase2.txt", "causality"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode()
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT", f"Fallo control {fname}: {res}"
        print(f"  [PASS] {fname}: tipo={res['tipo']}, racha={res['racha']}")


def tokenize_b_only(s: str, lookahead: bool = False) -> list[str]:
    """Tokeniza usando 'b' como unico escape.
    - greedy (lookahead=False): 'b' + siguiente char (incluyendo 'bb').
    - lookahead=True: si hay 'bb' y queda otro char despues, emite 'b' simple para dejar intacto 'bX'.
    """
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == "b" and i + 1 < n:
            if lookahead and s[i + 1] == "b" and i + 2 < n:
                tokens.append("b")
                i += 1
            else:
                tokens.append(s[i : i + 2])
                i += 2
        else:
            tokens.append(s[i])
            i += 1
    return tokens


def ablation_intra_column(dbbi: str, n_perm: int = 1000) -> None:
    print("\n=== [1] ABLACION INTRA-COLUMNA DEL 15/36 (MANTENIENDO MUROS C04, C06, C10) ===")
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    cols = [[rows[r][c] for r in range(7)] for c in range(13)]
    pairs_7x6 = [[rows[r][p * 2 : p * 2 + 2] for p in range(6)] for r in range(7)]
    r0_set = set(pairs_7x6[0])
    obs_hits = sum(1 for r in range(1, 7) for p in pairs_7x6[r] if p in r0_set)

    # Asimetria izq/der de 'b' y 'e' en los 42 pares (C00..C11)
    b_left = sum(1 for r in range(7) for c in range(0, 12, 2) if rows[r][c] == "b")
    b_right = sum(1 for r in range(7) for c in range(1, 12, 2) if rows[r][c] == "b")
    e_left = sum(1 for r in range(7) for c in range(0, 12, 2) if rows[r][c] == "e")
    e_right = sum(1 for r in range(7) for c in range(1, 12, 2) if rows[r][c] == "e")
    be_cnt = sum(1 for i in range(90) if dbbi[i : i + 2] == "be")
    print(f"  Asimetria C00..C11: 'b' izq={b_left}/42, der={b_right}/42 | 'e' izq={e_left}/42, der={e_right}/42 | 'be' total={be_cnt}")

    rng = random.Random(42)
    null_intra = []
    for _ in range(n_perm):
        p_cols = [col[:] for col in cols]
        for col in p_cols:
            rng.shuffle(col)
        p_rows = ["".join(p_cols[c][r] for c in range(13)) for r in range(7)]
        p_r0 = set(p_rows[0][p * 2 : p * 2 + 2] for p in range(6))
        hits = sum(1 for r in range(1, 7) for p in range(6) if p_rows[r][p * 2 : p * 2 + 2] in p_r0)
        null_intra.append(hits)

    mu = sum(null_intra) / len(null_intra)
    sd = math.sqrt(sum((x - mu) ** 2 for x in null_intra) / len(null_intra))
    z = (obs_hits - mu) / sd if sd > 0 else 0.0
    p_ge = sum(1 for x in null_intra if x >= obs_hits) / len(null_intra)
    print(f"  MC Intra-Columna (15/36): obs={obs_hits} | null={mu:.2f}±{sd:.2f} | Z={z:+.2f}, p_ge={p_ge:.4f}")


def analyze_b_only_tokens(dbbi: str) -> dict[str, list[str]]:
    print("\n=== [2] TOKENIZACION DE dbbi CON 'b' COMO UNICO ESCAPE ===")
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    variants = {
        "cont_greedy": tokenize_b_only(dbbi, lookahead=False),
        "cont_lookahead": tokenize_b_only(dbbi, lookahead=True),
        "row_greedy": [t for r in rows for t in tokenize_b_only(r, lookahead=False)],
        "row_lookahead": [t for r in rows for t in tokenize_b_only(r, lookahead=True)],
    }

    for vname, toks in variants.items():
        singles = sum(1 for t in toks if len(t) == 1)
        doubles = sum(1 for t in toks if len(t) == 2)
        uniq = sorted(set(toks))
        print(f"  {vname:15s}: len={len(toks)} (s={singles}, d={doubles}) | uniq={len(uniq)} | IC={ic(toks):.5f}")
        print(f"    simbolos ({len(uniq)}): {uniq}")
        if "row_" in vname:
            row_lens = [len(tokenize_b_only(r, lookahead=("lookahead" in vname))) for r in rows]
            print(f"    longitudes por fila: {row_lens}")

    # Mostrar las 7 filas de row_lookahead y row_greedy
    for lname, la in (("row_greedy", False), ("row_lookahead", True)):
        print(f"\n  Desglose por fila ({lname}):")
        for idx, r in enumerate(rows):
            tr = tokenize_b_only(r, lookahead=la)
            print(f"    R{idx} (n={len(tr):2d}): {' '.join(f'{t:2s}' for t in tr)}")

    return variants


def analyze_a69_coupling(variants: dict[str, list[str]]) -> list[tuple[str, str]]:
    print("\n=== [3] CRUCE 69 TOKENS <-> 69 BYTES A69 (GENESIS) + DECODIFICACION HEX ===")
    cands: list[tuple[str, str]] = []
    rng = random.Random(42)

    for vname, toks in variants.items():
        # Frecuencias y mapeo a nibbles hex (14/16)
        freq_toks = [t for t, _ in Counter(toks).most_common()]
        # 1) Por frecuencia a nibbles hex de A69_FWD / A69_REV
        for tname, target_str in (("A69_FWD", A69_FWD), ("A69_REV", A69_REV)):
            if len(toks) == 69:
                mi = mutual_info(toks, list(target_str))
                h_y_x = cond_entropy(toks, list(target_str))
                # Null MC
                t_list = list(target_str)
                null_mi = []
                for _ in range(500):
                    rng.shuffle(t_list)
                    null_mi.append(mutual_info(toks, t_list))
                mu = sum(null_mi) / len(null_mi)
                sd = math.sqrt(sum((x - mu) ** 2 for x in null_mi) / len(null_mi))
                z = (mi - mu) / sd if sd > 0 else 0.0
                print(f"  {vname:15s} vs {tname}: MI={mi:.4f} (null={mu:.4f}±{sd:.4f}, Z={z:+.2f}) | H(Y|X)={h_y_x:.4f}")

            # Mapeo greedy por frecuencia -> chars mas frecuentes de target_str
            freq_tgt = [ch for ch, _ in Counter(target_str).most_common()]
            mp = {t: freq_tgt[i % len(freq_tgt)] for i, t in enumerate(freq_toks)}
            cands.append((f"{vname}_freq_{tname}", "".join(mp[t] for t in toks)))

        # 2) Mapeo a nibbles hex: simples a..i (excl 'b') -> 0..7, dobles -> 8..f
        singles = sorted(t for t in set(toks) if len(t) == 1)
        doubles = sorted(t for t in set(toks) if len(t) == 2)
        ordered = singles + doubles
        if len(ordered) <= 16:
            hx_map_1 = {t: HEX16[i] for i, t in enumerate(ordered)}
            hx_str_1 = "".join(hx_map_1[t] for t in toks)
            cands.append((f"{vname}_hex_ord", hx_str_1))
            # Intentar decodificar pares hex -> ASCII imprimible
            for off in (0, 1):
                sub = hx_str_1[off : len(hx_str_1) - ((len(hx_str_1) - off) % 2)]
                bs = bytes.fromhex(sub)
                r = gsmg_oracle.racha_imprimible(bs)
                if r >= 6:
                    print(f"  [Hex->{off}] {vname}: racha={r}, bytes={bs!r}")

        # 3) Representacion textual de tokens (con espacios y sin espacios, y solo 2da letra)
        cands.append((f"{vname}_joined", "".join(toks)))
        cands.append((f"{vname}_spaced", " ".join(toks)))
        cands.append((f"{vname}_2nd", "".join(t[1] if len(t) == 2 else t for t in toks)))

    return cands


def eval_oracle(cands: list[tuple[str, str]]) -> None:
    targets = {
        name: base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))
        for name in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")
    }
    shabefs = [
        ("hint", hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest()),
        ("anstoo", hashlib.sha256(b"anstoo").hexdigest()),
        ("ciao", hashlib.sha256(b"ciaobellao").hexdigest()),
    ]
    unique: dict[bytes, str] = {}
    seen = set()
    for tag, txt in cands:
        if not txt or txt in seen:
            continue
        seen.add(txt)
        for vtag, v in ((tag, txt), (f"{tag}_rev", txt[::-1]), (f"{tag}_UP", txt.upper())):
            b = v.encode("utf-8")
            unique.setdefault(b, f"{vtag}|raw")
            unique.setdefault(b + b"\n", f"{vtag}|raw_nl")
            hh = hashlib.sha256(b).hexdigest()
            unique.setdefault(hh.encode("ascii"), f"{vtag}|sha256hex")
            unique.setdefault(hashlib.sha256(b).digest(), f"{vtag}|sha256raw")
            for ptag, phex in shabefs:
                unique.setdefault((phex + hh).encode("ascii"), f"{vtag}|shabef_{ptag}_L")
                unique.setdefault((hh + phex).encode("ascii"), f"{vtag}|shabef_{ptag}_R")

    print(f"\n=== [4] EVALUACION EN ORACULO AES ({len(unique)} passphrases unicas x 3 targets x 2 KDFs) ===")
    t0 = time.time()
    hits = []
    for tname, ct_raw in targets.items():
        salt, ct_enc = ct_raw[8:16], ct_raw[16:]
        for md in ("sha256", "md5"):
            pkcs7_cnt = 0
            max_r = 0
            best_tag = ""
            for pw, tag in unique.items():
                key, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_np = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
                pt_up = gsmg_oracle.unpad_pkcs7(pt_np)
                if pt_up is not None:
                    pkcs7_cnt += 1
                r = gsmg_oracle.racha_imprimible(pt_up if pt_up else pt_np)
                if r > max_r:
                    max_r = r
                    best_tag = tag
                if r >= 24:
                    res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                    if res:
                        hits.append((tname, md, tag, res))
                if pt_up and len(pt_up) >= 32:
                    for off in range(len(pt_up) - 31):
                        ok, w = gsmg_oracle.check_secp256k1_privkey(pt_up[off : off + 32])
                        if ok:
                            hits.append((tname, md, tag, f"SECP256K1_{w}"))
            print(f"  {tname:20s} | {md:6s} | pkcs7={pkcs7_cnt:3d} (exp={len(unique)/255.0:.1f}) | max_racha={max_r:2d} ({best_tag})")
    print(f"  Tiempo oracle: {time.time() - t0:.2f}s | Hits duros: {len(hits)}")


def main() -> None:
    run_positive_controls()
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0 = raw_soup.split("z")[0]
    dbbi = p0[:91]
    ablation_intra_column(dbbi, n_perm=1000)
    variants = analyze_b_only_tokens(dbbi)
    cands = analyze_a69_coupling(variants)
    eval_oracle(cands)


if __name__ == "__main__":
    main()
