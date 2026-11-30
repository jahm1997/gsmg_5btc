#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extraer_sowut_endgame_context_y_fix_q82.py (EXP 643)
----------------------------------------------------
1. TAREA 1: Extrae de hj_content_sowut-data.js todas las conversaciones completas
   (ID, Fecha, Cat, Tags, reply_to, texto de Jrk, replies, note) de los temas abiertos
   (tags SAL/COS/DOOR/PRIMES/ZERO/HINT2020/HINT2023/HINT2026/KEY/P0, cat HINT/CONFIRM,
   o rangos clave de 2023-2026).
2. TAREA 2: Extrae de hj_docs_WALKTHROUGH.md los tramos L1..750 y L1082..1275 en
   WALKTHROUGH_TRAMOS_F0_F1_F21_F3.md e imprime en consola L259..324 y L609..750.
3. TAREA 3: Corrige el bug Q=32 -> Q=82 (y 28, 281234567890, qwertyuiop) del EXP 642
   en # X 2 S H 4 Y 0 Q B 15 # y evalua en gsmg_oracle.py contra los 4 candados.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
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


def task1_sowut_conversations() -> tuple[str, list[dict]]:
    raw = (BASE_DIR / "hj_content_sowut-data.js").read_text(encoding="utf-8")
    idx = raw.find("{")
    data, _ = json.JSONDecoder().raw_decode(raw, idx)
    msgs = data["messages"]

    target_tags = {"SAL", "COS", "DOOR", "PRIMES", "ZERO", "HINT2020", "HINT2023", "HINT2026", "KEY", "P0"}
    target_cats = {"HINT", "CONFIRM"}
    id_ranges = [(8300, 8500), (9580, 9650), (32600, 32780), (39200, 39250), (66550, 66970)]

    selected = []
    for m in msgs:
        mid = int(m["id"])
        tags = set(m.get("tags") or [])
        cat = m.get("cat", "")
        in_range = any(lo <= mid <= hi for lo, hi in id_ranges)
        if (tags & target_tags) or (cat in target_cats) or in_range:
            selected.append(m)

    selected.sort(key=lambda x: int(x["id"]))
    out = [
        f"## TAREA 1: CONVERSACIONES COMPLETAS DE `hj_content_sowut-data.js` ({len(selected)} mensajes de {len(msgs)})\n",
    ]
    for m in selected:
        mid = m["id"]
        dt = m.get("date", "")
        cat = m.get("cat", "")
        tags = m.get("tags", [])
        txt = m.get("text", "").replace("\n", " / ")
        note = m.get("note", "")
        rto = m.get("reply_to")
        reps = m.get("replies", [])

        out.append(f"### `#{mid}` · {dt} · `{cat}` · tags=`{tags}`")
        if rto:
            out.append(f"- **Responde a (`#{rto.get('id')}` {rto.get('handle')}):** {rto.get('text', '').replace(chr(10), ' ')}")
        out.append(f"- **Jrk (@SoWut):** {txt if txt else '(media/sticker)'}")
        if reps:
            rep_strs = [f"`#{r.get('id')}` {r.get('handle')}: {r.get('text', '').replace(chr(10), ' ')}" for r in reps]
            out.append(f"- **Respuestas:** " + " | ".join(rep_strs))
        if note:
            out.append(f"- *Nota:* {note}")
        out.append("")

    return "\n".join(out), selected


def task2_walkthrough_tramos() -> tuple[str, str]:
    lines = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()
    tr1 = "\n".join(lines[0:750])      # L1..L750
    tr2 = "\n".join(lines[1081:1275])  # L1082..L1275

    doc = (
        "# WALKTHROUGH TRAMOS RESTANTES (`L1–L750` Y `L1082–L1275`)\n\n"
        "## TRAMO 1: `L1–L750` (Fase 0, Fase 1 e inicio de Fase 2)\n\n"
        + tr1
        + "\n\n---\n\n## TRAMO 2: `L1082–L1275` (Fase 3)\n\n"
        + tr2
        + "\n"
    )
    (BASE_DIR / "WALKTHROUGH_TRAMOS_F0_F1_F21_F3.md").write_text(doc, encoding="utf-8")

    # Para consola: L259..L324 y L609..L750
    console_sec = (
        "## TAREA 2 (CONSOLA): `hj_docs_WALKTHROUGH.md` `L259–L324` Y `L609–L750`\n\n"
        "### L259–L324 (Fase 0: `matrixsumlist`, `blue/yellow`, `rabbit/QR`, `Roses are White`)\n"
        + "\n".join(lines[258:324])
        + "\n\n### L609–L750 (Inicio de Fase 2)\n"
        + "\n".join(lines[608:750])
        + "\n"
    )
    return console_sec, doc


def task3_fix_q82() -> str:
    Q_vals = ["82", "28", "281234567890", "qwertyuiop"]
    B_vals = ["25", "-16", "16", "-36", "36", "4i"]
    H_vals = ["42", "-42"]
    S_val = "32"

    cands_str: set[str] = set()
    samples = []

    for q, b, h in itertools.product(Q_vals, B_vals, H_vals):
        fwd = f"# X 2 {S_val} {h} 4 Y 0 {q} {b} 15 #"
        rev = f"# 51 {b} {q} 0 Y 4 {h} {S_val} 2 X #"
        # Invertido digito a digito si q=82, b=25 -> # 51 52 28 0 Y 4 24 23 2 X #
        rev_dig = f"# 51 {b[::-1]} {q[::-1]} 0 Y 4 {h[::-1]} {S_val[::-1]} 2 X #"

        for tpl in (fwd, rev, rev_dig):
            cands_str.add(tpl)
            cands_str.add(tpl.replace("#", "").strip())
            cands_str.add(tpl.replace(" ", ""))
            cands_str.add(tpl.replace("#", "").replace(" ", ""))

        if q == "82" and b in ("25", "-16") and h in ("42", "-42"):
            samples.append((q, b, h, fwd, rev, rev_dig))

    # Cruces con piezas de Fase 3.2 y SalPhaseIon
    cross_pieces = [
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        "ciaobellao",
        M91,
        "479484",
        "6108766549978798108108736759668",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
    ]
    core_tpls = [
        "# X 2 32 42 4 Y 0 82 25 15 #",
        "# 51 52 28 0 Y 4 24 23 2 X #",
        "# X 2 32 -42 4 Y 0 82 -16 15 #",
        "# 51 -16 82 0 Y 4 -42 32 2 X #",
        "5152280Y424232X",
        "51 52 28 0 Y 4 24 23 2 X",
    ]
    for ct in core_tpls:
        for cp in cross_pieces:
            cands_str.add(ct + cp)
            cands_str.add(cp + ct)
            cands_str.add(ct + " " + cp)
            cands_str.add(cp + " " + ct)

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

    out = [
        "## TAREA 3: CORRECCIÓN `Q=82` (Y `28`, `qwertyuiop`) EN `# X 2 S H 4 Y 0 Q B 15 #`\n",
        "**Muestra de cadenas generadas (`Q=82`, `S=32`):**",
    ]
    for q, b, h, fwd, rev, rdig in samples:
        out.append(f"- `(Q={q}, B={b}, H={h})`:")
        out.append(f"  - `fwd`: `{fwd}`")
        out.append(f"  - `rev`: `{rev}` | `rev_dig`: `{rdig}`")
    out.append("\n**Evaluación en `gsmg_oracle.py`:**")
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
    t1_txt, selected = task1_sowut_conversations()
    t2_console, _ = task2_walkthrough_tramos()
    t3_txt = task3_fix_q82()

    full_md = (
        "# CONVERSACIONES ENDGAME (`sowut-data.js`) Y CORRECCIÓN `Q=82` (`EXP 643`)\n\n"
        + t1_txt
        + "\n---\n\n"
        + t3_txt
        + f"\n*(Completado en {time.time() - t0:.2f}s)*\n"
    )
    out_path = BASE_DIR / "SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md"
    out_path.write_text(full_md, encoding="utf-8")

    # Imprimir en consola resumen de TAREA 1 (en especial 2021-2026 con reply_to), TAREA 2 y TAREA 3
    print(f"=== TAREA 1: {len(selected)} MENSAJES EXTRAIDOS DE sowut-data.js (mostrando 2021-2026) ===")
    for m in selected:
        if m.get("date", "") >= "2021-01-01":
            rto = m.get("reply_to")
            rto_s = f" [reply_to #{rto.get('id')} {rto.get('handle')}: {rto.get('text', '').replace(chr(10), ' ')[:120]}]" if rto else ""
            print(f"#{m['id']} ({m['date']}) [{m.get('cat')}] {m.get('tags')}{rto_s}\n  Jrk: {m.get('text', '').replace(chr(10), ' ')}")
    print("\n" + "=" * 80)
    print(t2_console)
    print("=" * 80)
    print(t3_txt)
    print(f"[OK] Escrito {out_path} ({len(full_md):,} chars) y WALKTHROUGH_TRAMOS_F0_F1_F21_F3.md en {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
