#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 649: Auditoría quirúrgica de los 3 frentes abiertos (CERO fuerza bruta):
- FRENTE A: Predicciones falsables de dbbi (7x13 off-by-one + checksum singles) y faed (gaps de 'g' + no-g lags).
- FRENTE B: Búsqueda forense en el repo de 'gnomad', 'barrystyle', y auditoría PNG (chunks/IEND/paleta) de las tarjetas de theseedisplanted.
- FRENTE C: Anatomía exacta de la tubería 2019 (shabef + ourfirsthintisyourlastcommand + H1 + enter + H2 + shabefanstoo).
"""
from __future__ import annotations

import json
import math
import struct
import zlib
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def frente_a_dbbi_faed() -> str:
    bloques = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]

    out = [
        "=== FRENTE A: PREDICCIONES FALSABLES DE `dbbi` (7×13) Y `faed` (`g=107`) ===",
        "",
        "--- A.1 `dbbi` (91 = 7×13) y `7×7` alineado (F5, F6 desplazados) ---",
    ]
    rows = [dbbi[i * 13 : (i + 1) * 13] for i in range(7)]
    for idx, r in enumerate(rows):
        pairs = [r[j : j + 2] for j in range(0, 12, 2)]
        out.append(f"F{idx}: {r} | pares={pairs} | single={r[12]}")

    # Aligned 7x7: F0..F4 standard (0..11, single at 12), F5 & F6 shifted by +1 (single at 0, pairs 1..12)
    aligned_rows = []
    for idx, r in enumerate(rows):
        if idx < 5:
            pairs = [r[j : j + 2] for j in range(0, 12, 2)]
            single = r[12]
        else:
            single = r[0]
            pairs = [r[j : j + 2] for j in range(1, 13, 2)]
        aligned_rows.append((idx, pairs, single))

    out.append("\nVerificación checksum de `single` vs 12 dígitos de la fila (a=1..9 y a=0..8):")
    for idx, pairs, single in aligned_rows:
        p12 = "".join(pairs)
        d19 = [ord(c) - ord("a") + 1 for c in p12]
        d08 = [ord(c) - ord("a") for c in p12]
        s19 = ord(single) - ord("a") + 1
        s08 = ord(single) - ord("a")
        pvals_b9 = [9 * (ord(p[0]) - ord("a")) + (ord(p[1]) - ord("a")) for p in pairs]
        pvals_b10 = [10 * (ord(p[0]) - ord("a") + 1) + (ord(p[1]) - ord("a") + 1) for p in pairs]
        out.append(
            f"F{idx} single='{single}'({s19}/{s08}): "
            f"sum19%9={sum(d19)%9}, sum19%10={sum(d19)%10}, sum08%9={sum(d08)%9}, "
            f"xor08={eval('^'.join(map(str,d08)))}, sum_pB9%9={sum(pvals_b9)%9}, sum_pB10%9={sum(pvals_b10)%9}"
        )

    all_pairs = [p for _, ps, _ in aligned_rows for p in ps]
    pair_counts = Counter(all_pairs)
    out.append(f"\nTotal pares alineados: {len(all_pairs)} | Pares únicos: {len(pair_counts)} / 81 posibles")
    out.append(f"Top 10 pares: {pair_counts.most_common(10)}")
    b9_vals = sorted({9 * (ord(p[0]) - ord("a")) + (ord(p[1]) - ord("a")) for p in all_pairs})
    out.append(f"Valores Base-9 (0..80) únicos ({len(b9_vals)}): {b9_vals}")

    # A.2 faed 'g' gap distribution
    out.append("\n--- A.2 `faed` (570): Distribución de huecos (gaps) entre `'g'` (107 ocurrencias) ---")
    g_pos = [i for i, ch in enumerate(faed) if ch == "g"]
    gaps = [g_pos[i + 1] - g_pos[i] - 1 for i in range(len(g_pos) - 1)]
    p_g = len(g_pos) / len(faed)
    mean_gap = sum(gaps) / len(gaps)
    exp_mean_geom = (1.0 - p_g) / p_g
    gap_hist = Counter(gaps)
    out.append(
        f"Total 'g'={len(g_pos)} (p={p_g:.4f}) | Gaps={len(gaps)} | Media obs={mean_gap:.3f} vs Geométrica esp={exp_mean_geom:.3f} | Max gap={max(gaps)}"
    )
    out.append("Gap | Obs | Esp(Geom) | Obs-Esp")
    for k in range(0, 13):
        obs = gap_hist.get(k, 0)
        esp = len(gaps) * ((1.0 - p_g) ** k) * p_g
        out.append(f"{k:3d} | {obs:3d} | {esp:9.2f} | {obs - esp:+7.2f}")
    obs_ge13 = sum(v for k, v in gap_hist.items() if k >= 13)
    esp_ge13 = len(gaps) * ((1.0 - p_g) ** 13)
    out.append(f">=13| {obs_ge13:3d} | {esp_ge13:9.2f} | {obs_ge13 - esp_ge13:+7.2f}")

    # Autocorrelation of g-indicator for lags 1..30
    g_vec = [1 if ch == "g" else 0 for ch in faed]
    mu = sum(g_vec) / len(g_vec)
    var = sum((x - mu) ** 2 for x in g_vec)
    lag_corrs = []
    for d in range(1, 31):
        cov = sum((g_vec[i] - mu) * (g_vec[i + d] - mu) for i in range(len(g_vec) - d))
        r = cov / var
        z = r * math.sqrt(len(g_vec) - d)
        lag_corrs.append((d, r, z))
    top_g_lags = sorted(lag_corrs, key=lambda x: abs(x[2]), reverse=True)[:5]
    out.append(f"Top 5 lags de autocorrelación del vector `'g'` (d=1..30): {[(d, round(r,3), round(z,2)) for d,r,z in top_g_lags]}")

    # Removing 'g' (463 chars): check IC_pair at lags 1..250
    faed_no_g = "".join(ch for ch in faed if ch != "g")
    out.append(f"\n`faed` sin `'g'` (len={len(faed_no_g)}): histograma = {dict(sorted(Counter(faed_no_g).items()))}")
    ic_lags = []
    for d in range(1, 230):
        n_d = len(faed_no_g) - d
        if n_d < 50:
            continue
        pairs_d = [(faed_no_g[i], faed_no_g[i + d]) for i in range(n_d)]
        c_d = Counter(pairs_d)
        ic_pair = sum(v * (v - 1) for v in c_d.values()) / (n_d * (n_d - 1))
        ic_lags.append((ic_pair, d, n_d))
    ic_lags.sort(reverse=True)
    out.append(f"Top 5 lags por `IC_pair` en `faed_no_g` (esperado 8 símbolos uniforme ~1/64=0.0156): {[(d, round(ic,5), n_d) for ic, d, n_d in ic_lags[:5]]}")

    return "\n".join(out)


def inspect_png_file(p: Path) -> str:
    data = p.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return f"{p.name}: NO es PNG válido"
    pos = 8
    chunks = []
    w = h = bit_depth = color_type = None
    text_chunks = []
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8].decode("latin1", errors="replace")
        cdata = data[pos + 8 : pos + 8 + length]
        chunks.append((ctype, length))
        if ctype == "IHDR" and length >= 10:
            w, h, bit_depth, color_type = struct.unpack(">IIBB", cdata[:10])
        elif ctype in ("tEXt", "iTXt", "zTXt", "eXIf"):
            if ctype == "zTXt":
                try:
                    k, rest = cdata.split(b"\x00", 1)
                    val = zlib.decompress(rest[1:]).decode("latin1", errors="replace")
                    text_chunks.append(f"{ctype}:{k.decode('latin1')}={val[:120]}")
                except Exception as exc:
                    text_chunks.append(f"{ctype}:err({exc})")
            else:
                text_chunks.append(f"{ctype}:{cdata[:120]!r}")
        pos += 12 + length
        if ctype == "IEND":
            break
    trailing = len(data) - pos
    chunk_summary = Counter(c for c, _ in chunks)
    return (
        f"- `{p.name}` ({len(data):,} B): {w}×{h}, depth={bit_depth}, color={color_type}, "
        f"chunks={dict(chunk_summary)}, trailing_after_IEND={trailing} B, text_meta={text_chunks}"
    )


def frente_b_repo_forensics() -> str:
    out = ["=== FRENTE B: RASTREO DE `gnomad`, `barrystyle` Y AUDITORÍA DE PNGs ==="]
    search_terms = ("gnomad", "barrystyle", "theseedisplanted", "black_banking")
    exts = {".md", ".js", ".json", ".txt", ".html"}

    hits_by_term: dict[str, list[str]] = {t: [] for t in search_terms}
    for p in sorted(BASE_DIR.iterdir()):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        if p.name in ("MAPA_GSMG.html", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "TRAMO_FINAL_MAPA_EXP548_631.md"):
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        for ln, line in enumerate(lines, 1):
            low = line.lower()
            for t in ("gnomad", "barrystyle", "black_banking"):
                if t in low:
                    snippet = line.strip()
                    if len(snippet) > 180:
                        snippet = snippet[:177] + "..."
                    hits_by_term[t].append(f"  - `{p.name}` L{ln}: {snippet}")

    for t in ("gnomad", "barrystyle", "black_banking"):
        out.append(f"\n--- Coincidencias para `{t}` ({len(hits_by_term[t])}) ---")
        out.extend(hits_by_term[t][:35])

    out.append("\n--- Auditoría forense de PNGs en `puzzles/gsmg_5btc/` ---")
    pngs = sorted(BASE_DIR.glob("*.png"))
    for p in pngs:
        if p.name.startswith(("img_", "extracted_img_", "puzzle", "qr_", "bunny_", "rabbit_")):
            out.append(inspect_png_file(p))

    return "\n".join(out)


def frente_c_soup_2019_anatomy() -> str:
    out = ["=== FRENTE C: ANATOMÍA DE LA TUBERÍA 2019 EN `sopa_salphaseion_cruda.txt` ==="]
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8")
    compact = "".join(raw_soup.split())
    out.append(f"Longitud cruda (con espacios): {len(raw_soup)} | Compacta (sin espacios): {len(compact)}")
    out.append(f"Segmento P3[860:959] (len={959-860}): `{compact[860:959]}`")
    out.append(f"  - P3[:6]    = `{compact[860:866]}`")
    out.append(f"  - P3[6:35]  = `{compact[866:895]}`")
    out.append(f"  - Bisagra f = `{compact[865:895]}` (`fourfirsthintisyourlastcommand`)")
    out.append(f"  - H1 (64B)  = `{compact[895:959]}`")
    out.append(f"Segmento abba2[959:999] (40B) = `{compact[959:999]}` -> `enter`")
    out.append(f"Segmento P4[999:1075] (len={1075-999}): `{compact[999:1075]}`")
    out.append(f"  - H2 (64B)  = `{compact[999:1063]}`")
    out.append(f"  - Cola (12B)= `{compact[1063:1075]}` (`shabefanstoo`)")

    # Decode H1+H2 Base64
    import base64

    b64_full = compact[895:959] + compact[999:1063]
    ct_bytes = base64.b64decode(b64_full)
    out.append(f"Base64 `H1+H2` (128 chars) -> {len(ct_bytes)} bytes: header=`{ct_bytes[:8]}`, salt=`{ct_bytes[8:16].hex()}`, ct_len={len(ct_bytes[16:])} B")

    # Compare with ct_salphaseion.txt
    b64_file = "".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split())
    out.append(f"Coincidencia exacta H1+H2 == ct_salphaseion.txt: {b64_full == b64_file}")
    return "\n".join(out)


def main():
    a = frente_a_dbbi_faed()
    b = frente_b_repo_forensics()
    c = frente_c_soup_2019_anatomy()

    full = "\n\n".join([a, b, c])
    out_md = BASE_DIR / "AUDITORIA_FRENTES_ABIERTOS_ABC.md"
    out_md.write_text(full, encoding="utf-8")
    print(full)
    print(f"\n[OK] Escrito {out_md} ({len(full):,} chars)")


if __name__ == "__main__":
    main()
