#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extraer_contexto_p32_y_ajedrez.py
---------------------------------
REGLA ESTRICTA: CERO barridos AES.
Genera CONTEXTO_P32_TRAILING_Y_AJEDREZ_F3.md e imprime en consola:
  1. Seccion completa de hj_docs_WALKTHROUGH.md sobre el acertijo de ajedrez de Fase 2/3 (Part 7 FEN).
  2. Todas las entradas de hj_content_attempts.js sobre p32_trailing, 3.2, trailing, sad board, fubcd, stakes, oracle-queen o M91.
  3. Inventario de scripts y archivos locales de p32_trailing (incl. CANDIDATOS_P32_TRAILING.txt primeras/ultimas 50 lineas y conteo).
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def extract_block1_chess() -> str:
    lines = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()
    # Desde ### 2.7 Part 7 — the chess FEN (L975) hasta ### 2.8 / ## Phase 3 (antes de L1085)
    start = 974
    end = 1075
    for i, ln in enumerate(lines):
        if ln.startswith("### 2.7 "):
            start = i
        if i > start and ln.startswith("## Phase 3"):
            end = i
            break
    out = [
        "## BLOQUE 1: CÓMO DISEÑÓ JRK EL ACERTIJO DE AJEDREZ DE FASE 2/3 (`hj_docs_WALKTHROUGH.md`)\n",
        f"*(Líneas {start + 1}–{end} de `hj_docs_WALKTHROUGH.md`)*\n",
        "\n".join(lines[start:end]),
    ]
    return "\n".join(out)


def extract_block2_attempts() -> str:
    raw = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"export\s+const\s+ATTEMPTS\s*=\s*\[", raw)
    assert m, "No se encontro export const ATTEMPTS = ["
    lb = raw.find("[", m.start())
    entries, _ = json.JSONDecoder().raw_decode(raw, lb)

    keywords = ("p32_trailing", "3.2", "trailing", "sad board", "fubcd", "stakes", "oracle-queen", "m91")
    matched = []
    for e in entries:
        blob_txt = " ".join(str(e.get(k, "")) for k in ("id", "phase", "title", "input", "method", "output", "insight")).lower()
        if any(kw in blob_txt for kw in keywords):
            matched.append(e)

    out = [
        "\n---\n",
        "## BLOQUE 2: REGISTROS DE `hj_content_attempts.js` SOBRE `p32_trailing` Y FASE 3.2\n",
        f"Total entradas en `hj_content_attempts.js`: **{len(entries)}** | Entradas coincidentes: **{len(matched)}**\n",
    ]
    for i, e in enumerate(matched, 1):
        out.append(f"### 2.{i} `{e.get('id', '')}` ({e.get('date', '')})")
        out.append(f"- **title:** {e.get('title', '')}")
        out.append(f"- **phase / category:** {e.get('phase', '')} / {e.get('category', '')}")
        out.append(f"- **input:** {e.get('input', '')}")
        out.append(f"- **method:** {e.get('method', '')}")
        out.append(f"- **output:** {e.get('output', '')}")
        out.append(f"- **insight:** {e.get('insight', '')}\n")
    return "\n".join(out)


def extract_block3_local_files() -> str:
    out = [
        "\n---\n",
        "## BLOQUE 3: INVENTARIO DE SCRIPTS Y ARCHIVOS LOCALES DE `p32_trailing`\n",
    ]
    p32_scripts = []
    for fn in sorted(os.listdir(BASE_DIR)):
        if fn.endswith((".py", ".txt", ".md")) and ("p32_trailing" in fn.lower() or "trailing" in fn.lower()):
            fpath = BASE_DIR / fn
            p32_scripts.append((fn, fpath.stat().st_size))

    # Tambien buscar scripts que mencionen ct_p32_trailing en los ultimos meses
    ref_scripts = []
    for fn in sorted(os.listdir(BASE_DIR)):
        if fn.endswith(".py") and fn not in [x[0] for x in p32_scripts]:
            txt = (BASE_DIR / fn).read_text(encoding="utf-8", errors="ignore")
            if "p32_trailing" in txt or "b45a5e3d" in txt:
                ref_scripts.append(fn)

    out.append(f"### 3.1 Archivos dedicados (`*p32_trailing*` / `*trailing*`): {len(p32_scripts)}")
    for fn, sz in p32_scripts:
        out.append(f"- `{fn}` ({sz:,} bytes)")

    out.append(f"\n### 3.2 Otros scripts `.py` que referencian `p32_trailing` o `b45a5e3d`: {len(ref_scripts)}")
    out.append(", ".join(f"`{x}`" for x in ref_scripts) + "\n")

    cand_file = BASE_DIR / "CANDIDATOS_P32_TRAILING.txt"
    if cand_file.exists():
        all_lines = cand_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        out.append(f"### 3.3 Contenido de `CANDIDATOS_P32_TRAILING.txt` (Total líneas: {len(all_lines)})\n")
        out.append("**Primeras 50 líneas:**\n```text")
        out.extend(all_lines[:50])
        out.append("```\n")
        if len(all_lines) > 50:
            out.append("**Últimas 50 líneas:**\n```text")
            out.extend(all_lines[-50:])
            out.append("```\n")
    else:
        out.append("### 3.3 `CANDIDATOS_P32_TRAILING.txt`: NO ENCONTRADO\n")

    return "\n".join(out)


def main() -> None:
    b1 = extract_block1_chess()
    b2 = extract_block2_attempts()
    b3 = extract_block3_local_files()

    full = "# CONTEXTO HISTÓRICO: AJEDREZ DE FASE 2/3 Y `p32_trailing`\n\n" + b1 + b2 + b3
    out_path = BASE_DIR / "CONTEXTO_P32_TRAILING_Y_AJEDREZ_F3.md"
    out_path.write_text(full, encoding="utf-8")
    print(full)
    print(f"\n[OK] Escrito {out_path} ({len(full):,} chars / {len(full.splitlines()):,} lineas)")


if __name__ == "__main__":
    main()
