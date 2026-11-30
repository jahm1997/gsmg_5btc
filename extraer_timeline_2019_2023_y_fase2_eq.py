#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extraer_timeline_2019_2023_y_fase2_eq.py (EXP 642)
--------------------------------------------------
Genera TIMELINE_2019_2023_Y_ECUACIONES_FASE2.md e imprime en consola:
  BLOQUE 1: hj_docs_WALKTHROUGH.md L750..975 (§2.4 ecuaciones Q, B, H, S, §2.5 11110, §2.6 hex).
  BLOQUE 2: hj_docs_WALKTHROUGH.md L2104..2596 (Apendice 2019 a Enero 2023).
  BLOQUE 3: Ecuaciones sqrt(-1), 42, plantilla # X 2 S H 4 Y 0 Q B 15 # directa/reversa,
            coordenadas O7 (51°52'28.0"N 4°24'23.2"E) y "put it in the worst gear" ([::-1])
            en gsmg_oracle.py contra los 4 candados.
"""

from __future__ import annotations

import base64
import hashlib
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"


def run_positive_controls() -> list[str]:
    out = []
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", PHASE32_ANS, 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        out.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return out


def build_block3_eval() -> str:
    # Valores exactos de Q, B, H, S
    Q = 32
    B = -16
    H = -42
    S = 32
    # Plantilla directa: # X 2 S H 4 Y 0 Q B 15 #
    tpl_fwd = f"# X 2 {S} {H} 4 Y 0 {Q} {B} 15 #"
    # Al poner marcha atras ("worst gear"): invertir orden de elementos
    tpl_rev = f"# 51 52 28 0 Y 4 24 23 2 X #"
    tpl_rev_raw = "# 51 52 28 0 Y 4 24 23 2 X #"[::-1]

    out = [
        "## BLOQUE 3: ECUACIONES FASE 2 (`sqrt(-1)`, `42`, MARCHA ATRÁS) + `O7` EN `gsmg_oracle.py`\n",
        f"- **Valores base:** `Q={Q}`, `B=((i5 - i))^2 = (4i)^2 = {B}`, `H=42*-1={H}`, `S=2+5*6={S}`",
        f"- **Plantilla sustituida directa:** `{tpl_fwd}`",
        f"- **Plantilla en reversa (coordenadas):** `{tpl_rev}`",
        "- **Ramas / potencias superiores a `sqrt(-1)`:** `i^1=i`, `i^2=-1`, `i^3=-i`, `i^4=1`; `(5i-i)^2=-16`, `(5i+i)^2=-36`, `|(4i)^2|=16`, `(5-1)^2=16`, `25` (`i5` sin restar).",
    ]

    # Construccion de candidatos para el oraculo
    coord_forms = [
        tpl_fwd,
        tpl_fwd.replace("#", "").strip(),
        tpl_fwd.replace(" ", ""),
        tpl_rev,
        tpl_rev.replace("#", "").strip(),
        tpl_rev.replace(" ", ""),
        tpl_rev_raw,
        "51°52'28.0\"N 4°24'23.2\"E",
        "51°52'28\"N 4°24'23\"E",
        "51522842423",
        "5152280424232",
        "51.874444,4.406444",
        "51.874444, 4.406444",
        "4,-16,-42,32",
        "32,-16,-42,32",
        "i", "j", "-1", "-i", "1", "16", "-16", "-36", "42", "-42",
        "sqrt(-1)", "higherthansqrt(-1)", "theoryofeverything",
        "worstgear", "putitintheworstgear", "reverse",
    ]

    cross_pieces = [
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "ciaobellao",
        M91,
        M91.lower(),
        "479484",
        "6108766549978798108108736759668",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
        "shabef",
        "shabefanstoo",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "yellowblueprimes",
        "yinyang",
    ]

    cands_str: set[str] = set(coord_forms)

    # 1. Cruces entre coord_forms principales y cross_pieces
    core_coords = coord_forms[:12] + ["42", "-16", "16", "i", "-i", "sqrt(-1)"]
    for cf in core_coords:
        for cp in cross_pieces:
            cands_str.add(cf + cp)
            cands_str.add(cp + cf)
            cands_str.add(cf + " " + cp)
            cands_str.add(cp + " " + cf)

    # 2. "put it in the worst gear": invertir cada string [::-1] e invertir orden de tokens
    for cp in cross_pieces:
        cands_str.add(cp[::-1])
    cands_str.add("".join(cross_pieces[::-1]))
    cands_str.add("".join(cp[::-1] for cp in cross_pieces[::-1]))
    # Inversion de piezas de la sopa y Fase 3.2
    soup_4 = ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter"]
    cands_str.add("".join(soup_4[::-1]))
    cands_str.add("".join(x[::-1] for x in soup_4[::-1]))
    f32_4 = ["why", "THEMATRIXHASYOU", "ciaobellao", M91]
    cands_str.add("".join(f32_4[::-1]))
    cands_str.add("".join(x[::-1] for x in f32_4[::-1]))

    # Expandir a raw + sha256_hex + double_sha256_hex
    pool: set[bytes] = set()
    for s in cands_str:
        b = s.encode("utf-8", errors="ignore")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        pool.update((b, h1, h2))

    ctrls = run_positive_controls()
    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)

    evals = 0
    hits = []
    valid_pads = 0
    for fn, raw_blob in targets.items():
        salt = raw_blob[8:16]
        ct_enc = raw_blob[16:]
        for pw in pool:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(raw_blob, pw, md=md)
                if res:
                    hits.append((fn, md, pw[:64], res))
                k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_up = gsmg_oracle.unpad_pkcs7(gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv))
                if pt_up is not None:
                    valid_pads += 1

    out.extend(ctrls)
    out.append(f"- **Cadenas base:** `{len(cands_str):,}` | **Claves únicas (`raw`/`sha256`/`dsha256`):** `{len(pool):,}`")
    out.append(f"- **Evaluaciones totales (4 candados × 2 KDFs):** `{evals:,}`")
    out.append(f"- **Paddings PKCS#7 válidos:** `{valid_pads}` (esperado por azar `~{evals / 256:.1f}`)")
    out.append(f"- **Hits del Oráculo:** **{len(hits)}**")
    for h in hits:
        out.append(f"  - **[HIT]** {h}")
    return "\n".join(out) + "\n"


def main() -> None:
    t0 = time.time()
    wt_lines = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()

    b1_lines = wt_lines[749:975]    # L750..L975
    b2_lines = wt_lines[2103:2596]  # L2104..L2596
    b3_txt = build_block3_eval()

    md_parts = [
        "# TIMELINE `2019–2023` Y ECUACIONES DE FASE 2 (`EXP 642`)\n",
        "## BLOQUE 1: `hj_docs_WALKTHROUGH.md` L750–L975 (`§2.3`–`§2.6`: Ecuaciones `Q, B, H, S`, `11110`, `0x736B...`)\n",
        "\n".join(b1_lines),
        "\n---\n",
        "## BLOQUE 2: `hj_docs_WALKTHROUGH.md` L2104–L2596 (Apéndice Timeline 2019 a Enero 2023)\n",
        "\n".join(b2_lines),
        "\n---\n",
        b3_txt,
        f"\n*(Completado en {time.time() - t0:.2f}s)*\n",
    ]

    full_txt = "\n".join(md_parts)
    out_path = BASE_DIR / "TIMELINE_2019_2023_Y_ECUACIONES_FASE2.md"
    out_path.write_text(full_txt, encoding="utf-8")

    print(full_txt)
    print(f"[OK] Escrito {out_path} ({len(full_txt):,} chars / {len(full_txt.splitlines()):,} lineas)")


if __name__ == "__main__":
    main()
