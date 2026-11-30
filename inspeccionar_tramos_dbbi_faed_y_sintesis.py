#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inspeccionar_tramos_dbbi_faed_y_sintesis.py (EXP 640)
-----------------------------------------------------
CERO barridos AES. Inspeccion directa por tramos separados en dbbi (91) y faed (570):
  BLOQUE 1: Ultimas 250 lineas de WALKTHROUGH_SECCIONES_4_A_9.md (Endgame hint synthesis + 2023-2026).
  BLOQUE 2: int(tramo) -> hex -> ASCII por filas F0..F6 de dbbi (13c y 12c alineados) bajo las 4
            asignaciones "First or zero", mas ventanas fijas k y delimitadores en dbbi y faed.
  BLOQUE 3: Los 26 segmentos de dbbi.split('b') y los 30 primeros de faed.split('g').
"""

from __future__ import annotations

import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

TRANS_19 = str.maketrans("abcdefghi", "123456789")
TRANS_08 = str.maketrans("abcdefghi", "012345678")


def load_sopa() -> tuple[str, str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    return sopa[0:91], sopa[195:765]


def val_bijective_b9(s: str) -> int:
    v = 0
    for ch in s:
        v = v * 9 + (ord(ch) - ord("a") + 1)
    return v


def int_to_bytes_be(v: int) -> bytes:
    if v <= 0:
        return b"\x00"
    hx = hex(v)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    return bytes.fromhex(hx)


def ascii_str(b: bytes) -> str:
    return "".join(chr(x) if 32 <= x <= 126 else "." for x in b)


def printable_metrics(b: bytes) -> tuple[float, int]:
    if not b:
        return 0.0, 0
    pr = sum(1 for x in b if 32 <= x <= 126) / len(b)
    best = cur = 0
    for x in b:
        if 32 <= x <= 126:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return pr, best


def main() -> None:
    t0 = time.time()
    dbbi, faed = load_sopa()
    out: list[str] = []

    # -------------------------------------------------------------------------
    # BLOQUE 1: Ultimas 250 lineas de WALKTHROUGH_SECCIONES_4_A_9.md
    # -------------------------------------------------------------------------
    wt_lines = (BASE_DIR / "WALKTHROUGH_SECCIONES_4_A_9.md").read_text(encoding="utf-8").splitlines()
    tail_250 = wt_lines[-250:]
    out.append("=" * 80)
    out.append(f"BLOQUE 1: ULTIMAS 250 LINEAS DE WALKTHROUGH_SECCIONES_4_A_9.md (total={len(wt_lines)})")
    out.append("=" * 80)
    out.extend(tail_250)

    # -------------------------------------------------------------------------
    # BLOQUE 2: Decodificacion int(tramo) -> hex -> ASCII por tramos separados
    # -------------------------------------------------------------------------
    out.append("\n" + "=" * 80)
    out.append("BLOQUE 2: DECODIFICACION POR TRAMOS SEPARADOS EN dbbi (91) Y faed (570)")
    out.append("=" * 80)

    rows_13 = [dbbi[r * 13:(r + 1) * 13] for r in range(7)]
    # 12 chars alineados (F0..F4 sin C12; F5..F6 sin C10)
    rows_12 = [rows_13[r][:12] for r in range(5)] + [
        rows_13[5][:10] + rows_13[5][11:],
        rows_13[6][:10] + rows_13[6][11:],
    ]

    def eval_rows(title: str, rlist: list[str]):
        out.append(f"\n### 2.1 {title}\n")
        for mname, fn in (
            ("a) a=1..9 Base-10", lambda s: int(s.translate(TRANS_19), 10)),
            ("b) a=1..9 Base-9 biy", val_bijective_b9),
            ("c) a=0..8 Base-10", lambda s: int(s.translate(TRANS_08), 10)),
            ("d) a=0..8 Base-9", lambda s: int(s.translate(TRANS_08), 9)),
        ):
            out.append(f"**{mname}**")
            out.append("| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |")
            out.append("|---|---|---|---|---|---|")
            concat_dir = bytearray()
            concat_rev = bytearray()
            for idx, rs in enumerate(rlist):
                vd = fn(rs)
                vr = fn(rs[::-1])
                bd = int_to_bytes_be(vd)
                br = int_to_bytes_be(vr)
                concat_dir.extend(bd)
                concat_rev.extend(br)
                out.append(f"| F{idx} | `{rs}` | `{vd}` | `{bd.hex()}` | `{ascii_str(bd)}` | `{ascii_str(br)}` |")
            prd, rund = printable_metrics(bytes(concat_dir))
            prr, runr = printable_metrics(bytes(concat_rev))
            out.append(f"- *Concat dir ({len(concat_dir)}B):* ratio={prd:.3f}, racha={rund} | `{ascii_str(bytes(concat_dir))}`")
            out.append(f"- *Concat rev ({len(concat_rev)}B):* ratio={prr:.3f}, racha={runr} | `{ascii_str(bytes(concat_rev))}`\n")

    eval_rows("7 Filas de 13 chars (`F0..F6`)", rows_13)
    eval_rows("7 Filas de 12 chars alineados (sin single C12 / C10)", rows_12)

    # 2.2 Ventanas fijas k y delimitadores a..i
    ks = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15, 19, 30, 38, 57]
    out.append("\n### 2.2 Ventanas fijas `k` y delimitadores `a..i` — Top 15 en `dbbi` y `faed`\n")

    for sname, seq in (("dbbi", dbbi), ("faed", faed)):
        cands = []
        for k in ks:
            if k > len(seq):
                continue
            chunks = [seq[i:i + k] for i in range(0, len(seq), k)]
            for base_lbl, tr_fn in (
                ("B10_19", lambda x: int(x.translate(TRANS_19), 10)),
                ("B10_08", lambda x: int(x.translate(TRANS_08), 10)),
                ("B9_08", lambda x: int(x.translate(TRANS_08), 9)),
                ("B9_biy", val_bijective_b9),
            ):
                vals = [tr_fn(ch) for ch in chunks if ch]
                # 1) Bytes directos concatenados
                b_cat = b"".join(int_to_bytes_be(v) for v in vals)
                pr, run = printable_metrics(b_cat)
                cands.append((run, pr, f"k={k} {base_lbl} bytes_cat", ascii_str(b_cat)[:64], b_cat[:20].hex()))
                # 2) mod 256 -> bytes
                b_m256 = bytes(v % 256 for v in vals)
                pr2, run2 = printable_metrics(b_m256)
                cands.append((run2, pr2, f"k={k} {base_lbl} mod256", ascii_str(b_m256)[:64], b_m256[:20].hex()))
                # 3) A1Z26 / mod 26 -> A..Z
                if len(vals) >= 8:
                    az = "".join(chr(ord("A") + (v % 26)) for v in vals)
                    cands.append((0, 0.0, f"k={k} {base_lbl} mod26", az[:64], ""))

        # Delimitadores ch in a..i
        for dch in "abcdefghi":
            parts = [p for p in seq.split(dch) if p]
            if len(parts) < 4:
                continue
            for base_lbl, tr_fn in (
                ("B10_19", lambda x: int(x.translate(TRANS_19), 10)),
                ("B10_08", lambda x: int(x.translate(TRANS_08), 10)),
                ("B9_08", lambda x: int(x.translate(TRANS_08), 9)),
            ):
                vals = [tr_fn(p) for p in parts]
                b_cat = b"".join(int_to_bytes_be(v) for v in vals)
                pr, run = printable_metrics(b_cat)
                cands.append((run, pr, f"split('{dch}') {base_lbl} bytes_cat", ascii_str(b_cat)[:64], b_cat[:20].hex()))
                b_m256 = bytes(v % 256 for v in vals)
                pr2, run2 = printable_metrics(b_m256)
                cands.append((run2, pr2, f"split('{dch}') {base_lbl} mod256", ascii_str(b_m256)[:64], b_m256[:20].hex()))

        cands.sort(key=lambda x: (x[0], x[1]), reverse=True)
        out.append(f"**Top 15 en `{sname}`:**")
        out.append("| # | Configuracion | Racha | Ratio | ASCII / Texto (primeros 64) | Hex (20B) |")
        out.append("|---:|---|---:|---:|---|---|")
        for idx, (run, pr, cfg, asc, hx) in enumerate(cands[:15], 1):
            out.append(f"| {idx} | `{cfg}` | {run} | {pr:.3f} | `{asc}` | `{hx}` |")
        out.append("")

    # -------------------------------------------------------------------------
    # BLOQUE 3: 26 segmentos de dbbi.split('b') y primeros 30 de faed.split('g')
    # -------------------------------------------------------------------------
    out.append("\n" + "=" * 80)
    out.append("BLOQUE 3: SEGMENTOS `dbbi.split('b')` (26) Y `faed.split('g')` (primeros 30 de 108)")
    out.append("=" * 80)

    def dump_split(label: str, parts: list[str], limit: int):
        out.append(f"\n### {label} (total={len(parts)}, mostrando {min(limit, len(parts))})\n")
        out.append("| # | Segmento | Len | `a=1..9` (B10) | `a=0..8` (B10) | `A1Z26` (1..26) | `mod 256` char |")
        out.append("|---:|---|---:|---:|---:|---|---|")
        for i, seg in enumerate(parts[:limit]):
            if seg == "":
                v19 = 0
                v08 = 0
            else:
                v19 = int(seg.translate(TRANS_19), 10)
                v08 = int(seg.translate(TRANS_08), 10)
            az = chr(ord("A") + (v19 - 1) % 26) if v19 > 0 else "_"
            c256 = chr(v19 % 256) if 32 <= (v19 % 256) <= 126 else "."
            out.append(f"| {i} | `{seg if seg else '(vacio)'}` | {len(seg)} | {v19} | {v08} | `{az}` | `{c256}` ({v19 % 256}) |")

    dump_split("3.1 `dbbi.split('b')`", dbbi.split("b"), 26)
    dump_split("3.2 `faed.split('g')`", faed.split("g"), 30)

    out.append(f"\n*(Completado en {time.time() - t0:.2f}s)*\n")
    full_txt = "\n".join(out)
    out_path = BASE_DIR / "INSPECCION_TRAMOS_DBBI_FAED_Y_SINTESIS.md"
    out_path.write_text(full_txt, encoding="utf-8")
    print(full_txt)
    print(f"[OK] Guardado en {out_path} ({len(full_txt):,} chars)")


if __name__ == "__main__":
    main()
