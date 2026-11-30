#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 645: Extracción documental completa de los archivos hj_* restantes:
- BLOQUE 1: Inventario completo de todos los archivos hj_* y documentación base (.js, .json, .md).
- BLOQUE 2: Las 103 entradas restantes de hj_content_attempts.js (complemento de las 68 del EXP 635).
- BLOQUE 3: Campos JSON crudos + fila en hj_docs_CREATOR-LOG.md para los 14 CONFIRM/HINT sin reply_to,
            y los mensajes no-NOISE entre los 303 restantes de hj_content_sowut-data.js.
CERO barridos AES.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def block1_inventory() -> str:
    desc_map = {
        "hj_assets_js_crypto.js": "Utilidades cripto del sitio hj (AES/SHA-256 en cliente).",
        "hj_assets_js_views_insights.js": "Vista #/insights del frontend hj.",
        "hj_assets_js_views_intel.js": "Vista #/intel del frontend hj.",
        "hj_assets_js_views_reference.js": "Vista #/reference del frontend hj.",
        "hj_assets_js_views_tried.js": "Vista #/tried (renderizado de ATTEMPTS).",
        "hj_assets_js_views_walkthrough.js": "Vista #/walkthrough del frontend hj.",
        "hj_content_attempts.js": "Catálogo completo ATTEMPTS (171 entradas de intentos y hallazgos).",
        "hj_content_matrix.js": "Datos estructurados de la matriz Génesis 14x14.",
        "hj_content_phases.js": "Definición de fases y artefactos del puzzle en hj.",
        "hj_content_sowut-data.js": "Base JSON con 510 mensajes de Jrk (@SoWut) en Telegram.",
        "hj_docs_CREATOR-INTEL.md": "Síntesis documental de inteligencia del creador (Jrk).",
        "hj_docs_CREATOR-LOG.md": "Registro cronológico completo de mensajes de @SoWut (510 filas).",
        "hj_docs_WALKTHROUGH.md": "Walkthrough completo del puzzle (Fases 0 a 3.2 + endgame).",
    }

    hj_files = sorted(BASE_DIR.glob("hj_*"))
    other_docs = sorted(
        p
        for p in BASE_DIR.iterdir()
        if p.is_file()
        and not p.name.startswith("hj_")
        and p.suffix.lower() in {".js", ".json", ".md"}
    )

    out = [
        "=== BLOQUE 1: INVENTARIO DE ARCHIVOS `hj_*` Y DOCUMENTACIÓN BASE ===",
        f"Archivos `hj_*` encontrados: {len(hj_files)}",
        "",
        "| Archivo | Tamaño (bytes) | Descripción |",
        "|---|---:|---|",
    ]
    for p in hj_files:
        d = desc_map.get(p.name, "Archivo auxiliar hj.")
        out.append(f"| `{p.name}` | {p.stat().st_size:,} | {d} |")

    out.append("")
    out.append(f"Otros `.js` / `.json` / `.md` en `{BASE_DIR.name}` ({len(other_docs)} archivos):")
    for p in other_docs:
        out.append(f"- `{p.name}` ({p.stat().st_size:,} bytes)")
    return "\n".join(out)


def block2_remaining_103_attempts() -> tuple[str, str]:
    raw = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"export\s+const\s+ATTEMPTS\s*=\s*\[", raw)
    assert m, "No se encontró export const ATTEMPTS = ["
    lb = raw.find("[", m.start())
    entries, _ = json.JSONDecoder().raw_decode(raw, lb)

    keywords_635 = ("p32_trailing", "3.2", "trailing", "sad board", "fubcd", "stakes", "oracle-queen", "m91")
    rem = []
    matched_635 = []
    for e in entries:
        blob_txt = " ".join(
            str(e.get(k, "")) for k in ("id", "phase", "title", "input", "method", "output", "insight")
        ).lower()
        if any(kw in blob_txt for kw in keywords_635):
            matched_635.append(e)
        else:
            rem.append(e)

    # Full markdown for file
    md_lines = [
        "=== BLOQUE 2: LAS 103 ENTRADAS RESTANTES DE `hj_content_attempts.js` ===",
        f"Total en `hj_content_attempts.js`: **{len(entries)}** | EXP 635: **{len(matched_635)}** | Restantes: **{len(rem)}**\n",
        "| # | ID | Phase | Date | Title |",
        "|---:|---|---|---|---|",
    ]
    for i, e in enumerate(rem, 1):
        md_lines.append(
            f"| {i} | `{e.get('id', '')}` | `{e.get('phase', '')}` | {e.get('date', '')} | {e.get('title', '')} |"
        )
    md_lines.append("")
    for i, e in enumerate(rem, 1):
        md_lines.append(f"### 2.{i} `{e.get('id', '')}` ({e.get('date', '')})")
        md_lines.append(f"- **title:** {e.get('title', '')}")
        md_lines.append(f"- **phase / category:** {e.get('phase', '')} / {e.get('category', '')}")
        md_lines.append(f"- **input:** {e.get('input', '')}")
        md_lines.append(f"- **method:** {e.get('method', '')}")
        md_lines.append(f"- **output:** {e.get('output', '')}")
        md_lines.append(f"- **insight:** {e.get('insight', '')}\n")

    # Console output: summary table + full insight of salphaseion & genesis entries
    con_lines = [
        "=== BLOQUE 2: RESUMEN DE LAS 103 ENTRADAS RESTANTES DE `hj_content_attempts.js` ===",
        f"Total: {len(entries)} | EXP 635: {len(matched_635)} | Restantes: {len(rem)}",
        "",
        "| # | ID | Phase | Title |",
        "|---:|---|---|---|",
    ]
    for i, e in enumerate(rem, 1):
        con_lines.append(f"| {i} | `{e.get('id', '')}` | `{e.get('phase', '')}` | {e.get('title', '')} |")

    con_lines.append("")
    con_lines.append("--- `insight` COMPLETO DE ENTRADAS `salphaseion` Y `genesis` (entre las 103) ---")
    for i, e in enumerate(rem, 1):
        if e.get("phase") in {"salphaseion", "genesis"}:
            con_lines.append(f"[{i}] `{e.get('id', '')}` ({e.get('phase', '')}) — {e.get('title', '')}")
            con_lines.append(f"    insight: {e.get('insight', '')}")

    return "\n".join(md_lines), "\n".join(con_lines)


def block3_sowut_audit() -> str:
    raw = (BASE_DIR / "hj_content_sowut-data.js").read_text(encoding="utf-8")
    idx = raw.find("{")
    data, _ = json.JSONDecoder().raw_decode(raw, idx)
    msgs = data["messages"]

    creator_log_lines = (BASE_DIR / "hj_docs_CREATOR-LOG.md").read_text(encoding="utf-8").splitlines()

    target_ids = [79, 869, 886, 1729, 4696, 8301, 8569, 9603, 9629, 9639, 49175, 60312, 66586, 66588]
    by_id = {int(m["id"]): m for m in msgs}

    out = [
        "=== BLOQUE 3.1: CAMPOS CRUDOS Y `CREATOR-LOG.md` DE LOS 14 CONFIRM/HINT ===",
    ]
    for tid in target_ids:
        m = by_id.get(tid)
        out.append(f"\n--- ID #{tid} ---")
        out.append(f"JSON crudo: {json.dumps(m, ensure_ascii=False)}")
        # Find matching lines in hj_docs_CREATOR-LOG.md
        pat = re.compile(rf"(?:^|\|\s*|#)`?{tid}`?\b")
        hits = [f"L{ln}: {line}" for ln, line in enumerate(creator_log_lines, 1) if pat.search(line)]
        if hits:
            for h in hits[:5]:
                out.append(f"CREATOR-LOG: {h}")
        else:
            out.append("CREATOR-LOG: (sin coincidencia exacta por ID)")

    # Complementary 303 messages from EXP 643 filter
    target_tags = {"SAL", "COS", "DOOR", "PRIMES", "ZERO", "HINT2020", "HINT2023", "HINT2026", "KEY", "P0"}
    target_cats = {"HINT", "CONFIRM"}
    id_ranges = [(8300, 8500), (9580, 9650), (32600, 32780), (39200, 39250), (66550, 66970)]

    rem_msgs = []
    for m in msgs:
        mid = int(m["id"])
        tags = set(m.get("tags") or [])
        cat = m.get("cat", "")
        in_range = any(lo <= mid <= hi for lo, hi in id_ranges)
        if not ((tags & target_tags) or (cat in target_cats) or in_range):
            rem_msgs.append(m)

    rem_msgs.sort(key=lambda x: int(x["id"]))
    non_noise = [m for m in rem_msgs if m.get("cat") != "NOISE" and str(m.get("text", "")).strip() != ""]

    out.append("")
    out.append(
        f"=== BLOQUE 3.2: MENSAJES NO-NOISE ENTRE LOS {len(rem_msgs)} RESTANTES DE `sowut-data.js` ({len(non_noise)} mensajes) ==="
    )
    for m in non_noise:
        txt = str(m.get("text", "")).replace("\n", " / ")
        rto = m.get("reply_to")
        rto_str = f" [reply_to #{rto.get('id')} {rto.get('from')}: {str(rto.get('text','')).replace(chr(10),' ')}]" if rto else ""
        out.append(f"#{m['id']} ({m.get('date','')}) [{m.get('cat','')}] {m.get('tags',[])}{rto_str} -> {txt}")

    return "\n".join(out)


def main():
    b1 = block1_inventory()
    b2_full, b2_con = block2_remaining_103_attempts()
    b3 = block3_sowut_audit()

    md_content = "\n\n".join([b1, b2_full, b3])
    out_md = BASE_DIR / "RESTO_HJ_ATTEMPTS_103_Y_ARCHIVOS.md"
    out_md.write_text(md_content, encoding="utf-8")

    con_content = "\n\n".join([b1, b2_con, b3])
    print(con_content)
    print(f"\n[OK] Escrito {out_md} ({len(md_content):,} chars)")


if __name__ == "__main__":
    main()
