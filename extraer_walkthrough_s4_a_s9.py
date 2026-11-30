#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extraer_walkthrough_s4_a_s9.py
------------------------------
REGLA ESTRICTA: CERO barridos AES.
Genera WALKTHROUGH_SECCIONES_4_A_9.md con:
  1. Indice completo de todos los encabezados (##, ###, ####) y numeros de linea en hj_docs_WALKTHROUGH.md.
  2. Contenido integro desde el final de §3.2.5 hasta la ultima linea de hj_docs_WALKTHROUGH.md.
"""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    wt_path = BASE_DIR / "hj_docs_WALKTHROUGH.md"
    lines = wt_path.read_text(encoding="utf-8").splitlines()

    # 1. Indice completo de encabezados
    headings = []
    start_idx = 1549  # Fallback: line 1550
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(("## ", "### ", "#### ")):
            headings.append((i + 1, s))
        if "## Decentraland" in s and start_idx == 1549:
            start_idx = i

    out = []
    out.append("# WALKTHROUGH SECCIONES 4 A 9 (`hj_docs_WALKTHROUGH.md` L1550–FIN)\n")
    out.append(f"**Archivo fuente:** `hj_docs_WALKTHROUGH.md` ({len(lines):,} líneas totales)\n")
    out.append("## 1. ÍNDICE COMPLETO DE ENCABEZADOS (`##`, `###`, `####`)\n")
    for lnum, htxt in headings:
        out.append(f"- **L{lnum}:** {htxt}")

    out.append("\n---\n")
    out.append(f"## 2. TEXTO ÍNTEGRO DESDE EL FINAL DE §3.2.5 (L{start_idx + 1}) HASTA L{len(lines)}\n")
    out.extend(lines[start_idx:])

    full_text = "\n".join(out)
    out_path = BASE_DIR / "WALKTHROUGH_SECCIONES_4_A_9.md"
    out_path.write_text(full_text, encoding="utf-8")

    print("\n".join(out[:len(headings) + 6]))
    print(f"\n[OK] Escrito {out_path} ({len(full_text):,} chars / {len(full_text.splitlines()):,} lineas)")


if __name__ == "__main__":
    main()
