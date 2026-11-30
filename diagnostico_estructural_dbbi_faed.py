#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
diagnostico_estructural_dbbi_faed.py
------------------------------------
Criptoanálisis estructural puro (CERO barridos AES) sobre dbbi (91 chars) y faed (570 chars).
Genera DIAGNÓSTICO_DBBI_FAED_LAG_Y_MATRIZ.md e imprime los 4 análisis en consola:
  1. Escaneo de Memoria (MI, Chi2 9x9, IC_pair y Z-score vs 1.000 permutaciones) en todos los lags.
  2. Radiografía visual de la matriz 7x13 de dbbi + 8x13 de abba1 (matrixsumlist) + sumas Génesis.
  3. Prueba de Des-fraccionamiento clásico (Bifid / Polybius sin '0' / Trifid) por períodos.
  4. Relación entre los 24 primos <= 91 (yellowblueprimes) y dbbi (91) en 1-based y 0-based.
"""

from __future__ import annotations

import collections
import math
import time
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent

GENESIS_ROW_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
GENESIS_COL_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
MATRIXSUMLIST = "matrixsumlist"


def load_sopa() -> tuple[str, str, str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    abba1 = sopa[91:195]
    faed = sopa[195:765]
    assert len(dbbi) == 91 and len(abba1) == 104 and len(faed) == 570
    return dbbi, abba1, faed


def to_idx_arr(s: str) -> np.ndarray:
    return np.array([ord(c) - ord("a") for c in s], dtype=np.int32)


def lag_metrics(arr: np.ndarray, d: int) -> tuple[float, float, float]:
    """Calcula (MI_bits, chi2, IC_pair) para pares (arr[:-d], arr[d:])."""
    x = arr[:-d]
    y = arr[d:]
    n = len(x)
    if n < 2:
        return 0.0, 0.0, 0.0
    pairs = x * 9 + y
    counts = np.bincount(pairs, minlength=81).reshape(9, 9)

    # IC_pair
    flat = counts.ravel()
    ic_pair = float(np.sum(flat * (flat - 1))) / (n * (n - 1))

    # MI y Chi2
    rx = counts.sum(axis=1, keepdims=True)
    cy = counts.sum(axis=0, keepdims=True)
    exp = (rx * cy) / n

    mask = counts > 0
    mi = float(np.sum((counts[mask] / n) * np.log2((counts[mask] * n) / (rx * cy)[mask])))

    mask_e = exp > 0
    chi2 = float(np.sum(((counts[mask_e] - exp[mask_e]) ** 2) / exp[mask_e]))
    return mi, chi2, ic_pair


def scan_lags(name: str, s: str, max_d: int, n_perm: int = 1000, seed: int = 42, highlight_ds: list[int] | None = None) -> list[dict]:
    arr = to_idx_arr(s)
    rng = np.random.default_rng(seed)

    # Pre-generar n_perm permutaciones una sola vez para velocidad y consistencia
    perms = np.empty((n_perm, len(arr)), dtype=np.int32)
    for k in range(n_perm):
        perms[k] = rng.permutation(arr)

    rows = []
    for d in range(1, max_d + 1):
        mi, chi2, icp = lag_metrics(arr, d)

        # Permutaciones vectorizadas para d
        px = perms[:, :-d]
        py = perms[:, d:]
        n = px.shape[1]
        ppairs = px * 9 + py  # (n_perm, n)

        # Calcular MI y IC_pair en batch usando bincount por fila
        # Para rapidez, calculamos matriz 81 columnas
        mi_p = np.empty(n_perm, dtype=np.float64)
        chi_p = np.empty(n_perm, dtype=np.float64)
        ic_p = np.empty(n_perm, dtype=np.float64)
        for k in range(n_perm):
            cnt = np.bincount(ppairs[k], minlength=81)
            ic_p[k] = np.sum(cnt * (cnt - 1)) / (n * (n - 1))
            mat = cnt.reshape(9, 9)
            rx = mat.sum(axis=1, keepdims=True)
            cy = mat.sum(axis=0, keepdims=True)
            exp = (rx * cy) / n
            m = mat > 0
            mi_p[k] = np.sum((mat[m] / n) * np.log2((mat[m] * n) / (rx * cy)[m]))
            me = exp > 0
            chi_p[k] = np.sum(((mat[me] - exp[me]) ** 2) / exp[me])

        def z(val, sample):
            std = float(np.std(sample))
            return (val - float(np.mean(sample))) / std if std > 1e-12 else 0.0

        rows.append({
            "d": d,
            "n_pairs": n,
            "mi": mi,
            "z_mi": z(mi, mi_p),
            "chi2": chi2,
            "z_chi2": z(chi2, chi_p),
            "ic_pair": icp,
            "z_ic": z(icp, ic_p),
        })

    return rows


def format_lag_table(title: str, rows: list[dict], top_n: int = 15, extra_ds: list[int] | None = None) -> list[str]:
    out = [f"### {title}\n"]
    by_z = sorted(rows, key=lambda r: r["z_mi"], reverse=True)[:top_n]
    out.append(f"**Top {top_n} lags por Z-score de Información Mutua `MI(d)` (vs 1.000 permutaciones):**\n")
    out.append("| Lag `d` | Pares `N` | `MI` (bits) | `Z(MI)` | `Chi2` (9×9) | `Z(Chi2)` | `IC_pair` | `Z(IC_pair)` |")
    out.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in by_z:
        out.append(
            f"| {r['d']} | {r['n_pairs']} | {r['mi']:.4f} | **{r['z_mi']:+.2f}** | "
            f"{r['chi2']:.2f} | {r['z_chi2']:+.2f} | {r['ic_pair']:.5f} | {r['z_ic']:+.2f} |"
        )

    if extra_ds:
        by_d = {r["d"]: r for r in rows}
        out.append("\n**Lags estructurales específicos (divisores / pasos de rejilla / d=1):**\n")
        out.append("| Lag `d` | Pares `N` | `MI` (bits) | `Z(MI)` | `Chi2` (9×9) | `Z(Chi2)` | `IC_pair` | `Z(IC_pair)` |")
        out.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
        for d in extra_ds:
            if d in by_d:
                r = by_d[d]
                out.append(
                    f"| {r['d']} | {r['n_pairs']} | {r['mi']:.4f} | **{r['z_mi']:+.2f}** | "
                    f"{r['chi2']:.2f} | {r['z_chi2']:+.2f} | {r['ic_pair']:.5f} | {r['z_ic']:+.2f} |"
                )
    out.append("")
    return out


def analyze_matrix_xray(dbbi: str, abba1: str) -> list[str]:
    out = ["## 2. RADIOGRAFÍA VISUAL DE LA MATRIZ `7 × 13` DE `dbbi` + `8 × 13` DE `abba1`\n"]

    # Decodificar abba1 (a=0, b=1 -> 13 bytes ASCII = matrixsumlist)
    bits = "".join("0" if c == "a" else "1" for c in abba1)
    decoded_abba1 = "".join(chr(int(bits[i:i+8], 2)) for i in range(0, 104, 8))
    out.append(f"- **`abba1` (104 bits, `a=0, b=1`) decodificado en 13 bytes:** `{decoded_abba1}`")
    out.append(f"- **Alineación `dbbi` (`7 × 13 = 91`) + `abba1` (`8 × 13 = 104`) = `15 × 13 = 195`:**\n")

    # Construir tabla alineada por columnas C00..C12
    cols_header = " | ".join(f"C{c:02d}" for c in range(13))
    out.append(f"| Fila / Metadato | {cols_header} | Suma Fila |")
    out.append("|---|" + "---:|" * 13 + "---:|")

    # Metadatos por columna
    out.append("| `matrixsumlist` | " + " | ".join(f"`{ch}`" for ch in MATRIXSUMLIST) + " | — |")
    a1z26 = [ord(ch) - ord("a") + 1 for ch in MATRIXSUMLIST]
    out.append("| `A1Z26(msl)` | " + " | ".join(str(x) for x in a1z26) + f" | {sum(a1z26)} |")
    out.append("| `Genesis RowSums[0..12]` | " + " | ".join(str(x) for x in GENESIS_ROW_SUMS[:13]) + f" | {sum(GENESIS_ROW_SUMS[:13])} (+9={sum(GENESIS_ROW_SUMS)}) |")
    out.append("| `Genesis ColSums[0..12]` | " + " | ".join(str(x) for x in GENESIS_COL_SUMS[:13]) + f" | {sum(GENESIS_COL_SUMS[:13])} (+8={sum(GENESIS_COL_SUMS)}) |")

    # 7 filas de dbbi en letras y numeros 1..9
    col_sums_1_9 = [0] * 13
    col_sums_0_8 = [0] * 13
    for r in range(7):
        row_str = dbbi[r*13:(r+1)*13]
        vals_1_9 = [ord(ch) - ord("a") + 1 for ch in row_str]
        vals_0_8 = [ord(ch) - ord("a") for ch in row_str]
        for c in range(13):
            col_sums_1_9[c] += vals_1_9[c]
            col_sums_0_8[c] += vals_0_8[c]
        cells = [f"`{ch}`({v})" for ch, v in zip(row_str, vals_1_9)]
        out.append(f"| `dbbi` F{r} | " + " | ".join(cells) + f" | **{sum(vals_1_9)}** |")

    out.append("| **Suma Col `dbbi` (1..9)** | " + " | ".join(f"**{x}**" for x in col_sums_1_9) + f" | **{sum(col_sums_1_9)}** |")
    out.append("| **Suma Col `dbbi` (0..8)** | " + " | ".join(f"{x}" for x in col_sums_0_8) + f" | {sum(col_sums_0_8)} |")

    # Conteo de 'b' por columna
    b_counts = [sum(1 for r in range(7) if dbbi[r*13 + c] == "b") for c in range(13)]
    out.append("| **Conteo de `'b'` en col** | " + " | ".join(f"**{x}**" if x >= 3 else str(x) for x in b_counts) + f" | {sum(b_counts)} |")

    # Operaciones columna a columna con matrixsumlist (A1Z26)
    out.append("\n### Pruebas de nivelación columna a columna con `matrixsumlist` (`A1Z26` y `ASCII`):\n")
    ops = {
        "(dbbi_1_9 - A1Z26) mod 9": lambda v1, v0, az, ac: (v1 - az) % 9,
        "(dbbi_0_8 - A1Z26) mod 9": lambda v1, v0, az, ac: (v0 - az) % 9,
        "(dbbi_1_9 + A1Z26) mod 9": lambda v1, v0, az, ac: (v1 + az) % 9,
        "(dbbi_0_8 + A1Z26) mod 9": lambda v1, v0, az, ac: (v0 + az) % 9,
        "dbbi_0_8 XOR (A1Z26 % 9)": lambda v1, v0, az, ac: v0 ^ (az % 9),
        "(dbbi_1_9 - ASCII) mod 9": lambda v1, v0, az, ac: (v1 - ac) % 9,
        "(dbbi_1_9 XOR A1Z26) mod 2": lambda v1, v0, az, ac: (v1 ^ az) % 2,
    }
    out.append("| Operación por columna (`C00..C12`) | IC unigrama resultante | Min..Max | Primeros 26 valores |")
    out.append("|---|---:|---|---|")
    for op_name, fn in ops.items():
        res = []
        for idx, ch in enumerate(dbbi):
            c = idx % 13
            v1 = ord(ch) - ord("a") + 1
            v0 = v1 - 1
            az = a1z26[c]
            ac = ord(MATRIXSUMLIST[c])
            res.append(fn(v1, v0, az, ac))
        cnt = collections.Counter(res)
        n = len(res)
        ic = sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))
        out.append(f"| `{op_name}` | `{ic:.5f}` | `{min(res)}..{max(res)}` | `{''.join(str(x) for x in res[:26])}` |")
    out.append("")
    return out


def pair_ic(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    if n < 2:
        return 0.0
    cnt = collections.Counter(pairs)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def de_fractionate_bifid(s: str, period: int) -> list[tuple[str, str]]:
    pairs = []
    for start in range(0, len(s), 2 * period):
        blk = s[start:start + 2 * period]
        half = len(blk) // 2
        if half == 0:
            continue
        r = blk[:half]
        c = blk[half:2 * half]
        pairs.extend(zip(r, c))
    return pairs


def de_fractionate_trifid(s: str, period: int) -> list[tuple[str, str, str]]:
    trips = []
    for start in range(0, len(s), 3 * period):
        blk = s[start:start + 3 * period]
        third = len(blk) // 3
        if third == 0:
            continue
        c1 = blk[:third]
        c2 = blk[third:2 * third]
        c3 = blk[2 * third:3 * third]
        trips.extend(zip(c1, c2, c3))
    return trips


def analyze_defractionation(dbbi: str, faed: str) -> list[str]:
    out = ["## 3. PRUEBA DE DES-FRACCIONAMIENTO CLÁSICO (BIFID / TRIFID / POLYBIUS SIN '0')\n"]

    # A) dbbi (91 chars) — periodos 1..45 (incluyendo global N=45)
    res_dbbi = []
    for p in range(1, 46):
        prs = de_fractionate_bifid(dbbi, p)
        res_dbbi.append((pair_ic(prs), p, len(prs), "dbbi completa (91)"))

    # B) dbbi sin 'b' (70 chars -> 35 pares)
    dbbi_nob = dbbi.replace("b", "")
    for p in range(1, len(dbbi_nob) // 2 + 1):
        prs = de_fractionate_bifid(dbbi_nob, p)
        res_dbbi.append((pair_ic(prs), p, len(prs), f"dbbi sin 'b' ({len(dbbi_nob)})"))

    res_dbbi.sort(reverse=True)
    out.append("### 3.1 `dbbi` — Top 15 configuraciones Bifid / Polybius des-intercaladas por `IC_pares`:\n")
    out.append("*(Referencia aleatoria uniforme 9×9: `IC = 0.01235`; inglés monoalfabético esperado: `~0.066`)*\n")
    out.append("| Variante | Período `P` | Pares | `IC_pares` | Muestras de primeros 8 pares |")
    out.append("|---|---:|---:|---:|---|")
    for ic, p, n_p, var in res_dbbi[:15]:
        src = dbbi if "completa" in var else dbbi_nob
        prs = de_fractionate_bifid(src, p)[:8]
        sample = " ".join(a + b for a, b in prs)
        out.append(f"| {var} | {p} | {n_p} | **{ic:.5f}** | `{sample}` |")

    # C) faed (570 chars) — divisores y ventanas clave
    faed_periods = sorted(set(list(range(1, 61)) + [91, 95, 114, 142, 190, 285]))
    res_faed = []
    for p in faed_periods:
        prs = de_fractionate_bifid(faed, p)
        res_faed.append((pair_ic(prs), p, len(prs)))
    res_faed.sort(reverse=True)

    out.append("\n### 3.2 `faed` (570 chars) — Top 15 períodos Bifid / Polybius por `IC_pares`:\n")
    out.append("| Período `P` | Pares | `IC_pares` | Primeros 8 pares |")
    out.append("|---:|---:|---:|---|")
    for ic, p, n_p in res_faed[:15]:
        prs = de_fractionate_bifid(faed, p)[:8]
        sample = " ".join(a + b for a, b in prs)
        out.append(f"| {p} | {n_p} | **{ic:.5f}** | `{sample}` |")

    # D) Trifid sobre faed (570 = 3 * 190) y dbbi[:-1] (90 = 3 * 30)
    res_trifid = []
    for p in [1, 2, 3, 5, 6, 10, 15, 19, 30, 38, 57, 95, 190]:
        trs = de_fractionate_trifid(faed, p)
        res_trifid.append((pair_ic(trs), p, len(trs), "faed (570)"))
    for p in [1, 2, 3, 5, 6, 10, 15, 30]:
        trs = de_fractionate_trifid(dbbi[:90], p)
        res_trifid.append((pair_ic(trs), p, len(trs), "dbbi[:90]"))
    res_trifid.sort(reverse=True)

    out.append("\n### 3.3 Prueba Trifid (ternas) — Top 10 por `IC_ternas`:\n")
    out.append("*(Referencia aleatoria uniforme 9×9×9: `IC = 0.00137`)*\n")
    out.append("| Secuencia | Período `P` | Ternas | `IC_ternas` |")
    out.append("|---|---:|---:|---:|")
    for ic, p, n_t, label in res_trifid[:10]:
        out.append(f"| {label} | {p} | {n_t} | **{ic:.5f}** |")
    out.append("")
    return out


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for k in range(2, int(n ** 0.5) + 1):
        if n % k == 0:
            return False
    return True


def analyze_primes_91(dbbi: str) -> list[str]:
    out = ["## 4. VERIFICACIÓN DE LOS 24 PRIMOS `<= 91` (`yellowblueprimes`) EN `dbbi` (91 CHARS)\n"]
    primes_24 = [p for p in range(2, 92) if is_prime(p)]
    assert len(primes_24) == 24

    for mode_name, is_one_based in [("1-based (`First` — posiciones 2..89)", True), ("0-based (índices 2..89)", False)]:
        prime_chars = []
        comp_chars = []
        for idx, ch in enumerate(dbbi):
            pos = idx + 1 if is_one_based else idx
            if pos in primes_24:
                prime_chars.append(ch)
            else:
                comp_chars.append(ch)

        c_p = collections.Counter(prime_chars)
        c_c = collections.Counter(comp_chars)
        out.append(f"### 4.{1 if is_one_based else 2} Modo {mode_name}\n")
        out.append(f"- **24 caracteres en posiciones primas:** `{''.join(prime_chars)}`")
        out.append(f"- **67 caracteres en posiciones compuestas/0/1:** `{''.join(comp_chars)}`\n")
        out.append("| Letra | En 24 Primos | % en Primos | En 67 Restantes | % en Restantes | Total (91) |")
        out.append("|---|---:|---:|---:|---:|---:|")
        for ch in "abcdefghi":
            np_c = c_p[ch]
            nc_c = c_c[ch]
            out.append(
                f"| `{ch}` | {np_c} | {100.0 * np_c / 24:.1f}% | "
                f"{nc_c} | {100.0 * nc_c / 67:.1f}% | {np_c + nc_c} |"
            )
        out.append("")
    return out


def main() -> None:
    t0 = time.time()
    dbbi, abba1, faed = load_sopa()
    combined = dbbi + faed  # 661 chars sin el implante abba1

    report = []
    report.append("# DIAGNÓSTICO ESTRUCTURAL PURO: `dbbi` (91) Y `faed` (570)\n")
    report.append("Regla aplicada: **CERO barridos AES**. Análisis de memoria por lag, matriz `7 × 13`, des-fraccionamiento y primos `<= 91`.\n")
    report.append("\n---\n")
    report.append("## 1. ESCANEO DE MEMORIA (MI, CHI2 9×9, IC_PAIR) EN TODOS LOS LAGS\n")

    rows_dbbi = scan_lags("dbbi", dbbi, max_d=45, n_perm=1000, seed=42)
    report.extend(format_lag_table("1.1 `dbbi` (91 chars, `d = 1..45`)", rows_dbbi, top_n=15, extra_ds=[1, 7, 13, 26, 30, 45]))

    rows_faed = scan_lags("faed", faed, max_d=285, n_perm=1000, seed=43)
    faed_special = [1, 2, 3, 5, 6, 10, 13, 14, 15, 19, 24, 30, 38, 57, 91, 95, 114, 190, 285]
    report.extend(format_lag_table("1.2 `faed` (570 chars, `d = 1..285`)", rows_faed, top_n=15, extra_ds=faed_special))

    rows_comb = scan_lags("dbbi+faed", combined, max_d=330, n_perm=1000, seed=44)
    report.extend(format_lag_table("1.3 Secuencia continua `dbbi + faed` (661 chars sin `abba1`, `d = 1..330`)", rows_comb, top_n=15, extra_ds=[1, 7, 13, 14, 19, 30, 91, 220, 330]))

    report.append("\n---\n")
    report.extend(analyze_matrix_xray(dbbi, abba1))

    report.append("\n---\n")
    report.extend(analyze_defractionation(dbbi, faed))

    report.append("\n---\n")
    report.extend(analyze_primes_91(dbbi))

    report.append(f"\n*(Diagnóstico completado en {time.time() - t0:.2f}s)*\n")
    text = "\n".join(report)

    out_path = BASE_DIR / "DIAGNOSTICO_DBBI_FAED_LAG_Y_MATRIZ.md"
    out_path.write_text(text, encoding="utf-8")
    print(text)
    print(f"\n[OK] Escrito {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
