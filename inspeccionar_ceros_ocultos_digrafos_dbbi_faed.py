#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inspeccionar_ceros_ocultos_digrafos_dbbi_faed.py (EXP 639)
----------------------------------------------------------
Prueba la hipotesis de que los ceros ('0') en dbbi (91) y faed (570) fueron
codificados como digrafos de 2 letras (ej. ab, d*, be, bf), acortando la cadena
decimal al colapsarlos a '0' antes de int(dec, 10) -> hex -> bytes.
Imprime en consola y guarda en INSPECCION_CEROS_DIGRAFOS_DBBI_FAED.md:
  1. Los 84 tokens de dbbi bajo escapes a(1) y d(4) (ab, d*, a*/d*, etc.).
  2. Barrido exhaustivo de colapso XY -> '0' / '' y pares (XY, ZW) -> '0' / '' en dbbi y faed.
  3. Trasplante directo de las posiciones de 'o' de agda (63) y cfob (29) a dbbi (91).
  4. Evaluacion en gsmg_oracle.py (con controles positivos PASS) e impresion de paddings validos.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

TRANS_19 = str.maketrans("abcdefghi", "123456789")
TRANS_08 = str.maketrans("abcdefghi", "012345678")


def load_sopa_parts() -> tuple[str, str, str, str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    faed = sopa[195:765]
    agda = sopa[766:829]
    cfob = sopa[830:859]
    return dbbi, faed, agda, cfob


def int_to_bytes_safe(dec_str: str, base: int = 10) -> bytes:
    if not dec_str:
        return b""
    val = int(dec_str, base)
    if val == 0:
        return b"\x00"
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    return bytes.fromhex(hx)


def metrics_bytes(data: bytes) -> tuple[float, int, str]:
    if not data:
        return 0.0, 0, ""
    pr = sum(1 for b in data if 32 <= b <= 126) / len(data)
    best = cur = 0
    for b in data:
        if 32 <= b <= 126:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    asc = "".join(chr(b) if 32 <= b <= 126 else "." for b in data)
    return pr, best, asc


def tokenize_ad(s: str) -> list[str]:
    toks = []
    i = 0
    while i < len(s):
        if s[i] in ("a", "d") and i + 1 < len(s):
            toks.append(s[i:i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def collapse_digraphs(s: str, targets: tuple[str, ...], repl: str) -> str:
    out = []
    i = 0
    n = len(s)
    tset = set(targets)
    while i < n:
        if i + 1 < n and s[i:i + 2] in tset:
            out.append(repl)
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def run_positive_controls() -> list[str]:
    lines = []
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        lines.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return lines


def main() -> None:
    t0 = time.time()
    dbbi, faed, agda, cfob = load_sopa_parts()
    out = []
    oracle_pool: list[tuple[str, bytes]] = []

    out.append("=" * 80)
    out.append("EXP 639: COMPRESION DE DIGRAFOS A '0' EN dbbi (91) Y faed (570)")
    out.append("=" * 80)

    # -------------------------------------------------------------------------
    # PRUEBA 1: Los 84 tokens de dbbi bajo escapes a(1) y d(4)
    # -------------------------------------------------------------------------
    out.append("\n### 1. LOS 84 TOKENS DE dbbi BAJO ESCAPES a(1) Y d(4)\n")
    toks84 = tokenize_ad(dbbi)
    assert len(toks84) == 84
    out.append(f"Tokens (84): {' '.join(toks84)}\n")

    p1_cases = [
        ("a) 3 'ab' -> '0' (88 dig)", collapse_digraphs(dbbi, ("ab",), "0")),
        ("b) 4 'd*' -> '0' (87 dig)", collapse_digraphs(dbbi, ("db", "dh", "dc"), "0")),
        ("c) 7 'a*/d*' -> '0' (84 dig)", collapse_digraphs(dbbi, ("ab", "db", "dh", "dc"), "0")),
        ("d1) ab->0, db->0, dc->0, dh->''", collapse_digraphs(collapse_digraphs(dbbi, ("ab", "db", "dc"), "0"), ("dh",), "")),
        ("d2) ab->0, d*->''", collapse_digraphs(collapse_digraphs(dbbi, ("ab",), "0"), ("db", "dh", "dc"), "")),
        ("d3) 7 'a*/d*' -> '' (77 dig)", collapse_digraphs(dbbi, ("ab", "db", "dh", "dc"), "")),
        ("e) 10 'be' -> '0' (81 dig)", collapse_digraphs(dbbi, ("be",), "0")),
        ("f) 'be'+'bf' -> '0' (75 dig)", collapse_digraphs(dbbi, ("be", "bf"), "0")),
    ]

    out.append("| Caso | Modo | Len dig | Bytes | Ratio | Racha | ASCII | Hex (primeros 24B) |")
    out.append("|---|---|---:|---:|---:|---:|---|---|")
    for label, s_raw in p1_cases:
        for mode_name, s_use, base in (
            ("B10 dir", s_raw.translate(TRANS_19), 10),
            ("B10 rev", s_raw[::-1].translate(TRANS_19), 10),
            ("B9 dir", s_raw.translate(TRANS_08), 9),
        ):
            bs = int_to_bytes_safe(s_use, base=base)
            ratio, run, asc = metrics_bytes(bs)
            out.append(f"| {label} | {mode_name} | {len(s_use)} | {len(bs)}B | {ratio:.3f} | {run} | `{asc[:42]}` | `{bs[:24].hex()}` |")
            oracle_pool.append((f"P1 {label} {mode_name} raw", bs))
            oracle_pool.append((f"P1 {label} {mode_name} dec", s_use.encode("ascii")))

    # -------------------------------------------------------------------------
    # PRUEBA 2: Barrido Exhaustivo de Colapso de Digrafos XY -> '0' / ''
    # -------------------------------------------------------------------------
    all_81 = [a + b for a in "abcdefghi" for b in "abcdefghi"]

    def sweep_digraphs(name: str, seq: str, top_k: int) -> list[tuple]:
        present_81 = [xy for xy in all_81 if xy in seq]
        results = []
        # 1) Digrafo simple XY -> '0' y '' (directo y reverso)
        for xy in present_81:
            for repl in ("0", ""):
                s1 = collapse_digraphs(seq, (xy,), repl)
                for rev_lbl, s_dir in (("dir", s1), ("rev", s1[::-1])):
                    d_str = s_dir.translate(TRANS_19)
                    if not d_str:
                        continue
                    bs = int_to_bytes_safe(d_str, 10)
                    ratio, run, asc = metrics_bytes(bs)
                    results.append((run, ratio, f"{xy}->{'0' if repl else 'DEL'} ({rev_lbl})", len(d_str), bs, asc, d_str))

        # 2) Pares de digrafos (XY, ZW) -> '0' (directo y reverso)
        for xy, zw in itertools.combinations(present_81, 2):
            for repl in ("0", ""):
                s2 = collapse_digraphs(seq, (xy, zw), repl)
                for rev_lbl, s_dir in (("dir", s2), ("rev", s2[::-1])):
                    d_str = s_dir.translate(TRANS_19)
                    if not d_str:
                        continue
                    bs = int_to_bytes_safe(d_str, 10)
                    ratio, run, asc = metrics_bytes(bs)
                    # Guardar solo los destacados para no consumir RAM en faed
                    if run >= 4 or ratio >= 0.48:
                        results.append((run, ratio, f"{xy}+{zw}->{'0' if repl else 'DEL'} ({rev_lbl})", len(d_str), bs, asc, d_str))

        results.sort(key=lambda x: (x[0], x[1]), reverse=True)
        out.append(f"\n### 2.{'1' if name=='dbbi' else '2'} Top {top_k} colapsos de digrafos en `{name}` ({len(present_81)} digrafos presentes, pares evaluados={len(present_81)*(len(present_81)-1)//2})\n")
        out.append("| # | Regla | Dig | Bytes | Ratio | Racha | ASCII (preview) | Hex (primeros 16B) |")
        out.append("|---:|---|---:|---:|---:|---:|---|---|")
        for idx, (run, ratio, rule, dlen, bs, asc, d_str) in enumerate(results[:top_k], 1):
            out.append(f"| {idx} | `{rule}` | {dlen} | {len(bs)}B | {ratio:.3f} | **{run}** | `{asc[:48]}` | `{bs[:16].hex()}` |")
            oracle_pool.append((f"P2 {name} {rule} bytes", bs))
            oracle_pool.append((f"P2 {name} {rule} dec", d_str.encode("ascii")))
        return results[:top_k]

    sweep_digraphs("dbbi", dbbi, top_k=20)
    sweep_digraphs("faed", faed, top_k=15)

    # -------------------------------------------------------------------------
    # PRUEBA 3: Trasplante directo de posiciones de 'o' de agda (63) y cfob (29)
    # -------------------------------------------------------------------------
    agda_o = [i for i, c in enumerate(agda) if c == "o"]
    cfob_o = [i for i, c in enumerate(cfob) if c == "o"]
    out.append(f"\n### 3. TRASPLANTE DE POSICIONES DE 'o' DE `agda` ({agda_o}) Y `cfob` ({cfob_o}) A `dbbi` (91)\n")

    comb_o_63 = agda_o + [63 + i for i in cfob_o]  # sobre 92 (recortado a <=90)
    comb_o_62 = agda_o + [62 + i for i in cfob_o]  # sobre 91 exacto
    cfob_end = [91 - 29 + i for i in cfob_o]       # cfob alineado al final de dbbi

    def apply_positions(s: str, pos_list: list[int], mode: str) -> str:
        pset = set(p for p in pos_list if 0 <= p < len(s))
        if mode == "replace":
            return "".join("0" if i in pset else ch for i, ch in enumerate(s))
        # insert '0' antes de cada indice en pos_list
        res = []
        for i, ch in enumerate(s):
            if i in pset:
                res.append("0")
            res.append(ch)
        return "".join(res)

    t3_specs = [
        ("agda_o replace L->R", dbbi, agda_o, "replace"),
        ("agda_o insert L->R", dbbi, agda_o, "insert"),
        ("cfob_o replace L->R", dbbi, cfob_o, "replace"),
        ("cfob_o insert L->R", dbbi, cfob_o, "insert"),
        ("agda+cfob(62) replace L->R", dbbi, comb_o_62, "replace"),
        ("agda+cfob(62) insert L->R", dbbi, comb_o_62, "insert"),
        ("agda+cfob(63) replace L->R", dbbi, comb_o_63, "replace"),
        ("agda+cfob(63) insert L->R", dbbi, comb_o_63, "insert"),
        ("agda+cfob(62) replace R->L", dbbi[::-1], comb_o_62, "replace"),
        ("agda+cfob(62) insert R->L", dbbi[::-1], comb_o_62, "insert"),
        ("cfob_at_end replace", dbbi, cfob_end, "replace"),
        ("cfob_at_end insert", dbbi, cfob_end, "insert"),
    ]
    out.append("| Trasplante | Dig | Bytes | Ratio | Racha | ASCII | Hex (primeros 20B) |")
    out.append("|---|---:|---:|---:|---:|---|---|")
    for lbl, base_s, plist, mode in t3_specs:
        d_s = apply_positions(base_s, plist, mode).translate(TRANS_19)
        bs = int_to_bytes_safe(d_s, 10)
        ratio, run, asc = metrics_bytes(bs)
        out.append(f"| {lbl} | {len(d_s)} | {len(bs)}B | {ratio:.3f} | {run} | `{asc[:42]}` | `{bs[:20].hex()}` |")
        oracle_pool.append((f"P3 {lbl} bytes", bs))
        oracle_pool.append((f"P3 {lbl} dec", d_s.encode("ascii")))

    # -------------------------------------------------------------------------
    # PRUEBA 4: Evaluacion en gsmg_oracle.py (todos los paddings validos y hits)
    # -------------------------------------------------------------------------
    out.append("\n### 4. EVALUACION EN `gsmg_oracle.py` (4 CANDADOS, CONTROLES POSITIVOS OBLIGATORIOS)\n")
    out.extend(run_positive_controls())

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    # Deduplicar passphrases (raw + sha256_hex)
    unique_pws: dict[bytes, str] = {}
    for lbl, raw_b in oracle_pool:
        if raw_b not in unique_pws:
            unique_pws[raw_b] = lbl
        h = hashlib.sha256(raw_b).hexdigest().encode("ascii")
        if h not in unique_pws:
            unique_pws[h] = lbl + " [sha256]"

    evals = 0
    oracle_hits = []
    valid_paddings = []
    for fn, raw_blob in targets.items():
        salt = raw_blob[8:16]
        ct_enc = raw_blob[16:]
        for pw, lbl in unique_pws.items():
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(raw_blob, pw, md=md)
                if res:
                    oracle_hits.append((fn, md, lbl, res))
                k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_np = gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv)
                pt_up = gsmg_oracle.unpad_pkcs7(pt_np)
                if pt_up is not None:
                    ratio, run, asc = metrics_bytes(pt_up)
                    valid_paddings.append((fn, md, lbl, len(pt_up), run, ratio, pt_up[:24].hex(), asc[:56]))

    out.append(f"\n- **Claves únicas evaluadas:** `{len(unique_pws)}` | **Evaluaciones totales:** `{evals:,}` | **Hits del Oráculo (`>=24` ASCII / EBCDIC / secp256k1 / baja entropía):** **{len(oracle_hits)}**")
    for h in oracle_hits:
        out.append(f"  - **[ORACLE HIT]** {h}")
    out.append(f"- **Casos con padding PKCS#7 válido:** `{len(valid_paddings)}` (esperado por azar `~{evals/256:.1f}`)")
    for fn, md, lbl, plen, run, ratio, hx, asc in valid_paddings[:20]:
        out.append(f"  - `[{fn} | {md}]` {lbl} -> len={plen}B, racha={run}, ratio={ratio:.3f}, hex=`{hx}`, ascii=`{asc}`")
    if len(valid_paddings) > 20:
        out.append(f"  - *(y {len(valid_paddings) - 20} casos más de padding aleatorio guardados en el archivo .md)*")

    out.append(f"\n*(Completado en {time.time() - t0:.2f}s)*")
    full_txt = "\n".join(out) + "\n"
    out_path = BASE_DIR / "INSPECCION_CEROS_DIGRAFOS_DBBI_FAED.md"
    out_path.write_text(full_txt, encoding="utf-8")
    print(full_txt)
    print(f"[OK] Guardado en {out_path}")


if __name__ == "__main__":
    main()
