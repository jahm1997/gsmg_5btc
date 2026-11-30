#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extraer_exp548_631_y_test_isomorfos.py
--------------------------------------
REGLA ESTRICTA: CERO barridos AES.
Genera TRAMO_FINAL_MAPA_EXP548_631.md con:
  - TAREA 2 (al inicio, e impresa en consola):
      1. Control nulo condicionado a los muros de 'b' (10.000 permutaciones por columna de dbbi).
      2. Busqueda exacta y parcial (>= 75%) de isomorfismos sobre los 42 pares (y 49 tokens)
         contra architect_full_monologue.txt, M91, Fases 1-3, texto.txt y hj_docs_WALKTHROUGH.md.
  - TAREA 1:
      Extraccion limpia a Markdown de MAPA_GSMG.html desde EXP 548 hasta el cierre de EXP 631.
"""

from __future__ import annotations

import collections
import html as html_mod
from html.parser import HTMLParser
import re
import time
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent


def load_dbbi_rows() -> list[str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    return [dbbi[r * 13:(r + 1) * 13] for r in range(7)]


def calc_ic_arr(tokens: list[str]) -> float:
    n = len(tokens)
    if n < 2:
        return 0.0
    cnt = collections.Counter(tokens)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def extract_pairs_row(row: str, single_pos: int) -> list[str]:
    if single_pos == 12:
        return [row[0:2], row[2:4], row[4:6], row[6:8], row[8:10], row[10:12]]
    if single_pos == 10:
        return [row[0:2], row[2:4], row[4:6], row[6:8], row[8:10], row[11:13]]
    if single_pos == 8:
        return [row[0:2], row[2:4], row[4:6], row[6:8], row[9:11], row[11:13]]
    raise ValueError(single_pos)


def run_null_control_column_walls(rows: list[str], n_sim: int = 10000, seed: int = 2026) -> list[str]:
    rng = np.random.default_rng(seed)
    mat_chars = np.array([list(r) for r in rows])  # (7, 13)

    ic_naive = np.empty(n_sim, dtype=np.float64)
    ic_fixed_10_10 = np.empty(n_sim, dtype=np.float64)
    ic_max_9 = np.empty(n_sim, dtype=np.float64)
    be_bf_fixed = np.empty(n_sim, dtype=np.int32)
    be_bf_max = np.empty(n_sim, dtype=np.int32)

    for s in range(n_sim):
        sim = mat_chars.copy()
        for c in range(13):
            rng.shuffle(sim[:, c])
        sim_rows = ["".join(sim[r]) for r in range(7)]

        # 1. Naive C00..C11
        p_naive = [sim_rows[r][c:c + 2] for r in range(7) for c in range(0, 12, 2)]
        ic_naive[s] = calc_ic_arr(p_naive)

        # Base F0..F4
        base_f04 = [p for r in range(5) for p in extract_pairs_row(sim_rows[r], 12)]

        # 2. Fixed (F5=10, F6=10)
        p_10_10 = base_f04 + extract_pairs_row(sim_rows[5], 10) + extract_pairs_row(sim_rows[6], 10)
        ic_fixed_10_10[s] = calc_ic_arr(p_10_10)
        be_bf_fixed[s] = sum(1 for x in p_10_10 if x in ("be", "bf"))

        # 3. Max sobre las 9 elecciones (F5 in {8,10,12}) x (F6 in {8,10,12})
        best_ic = 0.0
        best_bebf = 0
        for p5 in (8, 10, 12):
            r5 = extract_pairs_row(sim_rows[5], p5)
            for p6 in (8, 10, 12):
                cand = base_f04 + r5 + extract_pairs_row(sim_rows[6], p6)
                ic_c = calc_ic_arr(cand)
                if ic_c > best_ic:
                    best_ic = ic_c
                bb = sum(1 for x in cand if x in ("be", "bf"))
                if bb > best_bebf:
                    best_bebf = bb
        ic_max_9[s] = best_ic
        be_bf_max[s] = best_bebf

    def stats_row(label: str, arr: np.ndarray, obs: float) -> str:
        mu = float(np.mean(arr))
        sd = float(np.std(arr))
        z = (obs - mu) / sd if sd > 1e-12 else 0.0
        p95 = float(np.percentile(arr, 95))
        p99 = float(np.percentile(arr, 99))
        mx = float(np.max(arr))
        pval = float(np.mean(arr >= obs))
        return (
            f"| {label} | `{obs:.5f}` | `{mu:.5f}` | `{sd:.5f}` | `{p95:.5f}` | `{p99:.5f}` | `{mx:.5f}` | **{z:+.2f}** | `{pval:.4f}` |"
        )

    out = []
    out.append("### 2.1 Control Nulo Condicionado a los Muros de `'b'` (10.000 permutaciones intra-columna)\n")
    out.append("Cada simulación permuta independientemente las 7 letras dentro de cada columna `C00..C12`, preservando intactos los muros verticales de `'b'` en `C00`, `C04`, `C06`, `C10`:\n")
    out.append("| Régimen de alineación | `IC` observado | Media nula | Desv. Est. | P95 | P99 | Máx nulo | `Z-score` | `p-valor (IC >= obs)` |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    out.append(stats_row("Corte antiguo (`C00..C11` en todas las filas)", ic_naive, 0.05343))
    out.append(stats_row("Alineación fija `(F5=C10, F6=C10)`", ic_fixed_10_10, 0.06852))
    out.append(stats_row("Máximo tras elegir `(F5, F6) ∈ {8,10,12}²`", ic_max_9, 0.06852))
    out.append(
        f"\n- **Conteo de `(be + bf)` en 42 pares (observado = 15):** "
        f"Media nula bajo `(F5=C10, F6=C10)` = `{np.mean(be_bf_fixed):.2f}` (máx `{np.max(be_bf_fixed)}`, `p(>=15)={np.mean(be_bf_fixed >= 15):.4f}`) · "
        f"Máximo de 9 elecciones = `{np.mean(be_bf_max):.2f}` (máx `{np.max(be_bf_max)}`, `p(>=15)={np.mean(be_bf_max >= 15):.4f}`).\n"
    )
    return out


def hungarian_max_weight(mat: np.ndarray) -> int:
    """Algoritmo húngaro exacto para maximizar suma de asignación 1-a-1 en matriz entera (R x C, R <= C)."""
    r_n, c_n = mat.shape
    if r_n > c_n:
        mat = mat.T
        r_n, c_n = c_n, r_n
    max_val = int(mat.max())
    cost = max_val - mat
    # Algoritmo O(R^2 * C) estandar (Jonker-Volgenant / Kuhn-Munkres)
    u = [0] * (r_n + 1)
    v = [0] * (c_n + 1)
    p = [0] * (c_n + 1)
    way = [0] * (c_n + 1)
    INF = 10**9
    for i in range(1, r_n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (c_n + 1)
        used = [False] * (c_n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = 0
            row_c = cost[i0 - 1]
            for j in range(1, c_n + 1):
                if not used[j]:
                    cur = int(row_c[j - 1]) - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(c_n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    # Suma maxima original
    total = 0
    for j in range(1, c_n + 1):
        if p[j] != 0:
            total += int(mat[p[j] - 1, j - 1])
    return total


def spiral_indices(rows: int, cols: int) -> list[tuple[int, int]]:
    seen = [[False] * cols for _ in range(rows)]
    dr = [0, 1, 0, -1]
    dc = [1, 0, -1, 0]
    r = c = d = 0
    out = []
    for _ in range(rows * cols):
        out.append((r, c))
        seen[r][c] = True
        nr, nc = r + dr[d], c + dc[d]
        if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            r, c = r + dr[d], c + dc[d]
    return out


def canonical_vec(seq: list[str] | str) -> tuple[int, ...]:
    mp = {}
    out = []
    for x in seq:
        if x not in mp:
            mp[x] = len(mp)
        out.append(mp[x])
    return tuple(out)


def load_corpus_texts() -> dict[str, str]:
    corpus = {}
    mono = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip()
    corpus["architect_alpha"] = re.sub(r"[^A-Z]", "", mono.upper())

    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    corpus["M91"] = m91

    fases = (
        "theflowerblossomsthroughwhatseemstobeaconcretesurface "
        "causality "
        "causalitySafenetLunaHSM11110 "
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple "
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    )
    corpus["fases_1_32_alpha"] = re.sub(r"[^A-Z]", "", fases.upper())

    if (BASE_DIR / "texto.txt").exists():
        txt = (BASE_DIR / "texto.txt").read_text(encoding="utf-8", errors="ignore")
        corpus["texto_cosmic_spaced"] = re.sub(r"\s+", " ", txt.upper()).strip()
        corpus["texto_cosmic_alpha"] = re.sub(r"[^A-Z]", "", txt.upper())

    wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8", errors="ignore")
    corpus["walkthrough_spaced"] = re.sub(r"\s+", " ", wt.upper()).strip()
    corpus["walkthrough_alpha"] = re.sub(r"[^A-Z]", "", wt.upper())

    return corpus


def run_isomorphism_search(rows: list[str]) -> list[str]:
    # Construir secuencias candidatas de 42 pares (para F5=C08,F6=C10 y F5=C10,F6=C10) y 49 tokens
    seqs_42: dict[str, list[str]] = {}
    sp76 = spiral_indices(7, 6)
    sp77 = spiral_indices(7, 7)

    for f5p in (8, 10):
        f6p = 10
        p7x6 = [extract_pairs_row(rows[r], 12) for r in range(5)] + [
            extract_pairs_row(rows[5], f5p),
            extract_pairs_row(rows[6], f6p),
        ]
        tag = f"F5=C{f5p:02d}_F6=C10"
        by_row = [x for r in p7x6 for x in r]
        by_col = [p7x6[r][c] for c in range(6) for r in range(7)]
        by_spi = [p7x6[r][c] for r, c in sp76]
        seqs_42[f"7x6_filas_{tag}"] = by_row
        seqs_42[f"7x6_filas_rev_{tag}"] = by_row[::-1]
        seqs_42[f"7x6_cols_{tag}"] = by_col
        seqs_42[f"7x6_cols_rev_{tag}"] = by_col[::-1]
        seqs_42[f"7x6_espiral_{tag}"] = by_spi
        seqs_42[f"7x6_espiral_rev_{tag}"] = by_spi[::-1]

    # Tambien 7x7 de F5=C10, F6=C10
    seqs_49: dict[str, list[str]] = {}
    m7x7 = [extract_pairs_row(rows[r], 12) + [rows[r][12]] for r in range(5)]
    for r_idx in (5, 6):
        rw = rows[r_idx]
        m7x7.append([rw[0:2], rw[2:4], rw[4:6], rw[6:8], rw[8:10], rw[10], rw[11:13]])
    f49 = [x for r in m7x7 for x in r]
    c49 = [m7x7[r][c] for c in range(7) for r in range(7)]
    s49 = [m7x7[r][c] for r, c in sp77]
    seqs_49["7x7_filas"] = f49
    seqs_49["7x7_cols"] = c49
    seqs_49["7x7_espiral"] = s49

    corpus = load_corpus_texts()
    exact_hits = []
    best_matches = []  # (ratio, matches, L, seq_name, corp_name, window_str, be_space)

    # Pre-indexar tokens a enteros 0..U-1 para velocidad
    def scan_group(seq_dict: dict[str, list[str]], L: int):
        thresh = int(0.75 * L)
        prep = {}
        for sname, seq in seq_dict.items():
            uniq = list(dict.fromkeys(seq))
            idx_map = {t: i for i, t in enumerate(uniq)}
            arr = np.array([idx_map[t] for t in seq], dtype=np.int32)
            pos_by_tok = [np.where(arr == i)[0] for i in range(len(uniq))]
            be_idx = idx_map.get("be", -1)
            prep[sname] = (arr, len(uniq), pos_by_tok, canonical_vec(seq), be_idx)

        for cname, ctext in corpus.items():
            if len(ctext) < L:
                continue
            is_spaced = "spaced" in cname
            # Mapear caracteres del corpus a enteros
            c_arr = np.fromiter((ord(ch) for ch in ctext), dtype=np.int32)
            # Ventanas
            for w_start in range(0, len(ctext) - L + 1):
                win_str = ctext[w_start:w_start + L]
                win_arr = c_arr[w_start:w_start + L]
                # Cota superior rapida por cantidad de simbolos unicos o coincidencia exacta
                for sname, (s_arr, u_cnt, pos_by_tok, s_canon, be_idx) in prep.items():
                    if canonical_vec(win_str) == s_canon:
                        exact_hits.append((sname, cname, win_str))

                    # Cota superior rapida: para cada token, max frecuencia en sus posiciones
                    ub = 0
                    for idxs in pos_by_tok:
                        vals = win_arr[idxs]
                        if len(vals) == 1:
                            ub += 1
                        else:
                            _, cnts = np.unique(vals, return_counts=True)
                            ub += int(cnts.max())
                    if ub < thresh:
                        continue

                    # Evaluar asignacion exacta 1-a-1 (Hungaro)
                    w_uniq, w_inv = np.unique(win_arr, return_inverse=True)
                    mat = np.zeros((u_cnt, len(w_uniq)), dtype=np.int32)
                    np.add.at(mat, (s_arr, w_inv), 1)
                    score = hungarian_max_weight(mat)
                    if score >= thresh:
                        best_matches.append((score / L, score, L, sname, cname, win_str, False))

                    # Si es texto con espacios y tiene 'be', probar forzando be == ' '
                    if is_spaced and be_idx >= 0:
                        space_pos = np.where(w_uniq == 32)[0]
                        if len(space_pos) == 1:
                            sp_j = int(space_pos[0])
                            be_hits = int(mat[be_idx, sp_j])
                            sub_mat = np.delete(np.delete(mat, be_idx, axis=0), sp_j, axis=1)
                            score_sp = be_hits + (hungarian_max_weight(sub_mat) if sub_mat.size else 0)
                            if score_sp >= thresh:
                                best_matches.append((score_sp / L, score_sp, L, sname, cname, win_str, True))

    scan_group(seqs_42, 42)
    scan_group(seqs_49, 49)

    best_matches.sort(reverse=True)
    out = []
    out.append("### 2.2 Búsqueda Exacta y Parcial (`>= 75%`) de Isomorfismos en el Corpus del Puzzle\n")
    out.append(f"- **Corpus escaneado:** {', '.join(f'`{k}` ({len(v):,} chars)' for k, v in corpus.items())}")
    out.append(f"- **Isomorfismos exactos (100% biyección):** **{len(exact_hits)}**")
    if exact_hits:
        for sname, cname, wstr in exact_hits[:10]:
            out.append(f"  - `[EXACT]` `{sname}` en `{cname}`: `{wstr}`")

    out.append(f"- **Coincidencias parciales con asignación óptima 1-a-1 `>= 75%`:** **{len(best_matches)}**")
    if best_matches:
        out.append("\n| Coincidencia | Hits / L | Lectura `dbbi` | Corpus | `be=' '` | Ventana coincidente |")
        out.append("|---:|---:|---|---|---:|---|")
        for ratio, sc, l_val, sname, cname, wstr, bsp in best_matches[:15]:
            out.append(f"| **{ratio*100:.1f}%** | {sc}/{l_val} | `{sname}` | `{cname}` | {'Sí' if bsp else 'No'} | `{wstr}` |")
    else:
        out.append("  - *(Ninguna ventana de 42 o 49 caracteres en todo el corpus alcanza el 75% de coincidencia isomórfica 1-a-1).*")
    out.append("")
    return out


class MapaHTMLToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out = []
        self.in_table = False
        self.in_row = False
        self.row_cells = []
        self.cur_cell = []
        self.in_cell = False
        self.in_tag_stack = []

    def handle_starttag(self, tag, attrs):
        attrs_d = dict(attrs)
        self.in_tag_stack.append(tag)
        if tag == "div" and "c" in attrs_d.get("class", "").split():
            eid = attrs_d.get("id", "")
            self.out.append(f"\n---\n\n### [{eid}] ")
        elif tag == "div" and "law" in attrs_d.get("class", "").split():
            eid = attrs_d.get("id", "")
            self.out.append(f"\n---\n\n### [{eid}] ")
        elif tag == "table":
            self.in_table = True
            self.table_rows = []
        elif tag == "tr" and self.in_table:
            self.in_row = True
            self.row_cells = []
        elif tag in ("th", "td") and self.in_row:
            self.in_cell = True
            self.cur_cell = []
        elif tag == "code":
            (self.cur_cell if self.in_cell else self.out).append("`")
        elif tag in ("b", "strong"):
            (self.cur_cell if self.in_cell else self.out).append("**")
        elif tag in ("i", "em"):
            (self.cur_cell if self.in_cell else self.out).append("*")
        elif tag == "li":
            (self.cur_cell if self.in_cell else self.out).append("\n- ")
        elif tag == "br":
            (self.cur_cell if self.in_cell else self.out).append(" ")
        elif tag == "p":
            (self.cur_cell if self.in_cell else self.out).append("\n")

    def handle_endtag(self, tag):
        if self.in_tag_stack:
            self.in_tag_stack.pop()
        if tag == "code":
            (self.cur_cell if self.in_cell else self.out).append("`")
        elif tag in ("b", "strong"):
            (self.cur_cell if self.in_cell else self.out).append("**")
        elif tag in ("i", "em"):
            (self.cur_cell if self.in_cell else self.out).append("*")
        elif tag in ("th", "td") and self.in_cell:
            cell_txt = re.sub(r"\s+", " ", "".join(self.cur_cell)).strip()
            self.row_cells.append(cell_txt)
            self.in_cell = False
        elif tag == "tr" and self.in_row:
            if self.row_cells:
                self.table_rows.append(self.row_cells)
            self.in_row = False
        elif tag == "table" and self.in_table:
            if self.table_rows:
                ncols = max(len(r) for r in self.table_rows)
                self.out.append("\n")
                for idx, r in enumerate(self.table_rows):
                    padded = r + [""] * (ncols - len(r))
                    self.out.append("| " + " | ".join(padded) + " |\n")
                    if idx == 0:
                        self.out.append("|" + "---|" * ncols + "\n")
                self.out.append("\n")
            self.in_table = False
        elif tag == "div" and self.out and self.out[-1].startswith("\n---\n\n### ["):
            pass

    def handle_data(self, data):
        txt = html_mod.unescape(data)
        if self.in_cell:
            self.cur_cell.append(txt)
        else:
            self.out.append(txt)


def extract_mapa_548_631() -> str:
    lines = (BASE_DIR / "MAPA_GSMG.html").read_text(encoding="utf-8").splitlines(keepends=True)
    # EXP 548 empieza en L6296 (indice 6294 para incluir el <tr> previo), y cierre-metodologico-post-exp631 termina antes de exp700 (L11000)
    start_idx = 6293
    end_idx = 10999
    for i, ln in enumerate(lines):
        if "EXP 548" in ln:
            start_idx = max(0, i - 2)
            break
    for i, ln in enumerate(lines):
        if 'id="exp700"' in ln:
            end_idx = i
            break

    raw_html = "".join(lines[start_idx:end_idx])
    parser = MapaHTMLToMarkdown()
    parser.feed(raw_html)
    md = "".join(parser.out)
    # Limpiar exceso de saltos de linea
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def main() -> None:
    t0 = time.time()
    rows = load_dbbi_rows()

    t2_lines = []
    t2_lines.append("# TRAMO FINAL DEL MAPA (`EXP 548` – `EXP 631`) Y AUDITORÍA NULA / ISOMORFISMOS DE `dbbi`\n")
    t2_lines.append("Regla aplicada: **CERO barridos AES**.\n")
    t2_lines.append("\n---\n")
    t2_lines.append("## TAREA 2: CONTROL NULO DE MUROS `'b'` Y BÚSQUEDA DE ISOMORFISMOS (`dbbi` 42 Y 49)\n")
    t2_lines.extend(run_null_control_column_walls(rows, n_sim=10000, seed=2026))
    t2_lines.extend(run_isomorphism_search(rows))

    t2_text = "\n".join(t2_lines)
    print(t2_text)

    t1_text = extract_mapa_548_631()
    full_doc = (
        t2_text
        + "\n---\n\n## TAREA 1: EXTRACCIÓN ÍNTEGRA DE `MAPA_GSMG.html` (`EXP 548` HASTA `EXP 631`)\n\n"
        + t1_text
        + f"\n\n*(Generado en {time.time() - t0:.2f}s)*\n"
    )

    out_path = BASE_DIR / "TRAMO_FINAL_MAPA_EXP548_631.md"
    out_path.write_text(full_doc, encoding="utf-8")
    print(f"\n[OK] Escrito {out_path} ({len(full_doc):,} chars / {len(full_doc.splitlines()):,} lineas) en {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
