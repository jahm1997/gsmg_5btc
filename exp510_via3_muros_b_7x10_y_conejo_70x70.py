"""
Exp 510 — Ejecución Profunda de Vía 3 (Opción 2 de jahm1997):
Matriz 7x13 sin Muros 'b' ([C04, C06, C10]) = 7x10 = 70 vs Retícula 70x70 / 14x14 de puzzle.png
y Disección de los 26 segmentos de dbbi.split('b').

Protocolo /strict-compliance (Sección 11):
- Capa 1: Ingesta exacta desde archivos fuente y control positivo obligatorio en gsmg_oracle.
- Capa 2/3: Ejecución exhaustiva por 4 familias ortogonales (A: 4 compartimentos y 6 no-'b' de muros;
  B: cruce 7x10 = 70 y 70x70 / 14x14 de puzzle.png; C: los 26 segmentos de dbbi.split('b') vs 26 letras;
  D: correlación y ablación de filas/compartimentos).
- Capa 4: Auditoría de estados intermedios y causa raíz.
"""

import os
import sys
import json
import hashlib
import base64
from collections import Counter
import numpy as np
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes, racha_imprimible

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
LASTWORDS = "lastwordsbeforearchichoice"  # 26 chars exactos

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def load_sopa_exact():
    p = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
    s = open(p, "r", encoding="utf-8").read().strip()
    parts = s.split("z")
    p0 = parts[0]
    return {
        "dbbi": p0[:91],
        "abba1": p0[91:195],
        "faed": p0[195:],
        "agda": parts[1],
        "cfob": parts[2],
    }

def load_ciphertexts():
    cts = {}
    for name, fname in [
        ("salph_inner", "ct_salphaseion.txt"),
        ("p32_trailing", "ct_p32_trailing.txt"),
        ("cosmic", "ct_cosmic.txt"),
    ]:
        p = os.path.join(BASE_DIR, fname)
        if os.path.exists(p):
            with open(p, "rb") as f:
                raw = f.read().strip()
                cts[name] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    return cts

def extract_grids():
    img = np.array(Image.open(os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png")).convert("RGB"))[:1047, :1048]
    grid_14 = []
    bin_14 = []
    for R in range(14):
        rc, rb = [], []
        for C in range(14):
            y0, y1 = int(R * 1047 / 14.0) + 5, int((R + 1) * 1047 / 14.0) - 5
            x0, x1 = int(C * 1048 / 14.0) + 5, int((C + 1) * 1048 / 14.0) - 5
            patch = img[y0:y1, x0:x1].reshape(-1, 3)
            vals, cnts = np.unique(patch, axis=0, return_counts=True)
            rgb = tuple(vals[np.argmax(cnts)])
            if rgb == (0, 0, 0):
                rc.append("K"); rb.append(1)
            elif rgb == (255, 255, 255):
                rc.append("W"); rb.append(0)
            elif rgb == (63, 72, 204):
                rc.append("B"); rb.append(1)
            elif rgb == (255, 242, 0):
                rc.append("Y"); rb.append(0)
            else:
                rc.append("F"); rb.append(0)
        grid_14.append(rc)
        bin_14.append(rb)

    grid_70 = []
    for r70 in range(70):
        y = int((r70 + 0.5) * 1047 / 70.0)
        row = []
        for c70 in range(70):
            x = int((c70 + 0.5) * 1048 / 70.0)
            rgb = img[y, x]
            row.append(1 if (rgb[0] < 50 and rgb[1] < 50 and rgb[2] < 50) else 0)
        grid_70.append(row)

    return grid_14, bin_14, grid_70

def main():
    print("=" * 76)
    print("EXP 510: VÍA 3 — MUROS 'b' [C04, C06, C10], 7x10=70, CONEJO 70x70 Y 26 SEGMENTOS")
    print("=" * 76)

    # Control positivo obligatorio
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo control positivo Fase 2!"
    print("[OK] Control positivo Fase 2 ('causality') verificado.")

    sopa = load_sopa_exact()
    dbbi = sopa["dbbi"]
    assert len(dbbi) == 91
    cts = load_ciphertexts()
    grid_14, bin_14, grid_70 = extract_grids()
    nido = json.load(open(os.path.join(BASE_DIR, "nido_conejo_canonico.json")))
    anomalas = nido["subceldas"]  # 37 puntos en 70x70

    rows_d = [dbbi[r*13:(r+1)*13] for r in range(7)]
    rows_m = [M91[r*13:(r+1)*13] for r in range(7)]
    s0 = "".join(chr(((ord(dbbi[i]) - ord(M91.lower()[i])) % 26) + 97) for i in range(91))
    rows_s0 = [s0[r*13:(r+1)*13] for r in range(7)]

    cands = set()

    # =========================================================================
    # FAMILIA A: LOS 3 MUROS [C04, C06, C10] Y LOS 4 COMPARTIMENTOS [4, 1, 3, 2]
    # =========================================================================
    print("\n[FAMILIA A] Muros [C04, C06, C10] y 4 compartimentos [C00..03 | C05 | C07..09 | C11..12]:")
    walls = ["".join(r[c] for r in rows_d) for c in (4, 6, 10)]
    walls_non_b = [ch for w in walls for ch in w if ch != "b"]
    print(f"  Muros C04, C06, C10: {walls} | 6 letras no-'b': {''.join(walls_non_b)} -> {[ord(c)-96 for c in walls_non_b]}")

    comp_cols = [[0,1,2,3], [5], [7,8,9], [11,12]]
    for idx_c, cols in enumerate(comp_cols, 1):
        sub_row = "".join(rows_d[r][c] for r in range(7) for c in cols)
        sub_col = "".join(rows_d[r][c] for c in cols for r in range(7))
        sub_s0_row = "".join(rows_s0[r][c] for r in range(7) for c in cols)
        sub_s0_col = "".join(rows_s0[r][c] for c in cols for r in range(7))
        print(f"  Comp {idx_c} (cols {cols}, len={len(sub_row)}): dbbi_col={sub_col} | s0_col={sub_s0_col}")
        cands.update([sub_row, sub_col, sub_s0_row, sub_s0_col])

    # Lectura completa de los 4 compartimentos por columnas (en lugar de por filas)
    all_70_col_comp = "".join("".join(rows_d[r][c] for c in cols for r in range(7)) for cols in comp_cols)
    all_70_s0_col_comp = "".join("".join(rows_s0[r][c] for c in cols for r in range(7)) for cols in comp_cols)
    print(f"  70 chars leídos por columnas de compartimento (dbbi): {all_70_col_comp}")
    print(f"  70 chars leídos por columnas de compartimento (s0)  : {all_70_s0_col_comp}")
    cands.update([all_70_col_comp, all_70_s0_col_comp])

    # ¿Qué pasa si las 6 letras no-'b' de los muros ('eichia' = [5,9,3,8,9,1]) son índices o desplazamientos?
    # O si ordenamos las columnas o filas por ellas:
    non_b_vals = [ord(c) - 96 for c in walls_non_b]
    cands.add("".join(walls_non_b))
    cands.add("".join(str(x) for x in non_b_vals))

    # =========================================================================
    # FAMILIA B: CRUCE 7x10 = 70 CON PUZZLE.PNG (70x70, 14x14 Y NIDO DEL CONEJO)
    # =========================================================================
    print("\n[FAMILIA B] Cruce 7x10=70 y 7x13 con puzzle.png (14x14, 70x70 y 37 subceldas del conejo):")
    keep_cols = [c for c in range(13) if c not in (4, 6, 10)]
    dbbi_70 = "".join(rows_d[r][c] for r in range(7) for c in keep_cols)
    s0_70 = "".join(rows_s0[r][c] for r in range(7) for c in keep_cols)
    m91_70 = "".join(rows_m[r][c] for r in range(7) for c in keep_cols)

    # B1: ¿Cuántas 'b' tiene dbbi_70?
    b_in_70 = dbbi_70.count("b")
    print(f"  dbbi_70 len={len(dbbi_70)}, conteo 'b'={b_in_70}, no-'b'={70-b_in_70}")
    # B2: Proyectar dbbi (7x13) sobre la caja del conejo [30..42] x [32..45] (13x14 -> 7x13 cabe dentro!)
    # En 70x70, el conejo está en filas 30..42 (13 filas) y cols 32..45 (14 cols).
    # Nota: 13 filas x 7 cols = 91! ¡La caja del conejo tiene 13 filas (30..42) y 14 cols (32..45)!
    # Probamos extraer los bits de grid_70 en las 37 subceldas vs dbbi, y también mapear dbbi (7x13 o 13x7) en la caja del conejo.
    # Extraer de dbbi_70 las posiciones donde dbbi_70 == 'b' vs != 'b':
    dbbi_70_no_b = dbbi_70.replace("b", "")
    s0_70_at_b = "".join(s0_70[i] for i in range(70) if dbbi_70[i] == "b")
    s0_70_at_non_b = "".join(s0_70[i] for i in range(70) if dbbi_70[i] != "b")
    m91_70_at_b = "".join(m91_70[i] for i in range(70) if dbbi_70[i] == "b")
    m91_70_at_non_b = "".join(m91_70[i] for i in range(70) if dbbi_70[i] != "b")
    print(f"  s0_70[dbbi=='b'] (len={len(s0_70_at_b)}): {s0_70_at_b}")
    print(f"  s0_70[dbbi!='b'] (len={len(s0_70_at_non_b)}): {s0_70_at_non_b}")
    print(f"  M91_70[dbbi=='b']: {m91_70_at_b}")
    cands.update([dbbi_70_no_b, s0_70_at_b, s0_70_at_non_b, m91_70_at_b, m91_70_at_non_b])

    # B3: Usar pares de dbbi_70 (35 pares) como coordenadas (r, c) en 14x14 (o en 70x70 // 5)
    # Valores a..i = 1..9 (o 0..8)
    pairs_35 = [dbbi_70[i:i+2] for i in range(0, 70, 2)]
    bits_35_a1 = "".join(str(bin_14[ord(p[0])-96][ord(p[1])-96]) for p in pairs_35)
    bits_35_a0 = "".join(str(bin_14[ord(p[0])-97][ord(p[1])-97]) for p in pairs_35)
    cols_35_a1 = "".join(grid_14[ord(p[0])-96][ord(p[1])-96] for p in pairs_35)
    cols_35_a0 = "".join(grid_14[ord(p[0])-97][ord(p[1])-97] for p in pairs_35)
    print(f"  35 pares dbbi_70 -> grid_14 (a=1..9): bits={bits_35_a1} | colors={cols_35_a1}")
    print(f"  35 pares dbbi_70 -> grid_14 (a=0..8): bits={bits_35_a0} | colors={cols_35_a0}")
    cands.update([bits_35_a1, bits_35_a0, cols_35_a1, cols_35_a0])

    # B4: ¿Qué pasa si los 70 chars de dbbi_70 (o s0_70) se filtran por los 70 bits de una fila/columna de grid_70?
    # Por ejemplo las filas centrales 30..42 (donde vive el conejo) o las columnas 32..45:
    for r70 in range(30, 43):
        mask = grid_70[r70]
        ext_d = "".join(dbbi_70[i] for i in range(70) if mask[i] == 1)
        ext_s = "".join(s0_70[i] for i in range(70) if mask[i] == 1)
        ext_m = "".join(m91_70[i] for i in range(70) if mask[i] == 1)
        cands.update([ext_d, ext_s, ext_m])

    # =========================================================================
    # FAMILIA C: LOS 26 SEGMENTOS DE dbbi.split('b') (23 NO VACÍOS + 3 VACÍOS 'bb')
    # =========================================================================
    print("\n[FAMILIA C] Los 26 segmentos de dbbi.split('b') vs 26 letras (lastwordsbeforearchichoice):")
    segs = dbbi.split("b")
    assert len(segs) == 26
    empty_idx = [i for i, sg in enumerate(segs) if sg == ""]
    print(f"  26 segmentos, vacíos ('bb') en índices 0-based: {empty_idx} (letras: {[chr(65+i) for i in empty_idx]})")
    # ¡MIRA! Los 3 índices vacíos en 26 segmentos son [1, 11, 17] -> letras B, L, R (o 1-based [2, 12, 18])
    # ¿Qué letras están en lastwordsbeforearchichoice en [1, 11, 17]?
    lw_at_empty = "".join(LASTWORDS[i] for i in empty_idx)
    lw_no_empty = "".join(LASTWORDS[i] for i in range(26) if i not in empty_idx)
    print(f"  lastwords[vacíos]=[1,11,17]: {lw_at_empty} | resto (23): {lw_no_empty}")

    # Los 4 bloques delimitados por 'bb' en dbbi:
    bb_blocks = dbbi.split("bb")
    print(f"  dbbi.split('bb') -> {len(bb_blocks)} bloques de longitudes {[len(x) for x in bb_blocks]}:")
    for bi, blk in enumerate(bb_blocks):
        print(f"    Bloque {bi} (len={len(blk)}): {blk}")
        cands.add(blk)

    # Valores de los 26 segmentos:
    # C1: Sumas de dígitos (1..9), (0..8), productos, y valores int(seg, 10) / int(seg, 9)
    sums_19 = [sum(ord(c)-96 for c in sg) if sg else 0 for sg in segs]
    sums_08 = [sum(ord(c)-97 for c in sg) if sg else 0 for sg in segs]
    # Para los 23 no vacíos:
    non_empty_segs = [sg for sg in segs if sg]
    sums_ne_19 = [sum(ord(c)-96 for c in sg) for sg in non_empty_segs]
    # ¡Atención! ¿Qué pasa si indexamos LASTWORDS (26) o el alfabeto con sums_ne_19?
    # Nota: max(sums_ne_19) es 36, min es 1.
    alpha_mod26_19 = "".join(chr((x - 1) % 26 + 97) for x in sums_ne_19)
    lw_mod26_19 = "".join(LASTWORDS[(x - 1) % 26] for x in sums_ne_19)
    print(f"  23 sumas mod26 (a=1): {alpha_mod26_19}")
    print(f"  23 sumas -> lastwords[(s-1)%26]: {lw_mod26_19}")
    cands.update([alpha_mod26_19, lw_mod26_19, lw_at_empty, lw_no_empty])

    # C2: Si cada segmento de dbbi.split('b') que tiene 1 letra ('d','i','f','e','e','a','f','f','e')
    # se compara con las longitudes [1, 0, 1, 1, 3, 2, 3, 1, 3, 6, 1, 0, 5, 3, 1, 3, 5, 0, 5, 1, 6, 4, 1, 5, 4, 1]
    seg_lens = [len(sg) for sg in segs]
    print(f"  Longitudes de los 26 segmentos: {seg_lens}")
    # ¿Qué pasa si convertimos cada segmento no vacío de Base-9/Base-10 a hex o ASCII?
    # Algunos segmentos son largos (5-6 dígitos), probamos concatenar int(seg, 10) % 256 o ^
    b10_mod256 = bytes(int("".join(str(ord(c)-96) for c in sg)) % 256 for sg in non_empty_segs)
    print(f"  23 segs int(b10)%256 hex: {b10_mod256.hex()} (racha={racha_imprimible(b10_mod256)})")

    # =========================================================================
    # FAMILIA D: EVALUACIÓN EN ORÁCULO AES DE TODOS LOS CANDIDATOS DE VÍA 3
    # =========================================================================
    hits = []
    tested = 0
    for cand in sorted(cands):
        if not cand:
            continue
        for pw_bytes in [sha256_hex(cand).encode("ascii"), cand.encode("utf-8")]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, cand, res))
                    print(f"[HIT!] {ct_name}: {cand!r} -> {res}")

    print(f"\nTotal candidatos únicos Vía 3: {len(cands)} | Evaluaciones AES: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
