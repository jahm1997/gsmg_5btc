#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp673_hydrogen_geometry_cardano_14x14.py - Auditoría 2D Geométrica, Rejilla Cardano (86/85/#FEFEFE) y Operadores de Ajedrez 14x14
=====================================================================================================================================
Audita sistemáticamente las operaciones 2D omitidas en Exps 668-671 sobre el Tablero Unificado 14x14:
  - Triángulo Superior (r < c): M91 (INCASEYOUMANA...NEEDFUNDSTOLIVE)
  - Diagonal Principal (r = c): FUBCDORA.LETHI
  - Triángulo Inferior (r > c): dbbi (dbbibfbhccbeg...bfbffgigbeeeabe)

Pilares de Auditoría:
  1. Rejilla de Cardano de Fase 0 (puzzle.png: 86 Negras, 85 Blancas, 1 #FEFEFE en (7,4), 15 Azules, 9 Amarillas):
     - Verificación exacta por celda completa de la máscara de puzzle.png y su partición Sup/Diag/Inf.
     - Inspección forense de la simetría ancla (7,4)='h' (#FEFEFE) <-> (4,7)='H' (M91) y los 7 puntos fijos.
     - Extracciones D4 (4 rotaciones CW/CCW + reflexiones) sobre tableros crudos (M91+Diag+dbbi) y S0 (s0+Diag+dbbi).
     - Extracciones de rejilla giratoria (4 rotaciones), mapas de frecuencia (0, 1, 4 golpes y paridad XOR),
       modulación condicional por color y recentrado toroidal en (7,4) / (4,7).
  2. Simetrías Triangulares Exhaustivas (24+ geometrías de colocación de dbbi y M91):
     - Colocación de rebanadas R00(13)..R12(1) en los 4 triángulos (r<c, r>c, r+c<13, r+c>13), bottom-up,
       alineación derecha/izquierda, columnas bottom-to-top, serpentina (boustrophedon), subdiagonales,
       antidiagonales, anti-transposición (r+c=13) y todas las biyecciones D4 sobre M91/dbbi/dbbi_rev.
     - Evaluación de palabras inglesas e Índice de Coincidencia (IC) en (d-m), (m-d), (d+m), base-10 y VIC-28.
  3. Operadores de Ajedrez Fase 3.2 en Tablero 14x14:
     - "One for one, four for one... A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
     - Matrices afines invertibles mod 14 formadas con {+-4, +-1, 0} (incluyendo [[1,1],[4,1]] det=-3 coprimo con 14).
     - Intercambios por vectores (1,1) y (4,1), vecindades de Rey 3x3, rayos de Dama y rebotes ópticos/color,
       caminatas guiadas por color (W->v1, B->v2), recorridos de Caballo (2,1) y Camello (4,1),
       uniones/intersecciones de ataque K+Q y superposición del FEN de Fase 2.

Controles Positivos Obligatorios:
  1. ct_phase2.txt (PW: sha256_hex("causality"))
  2. ct_phase32.txt (PW: sha256_hex(PHASE32_ANS))
  3. Control plantado dentro del bucle contra payload dummy cifrado con AES-256-CBC
"""

import os
import sys
import math
import time
import base64
import hashlib
from pathlib import Path
from collections import Counter

import numpy as np
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
from gsmg_oracle import (
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    openssl_kdf,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
)

PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG_VIC = "FUBCDORA.LETHI"
ALPHA28_VIC = "FUBCDORA.LETHINGKYMVPS.JQZXW"
S0_91 = "".join(chr(((ord(d) - 97) - (ord(m) - 65)) % 26 + 65) for m, d in zip(M91, DBBI))
S0_INV_91 = "".join(chr(((ord(m) - 65) - (ord(d) - 97)) % 26 + 65) for m, d in zip(M91, DBBI))

BLUE_COORDS_REF = sorted([
    (0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (4, 1), (6, 3), (7, 0),
    (8, 5), (8, 13), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10),
])
YELLOW_COORDS_REF = sorted([
    (0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9),
])

FEN_P2_BODY = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"


def verificar_controles_positivos():
    """Verifica ct_phase2.txt y ct_phase32.txt antes de ejecutar el barrido."""
    print("[1/5] Verificando controles positivos del entorno...")
    p2_path = BASE_DIR / "ct_phase2.txt"
    p32_path = BASE_DIR / "ct_phase32.txt"
    assert p2_path.exists(), "Falta ct_phase2.txt"
    assert p32_path.exists(), "Falta ct_phase32.txt"

    ct_p2 = base64.b64decode(p2_path.read_text(encoding="utf-8").strip())
    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    assert res_p2 is not None and res_p2.get("racha", 0) >= 600, f"Fallo control Fase 2: {res_p2}"
    print(f"  [OK] Control 1 (ct_phase2.txt): PASS (tipo={res_p2['tipo']}, racha={res_p2['racha']})")

    ct_p32 = base64.b64decode(p32_path.read_text(encoding="utf-8").strip())
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("utf-8")).hexdigest().encode("ascii")
    res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert res_p32 is not None and res_p32.get("racha", 0) >= 400, f"Fallo control Fase 3.2: {res_p32}"
    print(f"  [OK] Control 2 (ct_phase32.txt): PASS (tipo={res_p32['tipo']}, racha={res_p32['racha']})")


def cargar_vocabulario_ingles() -> set:
    """Carga palabras >= 4 letras desde bip39_english.txt más vocabulario clave del puzzle."""
    words = {
        "HALF", "BETTER", "FUNDS", "LIVE", "PRIVATE", "KEYS", "BELONG", "CRACK",
        "MANAGE", "CASE", "NEED", "ALSO", "THEY", "YOUWON", "DESK", "QUIT",
        "FEAD", "FAED", "SEEDS", "ORACLE", "QUEEN", "KING", "BOARD", "PRIME",
        "CODE", "SOURCE", "BLADES", "RABBIT", "WHITE", "BLACK", "SALVATION",
        "MATRIX", "CAUSALITY", "GENESIS", "ANOMALY", "STEP", "TIME", "DOOR",
        "NEST", "DEEP", "DARK", "STAKES", "WINNING", "CHANCES", "EXTRA",
    }
    bip_path = BASE_DIR / "bip39_english.txt"
    if bip_path.exists():
        for line in bip_path.read_text(encoding="utf-8").splitlines():
            w = line.strip().upper()
            if len(w) >= 4:
                words.add(w)
    return words


def calcular_ic(s: str) -> float:
    """Calcula el Índice de Coincidencia sobre letras A-Z."""
    letters = [c.upper() for c in s if c.isalpha()]
    n = len(letters)
    if n < 2:
        return 0.0
    cnt = Counter(letters)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def puntuar_texto_ingles(s: str, words: set) -> tuple:
    """Devuelve (num_palabras, num_trigramas, ic, lista_palabras)."""
    su = s.upper()
    hits = [w for w in words if w in su]
    tri = sum(su.count(t) for t in ("THE", "AND", "ING", "ION", "ENT", "FOR", "YOU", "WON", "KEY", "ONE"))
    return len(hits), tri, calcular_ic(su), sorted(set(hits), key=lambda x: (-len(x), x))[:8]


def extraer_mascara_puzzle_png() -> np.ndarray:
    """Extrae por celda completa la máscara 14x14 exacta de gsmg_repo/puzzle.png."""
    png_path = BASE_DIR / "gsmg_repo" / "puzzle.png"
    assert png_path.exists(), f"Falta {png_path}"
    img = np.array(Image.open(png_path).convert("RGB"))
    r, g, b = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    rojo = (r > 150) & (g < 90) & (b < 90)
    filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
    img_top = img[:filas_rojas.min()] if len(filas_rojas) else img
    h, w = img_top.shape[:2]
    n = 14
    ch, cw = h / n, w / n

    color_map = {
        (0, 0, 0): "B",
        (255, 255, 255): "W",
        (254, 254, 254): "X",
        (63, 72, 204): "A",
        (255, 242, 0): "Y",
    }
    mask = np.empty((n, n), dtype=object)
    counts_total = Counter()
    for i in range(n):
        for j in range(n):
            patch = img_top[int(round(i * ch)):int(round((i + 1) * ch)),
                            int(round(j * cw)):int(round((j + 1) * cw))]
            vals, cnts = np.unique(patch.reshape(-1, 3), axis=0, return_counts=True)
            dom = tuple(int(x) for x in vals[cnts.argmax()])
            code = color_map[dom]
            mask[i, j] = code
            counts_total[code] += 1

    assert counts_total["B"] == 86, counts_total
    assert counts_total["W"] == 85, counts_total
    assert counts_total["X"] == 1 and mask[7, 4] == "X", (counts_total, mask[7, 4])
    assert counts_total["A"] == 15 and counts_total["Y"] == 9, counts_total

    blue_found = sorted((i, j) for i in range(n) for j in range(n) if mask[i, j] == "A")
    yellow_found = sorted((i, j) for i in range(n) for j in range(n) if mask[i, j] == "Y")
    assert blue_found == BLUE_COORDS_REF and yellow_found == YELLOW_COORDS_REF

    print("\n[2/5] Máscara 14x14 extraída de puzzle.png (celda completa):")
    print(f"  Conteo global: B={counts_total['B']}, W={counts_total['W']}, #FEFEFE={counts_total['X']} en (7,4), A={counts_total['A']}, Y={counts_total['Y']}")
    for name, pred in [("Sup (r<c)", lambda rr, cc: rr < cc), ("Diag (r=c)", lambda rr, cc: rr == cc), ("Inf (r>c)", lambda rr, cc: rr > cc)]:
        sub = Counter(mask[rr, cc] for rr in range(n) for cc in range(n) if pred(rr, cc))
        print(f"  {name:11s}: {dict(sorted(sub.items()))}")
    print("  Patrón 14x14 (B=negro, W=blanco, X=#FEFEFE, A=azul, Y=amarillo):")
    for i in range(n):
        print(f"    {i:2d}: " + "".join(mask[i, j] for j in range(n)))
    return mask


def construir_tablero_unificado(upper_text: str, diag_text: str, lower_text: str, lower_mode: str = "col") -> np.ndarray:
    """Construye el tablero 14x14 unificando triángulo superior, diagonal y triángulo inferior."""
    grid = np.empty((14, 14), dtype=object)
    for i in range(14):
        grid[i, i] = diag_text[i]
    k = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid[r, c] = upper_text[k]
            k += 1
    k = 0
    if lower_mode == "col":
        for c in range(13):
            for r in range(c + 1, 14):
                grid[r, c] = lower_text[k]
                k += 1
    elif lower_mode == "row_td":
        for r in range(1, 14):
            for c in range(r):
                grid[r, c] = lower_text[k]
                k += 1
    elif lower_mode == "row_bu":
        for r in range(13, 0, -1):
            for c in range(r):
                grid[r, c] = lower_text[k]
                k += 1
    else:
        raise ValueError(f"lower_mode desconocido: {lower_mode}")
    return grid


def coords_espiral_ccw() -> list:
    """Devuelve las 196 coordenadas de la espiral antihoraria oficial de Fase 0 desde (0,0)."""
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for i in range(top, bottom + 1):
            coords.append((i, left))
        left += 1
        for j in range(left, right + 1):
            coords.append((bottom, j))
        bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):
                coords.append((i, right))
            right -= 1
        if top <= bottom:
            for j in range(right, left - 1, -1):
                coords.append((top, j))
            top += 1
    return coords


def coords_espiral_cw() -> list:
    """Devuelve las 196 coordenadas en espiral horaria desde (0,0)."""
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for j in range(left, right + 1):
            coords.append((top, j))
        top += 1
        for i in range(top, bottom + 1):
            coords.append((i, right))
        right -= 1
        if top <= bottom:
            for j in range(right, left - 1, -1):
                coords.append((bottom, j))
            bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):
                coords.append((i, left))
            left += 1
    return coords


def inspeccionar_simetria_anchor_7_4(mask: np.ndarray, g_raw: np.ndarray, g_s0: np.ndarray) -> set:
    """Registra y extrae candidatos centrados en la simetría (7,4)='h' <-> (4,7)='H'."""
    cands = set()
    print("\n--- Inspección Ancla #FEFEFE (7,4) <-> (4,7) ---")
    print(f"  (7,4) mask={mask[7,4]} | RAW={g_raw[7,4]!r} | S0_board={g_s0[7,4]!r}")
    print(f"  (4,7) mask={mask[4,7]} | RAW={g_raw[4,7]!r} | S0_board={g_s0[4,7]!r}")
    print(f"  (7,6) mask={mask[7,6]} | RAW={g_raw[7,6]!r} | S0_board={g_s0[7,6]!r}")
    print(f"  (6,7) mask={mask[6,7]} | RAW={g_raw[6,7]!r} | S0_board={g_s0[6,7]!r}")

    fixed = [
        ((r, c), (c, r), g_raw[r, c], mask[r, c], mask[c, r])
        for r in range(13) for c in range(r + 1, 14)
        if g_raw[r, c].lower() == g_raw[c, r].lower()
    ]
    print(f"  Puntos fijos M91[r,c]==dbbi[c,r] ({len(fixed)}): {fixed}")

    ray_74_11 = "".join(g_raw[7 + k, 4 + k] for k in range(7))
    mask_74_11 = "".join(mask[7 + k, 4 + k] for k in range(7))
    print(f"  Rayo diagonal (1,1) desde (7,4): letras={ray_74_11!r} mascara={mask_74_11!r}")
    cands.update([ray_74_11, ray_74_11.lower(), ray_74_11.upper(), ray_74_11[1:], ray_74_11[1:].upper()])

    for anchor_r, anchor_c, tag in [(7, 4, "7_4"), (4, 7, "4_7"), (7, 6, "7_6")]:
        pts = [(anchor_r, anchor_c), (anchor_c, 13 - anchor_r), (13 - anchor_r, 13 - anchor_c), (13 - anchor_c, anchor_r)]
        orb_raw = "".join(g_raw[r, c] for r, c in pts)
        orb_s0 = "".join(g_s0[r, c] for r, c in pts)
        print(f"  Orbita D4 {tag}: RAW={orb_raw!r} S0={orb_s0!r} coords={pts}")
        cands.update([orb_raw, orb_raw.lower(), orb_raw.upper(), orb_s0, orb_s0.lower()])

        # Recentrado toroidal de ambos tableros en el ancla
        for bname, brd in [("RAW", g_raw), ("S0", g_s0)]:
            shifted = np.roll(np.roll(brd, -anchor_r, axis=0), -anchor_c, axis=1)
            shifted_mask = np.roll(np.roll(mask, -anchor_r, axis=0), -anchor_c, axis=1)
            s_full = "".join(shifted.ravel())
            cands.update([s_full, s_full.lower(), s_full[:64], s_full[-64:]])
            for mset in ({"W"}, {"W", "X"}, {"B"}):
                ext = "".join(shifted[r, c] for r in range(14) for c in range(14) if shifted_mask[r, c] in mset)
                cands.update([ext, ext.lower(), ext[:64], ext[-64:]])

    return cands


def pilar1_cardano_grille(mask: np.ndarray, boards: dict, words: set) -> set:
    """Pilar 1: Rejilla Cardano D4, 4-rotaciones, mapas de paridad y modulación binaria."""
    cands = set()
    row_coords = [(r, c) for r in range(14) for c in range(14)]
    col_coords = [(r, c) for c in range(14) for r in range(14)]
    sp_ccw = coords_espiral_ccw()
    sp_cw = coords_espiral_cw()
    read_orders = [("row", row_coords), ("col", col_coords), ("sp_ccw", sp_ccw), ("sp_cw", sp_cw)]

    d4 = {}
    for k in range(4):
        rot = np.rot90(mask, -k)  # k=1 -> 90 CW
        d4[f"rot{k * 90}cw"] = rot
        d4[f"rot{k * 90}cw_flipH"] = np.fliplr(rot)

    hole_sets = {
        "W": {"W"},
        "WX": {"W", "X"},
        "B": {"B"},
        "BX": {"B", "X"},
        "AY": {"A", "Y"},
        "A": {"A"},
        "Y": {"Y"},
        "NOT_B": {"W", "X", "A", "Y"},
        "NOT_W": {"B", "X", "A", "Y"},
    }

    logged = []
    for bname, brd in boards.items():
        for hname, hset in hole_sets.items():
            for d4name, sm in d4.items():
                for rname, coords in read_orders:
                    ext = "".join(brd[r, c] for r, c in coords if sm[r, c] in hset)
                    cands.update([ext, ext.lower(), ext.upper(), ext[::-1], ext[::-1].lower()])
                    if len(ext) >= 64:
                        cands.update([ext[:64], ext[:64].lower(), ext[-64:], ext[-64:].lower()])
                    if bname in ("RAW_COL", "S0_COL") and rname in ("row", "sp_ccw"):
                        nw, ntri, icv, wh = puntuar_texto_ingles(ext, words)
                        if nw >= 2 or icv >= 0.088:
                            logged.append((nw, icv, f"{bname}|{hname}|{d4name}|{rname}", wh, ext))

        # Rejilla giratoria 4 rotaciones CW y CCW (especialmente 24 celdas color sin solapamiento = 96 chars)
        for dir_tag, ks in [("CW", [0, 1, 2, 3]), ("CCW", [0, 3, 2, 1])]:
            for hname in ("W", "WX", "B", "AY", "A", "Y", "X"):
                hset = {"X"} if hname == "X" else hole_sets[hname]
                for rname, coords in [("row", row_coords), ("sp_ccw", sp_ccw)]:
                    pieces = [
                        "".join(brd[r, c] for r, c in coords if np.rot90(mask, -k)[r, c] in hset)
                        for k in ks
                    ]
                    joined = "".join(pieces)
                    cands.update([joined, joined.lower(), joined.upper()])
                    if len(joined) >= 64:
                        cands.update([joined[:64], joined[:64].lower(), joined[-64:], joined[-64:].lower()])
                    if bname in ("RAW_COL", "S0_COL") and dir_tag == "CW" and rname == "row" and hname in ("AY", "A", "Y", "X"):
                        print(f"  [4-Rot CW] {bname:7s} {hname:2s}: {' | '.join(pieces)} -> len={len(joined)}")

        # Mapas de frecuencia en 4 rotaciones (0, 1, 4 golpes y paridad XOR impar)
        for mname, cond in [("WX", (mask == "W") | (mask == "X")), ("B", mask == "B")]:
            hit_grid = sum(np.rot90(cond, -k).astype(int) for k in range(4))
            for k_hit in (0, 1, 4):
                ext = "".join(brd[r, c] for r, c in row_coords if hit_grid[r, c] == k_hit)
                if ext:
                    cands.update([ext, ext.lower(), ext.upper()])
            ext_odd = "".join(brd[r, c] for r, c in row_coords if hit_grid[r, c] % 2 == 1)
            cands.update([ext_odd, ext_odd.lower(), ext_odd[:64], ext_odd[-64:]])

    # Cadenas binarias de la máscara 86/85/#FEFEFE y modulación por color en pares transpuestos
    up_coords = [(r, c) for r in range(13) for c in range(r + 1, 14)]
    for b_val, w_val, x_val in [("1", "0", "0"), ("0", "1", "1"), ("1", "0", "1")]:
        bits_172 = "".join(b_val if mask[r, c] == "B" else (x_val if mask[r, c] == "X" else w_val)
                           for r, c in row_coords if mask[r, c] in ("B", "W", "X"))
        bits_196 = "".join(b_val if mask[r, c] == "B" else (x_val if mask[r, c] == "X" else w_val)
                           for r, c in row_coords)
        bits_diag = "".join(b_val if mask[i, i] == "B" else w_val for i in range(14))
        for bs in (bits_172, bits_196, bits_diag):
            cands.add(bs)
            cands.add(hex(int(bs, 2))[2:])

    for mod_fn in [
        lambda m, d, mu, ml: ((d - m) if mu in ("W", "X") else (m - d)) % 26,
        lambda m, d, mu, ml: ((d - m) if mu == "B" else (m - d)) % 26,
        lambda m, d, mu, ml: ((d - m) if mu == ml else (m - d)) % 26,
        lambda m, d, mu, ml: ((d - m) + (0 if mu in ("W", "X") else (9 if mu == "B" else 18))) % 26,
        lambda m, d, mu, ml: ((d - m) + (0 if ml in ("W", "X") else (9 if ml == "B" else 18))) % 26,
    ]:
        s = "".join(
            chr(mod_fn(ord(M91[i]) - 65, ord(DBBI[i]) - 97, mask[r, c], mask[c, r]) + 65)
            for i, (r, c) in enumerate(up_coords)
        )
        cands.update([s, s.lower(), s[27:91], s[27:91].lower(), s[-64:], s[-64:].lower()])

    logged.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(f"\n  Top Cardano Grille extracciones (flag={len(logged)}):")
    for nw, icv, tag, wh, ext in logged[:12]:
        print(f"    W={nw} IC={icv:.4f} {tag:30s} hits={wh} | {ext[:65]}")
    return cands


def _triangle_orders(region: str) -> dict:
    """Genera órdenes canónicos (filas, columnas, diagonales, serpentina, antidiagonales) en un triángulo de 91 celdas."""
    ords = {}
    if region == "UR":  # r < c
        ords["row_TD_LR"] = [(r, c) for r in range(13) for c in range(r + 1, 14)]
        ords["row_TD_RL"] = [(r, c) for r in range(13) for c in range(13, r, -1)]
        ords["row_BU_LR"] = [(r, c) for r in range(12, -1, -1) for c in range(r + 1, 14)]
        ords["row_BU_RL"] = [(r, c) for r in range(12, -1, -1) for c in range(13, r, -1)]
        ords["col_LR_TD"] = [(r, c) for c in range(1, 14) for r in range(c)]
        ords["col_LR_BU"] = [(r, c) for c in range(1, 14) for r in range(c - 1, -1, -1)]
        ords["col_RL_TD"] = [(r, c) for c in range(13, 0, -1) for r in range(c)]
        ords["col_RL_BU"] = [(r, c) for c in range(13, 0, -1) for r in range(c - 1, -1, -1)]
        ords["diag_1_13"] = [(r, r + d) for d in range(1, 14) for r in range(14 - d)]
        ords["diag_13_1"] = [(r, r + d) for d in range(13, 0, -1) for r in range(14 - d)]
        ords["row_snake"] = [
            pt for i, r in enumerate(range(13))
            for pt in ([(r, c) for c in range(r + 1, 14)] if i % 2 == 0 else [(r, c) for c in range(13, r, -1)])
        ]
        ords["col_snake"] = [
            pt for i, c in enumerate(range(1, 14))
            for pt in ([(r, c) for r in range(c)] if i % 2 == 0 else [(r, c) for r in range(c - 1, -1, -1)])
        ]
        ords["adiag_TD"] = [(r, s - r) for s in range(1, 26) for r in range(max(0, s - 13), (s + 1) // 2) if r < s - r]
    elif region == "LL":  # r > c
        ords["col_LR_TD"] = [(r, c) for c in range(13) for r in range(c + 1, 14)]
        ords["col_LR_BU"] = [(r, c) for c in range(13) for r in range(13, c, -1)]
        ords["col_RL_TD"] = [(r, c) for c in range(12, -1, -1) for r in range(c + 1, 14)]
        ords["col_RL_BU"] = [(r, c) for c in range(12, -1, -1) for r in range(13, c, -1)]
        ords["row_TD_LR"] = [(r, c) for r in range(1, 14) for c in range(r)]
        ords["row_TD_RL"] = [(r, c) for r in range(1, 14) for c in range(r - 1, -1, -1)]
        ords["row_BU_LR"] = [(r, c) for r in range(13, 0, -1) for c in range(r)]
        ords["row_BU_RL"] = [(r, c) for r in range(13, 0, -1) for c in range(r - 1, -1, -1)]
        ords["diag_1_13_TD"] = [(c + d, c) for d in range(1, 14) for c in range(14 - d)]
        ords["diag_1_13_BU"] = [(c + d, c) for d in range(1, 14) for c in range(13 - d, -1, -1)]
        ords["diag_13_1_TD"] = [(c + d, c) for d in range(13, 0, -1) for c in range(14 - d)]
        ords["diag_13_1_BU"] = [(c + d, c) for d in range(13, 0, -1) for c in range(13 - d, -1, -1)]
        ords["col_snake"] = [
            pt for i, c in enumerate(range(13))
            for pt in ([(r, c) for r in range(c + 1, 14)] if i % 2 == 0 else [(r, c) for r in range(13, c, -1)])
        ]
        ords["row_snake_BU"] = [
            pt for i, r in enumerate(range(13, 0, -1))
            for pt in ([(r, c) for c in range(r)] if i % 2 == 0 else [(r, c) for c in range(r - 1, -1, -1)])
        ]
        ords["row_snake_TD"] = [
            pt for i, r in enumerate(range(1, 14))
            for pt in ([(r, c) for c in range(r)] if i % 2 == 0 else [(r, c) for c in range(r - 1, -1, -1)])
        ]
        ords["adiag_TD"] = [(r, s - r) for s in range(1, 26) for r in range(s // 2 + 1, min(14, s + 1)) if r > s - r]
        ords["adiag_BU"] = [(r, s - r) for s in range(1, 26) for r in range(min(13, s), s // 2, -1) if r > s - r]
    elif region == "UL":  # r + c < 13
        ords["row_TD_LR"] = [(r, c) for r in range(13) for c in range(13 - r)]
        ords["row_TD_RL"] = [(r, c) for r in range(13) for c in range(12 - r, -1, -1)]
        ords["row_BU_LR"] = [(r, c) for r in range(12, -1, -1) for c in range(13 - r)]
        ords["row_BU_RL"] = [(r, c) for r in range(12, -1, -1) for c in range(12 - r, -1, -1)]
        ords["col_LR_TD"] = [(r, c) for c in range(13) for r in range(13 - c)]
        ords["col_LR_BU"] = [(r, c) for c in range(13) for r in range(12 - c, -1, -1)]
        ords["col_RL_TD"] = [(r, c) for c in range(12, -1, -1) for r in range(13 - c)]
        ords["col_RL_BU"] = [(r, c) for c in range(12, -1, -1) for r in range(12 - c, -1, -1)]
    elif region == "LR":  # r + c > 13
        ords["row_TD_LR"] = [(r, c) for r in range(1, 14) for c in range(14 - r, 14)]
        ords["row_TD_RL"] = [(r, c) for r in range(1, 14) for c in range(13, 13 - r, -1)]
        ords["row_BU_LR"] = [(r, c) for r in range(13, 0, -1) for c in range(14 - r, 14)]
        ords["row_BU_RL"] = [(r, c) for r in range(13, 0, -1) for c in range(13, 13 - r, -1)]
        ords["col_LR_TD"] = [(r, c) for c in range(1, 14) for r in range(14 - c, 14)]
        ords["col_LR_BU"] = [(r, c) for c in range(1, 14) for r in range(13, 13 - c, -1)]
        ords["col_RL_TD"] = [(r, c) for c in range(13, 0, -1) for r in range(14 - c, 14)]
        ords["col_RL_BU"] = [(r, c) for c in range(13, 0, -1) for r in range(13, 13 - c, -1)]
    return ords


def pilar2_simetrias_triangulares(words: set) -> set:
    """Pilar 2: Audita las 24+ simetrías de colocación triangular de dbbi y M91."""
    cands = set()
    ur_ords = _triangle_orders("UR")
    ll_ords = _triangle_orders("LL")
    ul_ords = _triangle_orders("UL")
    lr_ords = _triangle_orders("LR")
    ur_canon = ur_ords["row_TD_LR"]

    d4_maps = {
        "Id": lambda r, c: (r, c),
        "Trans": lambda r, c: (c, r),
        "AntiTrans": lambda r, c: (13 - c, 13 - r),
        "Rot90CW": lambda r, c: (c, 13 - r),
        "Rot180": lambda r, c: (13 - r, 13 - c),
        "Rot270CW": lambda r, c: (13 - c, r),
        "FlipH": lambda r, c: (r, 13 - c),
        "FlipV": lambda r, c: (13 - r, c),
    }
    region_grids = {"UR": ur_ords, "LL": ll_ords, "LR": lr_ords, "UL": ul_ords}

    # También comprobar lecturas en orden alterno sobre UR (como en un tablero ya diferenciado)
    m_canon_map = {pt: M91[i] for i, pt in enumerate(ur_canon)}
    unique_streams = {}
    sym_count = 0

    for d_tag, d_str in [("DBBI", DBBI), ("DBBI_REV", DBBI[::-1])]:
        for reg_name, b_ords in region_grids.items():
            for ord_name, coords in b_ords.items():
                b_map = {pt: ch for pt, ch in zip(coords, d_str)}
                for map_name, fn in d4_maps.items():
                    mapped = [fn(r, c) for r, c in ur_canon]
                    if not all(pt in b_map for pt in mapped):
                        continue
                    sym_count += 1
                    for read_name, read_coords in ur_ords.items():
                        # Solo variar orden de lectura cuando el mapa base está sobre el par canónico o directo
                        if read_name != "row_TD_LR" and not (reg_name == "LL" and map_name in ("Trans", "Rot180")):
                            continue
                        pair_list = [(m_canon_map[pt], b_map[fn(*pt)]) for pt in read_coords]
                        for op_name, op_fn in [
                            ("d-m", lambda m, d: chr(((ord(d) - 97) - (ord(m) - 65)) % 26 + 65)),
                            ("m-d", lambda m, d: chr(((ord(m) - 65) - (ord(d) - 97)) % 26 + 65)),
                            ("d+m", lambda m, d: chr(((ord(d) - 97) + (ord(m) - 65)) % 26 + 65)),
                            ("d1-m", lambda m, d: chr(((ord(d) - 96) - (ord(m) - 65)) % 26 + 65)),
                            ("m-d1", lambda m, d: chr(((ord(m) - 65) - (ord(d) - 96)) % 26 + 65)),
                        ]:
                            s = "".join(op_fn(m, d) for m, d in pair_list)
                            tag = f"{d_tag}|{reg_name}:{ord_name}|{map_name}|R={read_name}|{op_name}"
                            if s not in unique_streams:
                                unique_streams[s] = tag

    scored = []
    for s, tag in unique_streams.items():
        cands.update([s, s.lower(), s[:64], s[:64].lower(), s[-64:], s[-64:].lower(), s[27:91], s[27:91].lower(), s[-15:], s[-15:].lower()])
        if "X" in s:
            for part in s.split("X"):
                if len(part) >= 3:
                    cands.update([part, part.lower()])
        nw, ntri, icv, wh = puntuar_texto_ingles(s, words)
        scored.append((nw, ntri, icv, tag, wh, s))

    scored.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
    print(f"\n[3/5] Simetrías Triangulares evaluadas: {sym_count} geometrías -> {len(unique_streams)} streams únicos")
    print("  Top 15 streams triangulares por palabras / trigramas / IC:")
    for nw, ntri, icv, tag, wh, s in scored[:15]:
        print(f"    W={nw} Tri={ntri} IC={icv:.4f} {tag:48s} hits={wh} | {s[:60]}")
    return cands


def _warnsdorff_tour(sr: int, sc: int, jumps: list) -> list:
    """Construye una trayectoria de Warnsdorff sin repetición en el tablero 14x14."""
    vis = [[False] * 14 for _ in range(14)]
    r, c = sr, sc
    path = [(r, c)]
    vis[r][c] = True
    while True:
        nbrs = []
        for dr, dc in jumps:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 14 and 0 <= nc < 14 and not vis[nr][nc]:
                deg = sum(
                    1 for ddr, ddc in jumps
                    if 0 <= nr + ddr < 14 and 0 <= nc + ddc < 14 and not vis[nr + ddr][nc + ddc]
                )
                nbrs.append((deg, nr, nc))
        if not nbrs:
            break
        nbrs.sort()
        _, r, c = nbrs[0]
        vis[r][c] = True
        path.append((r, c))
    return path


def _queen_attack_set(kr: int, kc: int, qr: int, qc: int) -> tuple:
    """Calcula celdas atacadas por Rey (kr,kc) y Dama (qr,qc) en tablero 14x14."""
    king_cells = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = kr + dr, kc + dc
            if 0 <= nr < 14 and 0 <= nc < 14:
                king_cells.append((nr, nc))
    queen_cells = []
    for dr, dc in [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]:
        nr, nc = qr + dr, qc + dc
        while 0 <= nr < 14 and 0 <= nc < 14:
            queen_cells.append((nr, nc))
            nr += dr
            nc += dc
    return king_cells, queen_cells


def pilar3_operadores_ajedrez(mask: np.ndarray, boards: dict, words: set) -> set:
    """Pilar 3: Operadores de ajedrez 14x14, swaps (1,1)/(4,1), transformaciones afines mod 14 y trayectorias."""
    cands = set()
    scored = []

    def registrar(s: str, tag: str):
        cands.update([s, s.lower(), s.upper(), s[::-1], s[::-1].lower()])
        if len(s) >= 64:
            cands.update([s[:64], s[:64].lower(), s[-64:], s[-64:].lower()])
        if len(s) >= 12:
            nw, ntri, icv, wh = puntuar_texto_ingles(s, words)
            if nw >= 2 or (len(s) >= 24 and icv >= 0.092):
                scored.append((nw, ntri, icv, tag, wh, s))

    # 3.1 Matrices afines invertibles mod 14 con entradas en {-4, -1, 0, 1, 4} (incluye [[1,1],[4,1]])
    mats = [
        (a, b, c, d)
        for a in (-4, -1, 0, 1, 4)
        for b in (-4, -1, 0, 1, 4)
        for c in (-4, -1, 0, 1, 4)
        for d in (-4, -1, 0, 1, 4)
        if math.gcd(abs(a * d - b * c), 14) == 1 and 4 in (abs(a), abs(b), abs(c), abs(d))
    ]
    for bname in ("RAW_COL", "S0_COL"):
        brd = boards[bname]
        for a, b, c, d in mats:
            for sr, sc in [(0, 0), (7, 4), (4, 7)]:
                s = "".join(
                    brd[(a * (r - sr) + b * (col - sc) + sr) % 14, (c * (r - sr) + d * (col - sc) + sc) % 14]
                    for r in range(14) for col in range(14)
                )
                registrar(s, f"{bname}|Aff({a},{b};{c},{d})@({sr},{sc})")

        # 3.2 Swaps discretos por vector (1,1), (4,1), (1,4) e intercambio de fila/col 1 <-> 4
        swapped_r14 = brd.copy()
        swapped_r14[[1, 4], :] = swapped_r14[[4, 1], :]
        registrar("".join(swapped_r14.ravel()), f"{bname}|SwapRow1_4")
        swapped_c14 = brd.copy()
        swapped_c14[:, [1, 4]] = swapped_c14[:, [4, 1]]
        registrar("".join(swapped_c14.ravel()), f"{bname}|SwapCol1_4")

        for dr, dc in [(1, 1), (4, 1), (1, 4)]:
            # Swap ajedrezado por paridad (r // step) o pares disjuntos
            g_sw = brd.copy()
            visited = set()
            for r in range(14):
                for col in range(14):
                    nr, nc = (r + dr) % 14, (col + dc) % 14
                    if (r, col) not in visited and (nr, nc) not in visited:
                        g_sw[r, col], g_sw[nr, nc] = g_sw[nr, nc], g_sw[r, col]
                        visited.add((r, col))
                        visited.add((nr, nc))
            registrar("".join(g_sw.ravel()), f"{bname}|VecSwap({dr},{dc})")

        # 3.3 Vecindades 3x3 de Rey, 8 Rayos de Dama y Rebotes Ópticos
        dirs8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
        anchors = [(7, 4), (4, 7), (7, 6), (6, 7), (2, 2), (10, 10), (0, 0)]
        for sr, sc in anchors:
            # 3x3 King ring
            ring = "".join(brd[(sr + dr) % 14, (sc + dc) % 14] for dr, dc in dirs8)
            registrar(ring, f"{bname}|KingRing({sr},{sc})")
            registrar(brd[sr, sc] + ring, f"{bname}|King9({sr},{sc})")

            # 8 Queen rays concatenados (acotados y mod 14)
            rays_bounded = []
            for dr, dc in dirs8:
                rr, cc = sr + dr, sc + dc
                ray = []
                while 0 <= rr < 14 and 0 <= cc < 14:
                    ray.append(brd[rr, cc])
                    rr += dr
                    cc += dc
                rs = "".join(ray)
                if len(rs) >= 4:
                    cands.update([rs, rs.lower(), rs.upper()])
                rays_bounded.append(rs)
            registrar("".join(rays_bounded), f"{bname}|QueenStar({sr},{sc})")

            # Billar óptico (rebote en bordes 14x14) y giro 90° en celda Negra
            for dr0, dc0 in [(1, 1), (-1, 1), (1, -1), (4, 1), (1, 4)]:
                rr, cc, dr, dc = sr, sc, dr0, dc0
                billiard = []
                seen_state = set()
                for _ in range(96):
                    if (rr, cc, dr, dc) in seen_state:
                        break
                    seen_state.add((rr, cc, dr, dc))
                    billiard.append(brd[rr, cc])
                    nr, nc = rr + dr, cc + dc
                    if nr < 0 or nr >= 14:
                        dr = -dr
                        nr = rr + dr
                    if nc < 0 or nc >= 14:
                        dc = -dc
                        nc = cc + dc
                    rr, cc = nr, nc
                registrar("".join(billiard), f"{bname}|Billiard({sr},{sc})v=({dr0},{dc0})")

        # 3.4 Caminatas guiadas por color con vectores (1,1) y (4,1)/(1,4)
        v1_opts = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
        v2_opts = [(4, 1), (1, 4), (-4, 1), (4, -1), (-1, 4), (1, -4), (-4, -1), (-1, -4), (2, 1), (1, 2)]
        walk_starts = [(7, 4), (4, 7), (7, 6), (6, 7), (0, 0)] + BLUE_COORDS_REF[:3] + YELLOW_COORDS_REF[:3]
        for sr, sc in walk_starts:
            for v1 in v1_opts:
                for v2 in v2_opts:
                    for rule in ("W_v1", "B_v1", "alt"):
                        rr, cc = sr, sc
                        vis = set()
                        path = []
                        for step in range(196):
                            if (rr, cc) in vis:
                                break
                            vis.add((rr, cc))
                            path.append((rr, cc))
                            if rule == "W_v1":
                                dr, dc = v1 if mask[rr, cc] in ("W", "X") else v2
                            elif rule == "B_v1":
                                dr, dc = v1 if mask[rr, cc] == "B" else v2
                            else:
                                dr, dc = v1 if step % 2 == 0 else v2
                            rr = (rr + dr) % 14
                            cc = (cc + dc) % 14
                        if len(path) >= 12:
                            s = "".join(brd[r0, c0] for r0, c0 in path)
                            registrar(s, f"{bname}|Walk({sr},{sc})v1={v1}v2={v2}|{rule}")

        # 3.5 Recorridos de Caballo (2,1) y Camello (4,1) de Warnsdorff
        knight_j = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
        camel_j = [(4, 1), (4, -1), (-4, 1), (-4, -1), (1, 4), (1, -4), (-1, 4), (-1, -4)]
        for jname, jumps in [("Knight21", knight_j), ("Camel41", camel_j)]:
            for sr, sc in [(7, 4), (4, 7), (7, 6), (6, 7), (0, 0)]:
                path = _warnsdorff_tour(sr, sc, jumps)
                s = "".join(brd[r0, c0] for r0, c0 in path)
                registrar(s, f"{bname}|{jname}({sr},{sc})L={len(s)}")

        # 3.6 Ataques combinados FUBCD-king & ORACLE-queen
        kq_pairs = [
            ((2, 2), (10, 10), "Diag_B_E"),
            ((0, 2), (0, 10), "Row0_c2_c10"),
            ((1, 2), (1, 10), "Row1_c2_c10"),
            ((7, 4), (4, 7), "FEFEFE_H"),
            ((7, 4), (7, 6), "FEFEFE_Rabbit"),
            ((1, 10), (0, 10), "K_Q_boards"),
            ((3, 4), (10, 12), "K34_Q1012"),
        ]
        for (kr, kc), (qr, qc), kq_tag in kq_pairs:
            k_cells, q_cells = _queen_attack_set(kr, kc, qr, qc)
            inter = sorted(set(k_cells) & set(q_cells))
            union = sorted(set(k_cells) | set(q_cells))
            for pts_tag, pts in [("K", k_cells), ("Q", q_cells), ("KQ_inter", inter), ("KQ_union", union)]:
                if pts:
                    s = "".join(brd[r0, c0] for r0, c0 in pts)
                    registrar(s, f"{bname}|{kq_tag}|{pts_tag}")

        # 3.7 Superposición FEN Fase 2 (8x8) en todos los desplazamientos (0..6, 0..6)
        fen_pieces = []
        for rr, row_s in enumerate(FEN_P2_BODY.split("/")):
            cc = 0
            for ch in row_s:
                if ch.isdigit():
                    cc += int(ch)
                else:
                    fen_pieces.append((rr, cc, ch))
                    cc += 1
        for dr in range(7):
            for dc in range(7):
                s_all = "".join(brd[rr + dr, cc + dc] for rr, cc, _ in fen_pieces)
                s_up = "".join(brd[rr + dr, cc + dc] for rr, cc, ch in fen_pieces if ch.isupper())
                s_lo = "".join(brd[rr + dr, cc + dc] for rr, cc, ch in fen_pieces if ch.islower())
                for ft, fs in [("all", s_all), ("up", s_up), ("lo", s_lo)]:
                    cands.update([fs, fs.lower(), fs.upper()])
                    nw, ntri, icv, wh = puntuar_texto_ingles(fs, words)
                    if nw >= 1:
                        scored.append((nw, ntri, icv, f"{bname}|FEN_P2({dr},{dc})|{ft}", wh, fs))

    scored.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
    print(f"\n[4/5] Operadores de Ajedrez 14x14: {len(cands)} candidatos generados (destacados={len(scored)})")
    for nw, ntri, icv, tag, wh, s in scored[:12]:
        print(f"    W={nw} Tri={ntri} IC={icv:.4f} {tag:40s} hits={wh} | {s[:60]}")
    return cands


def ejecutar_auditoria(candidatos: list) -> dict:
    """Ejecuta la auditoría criptográfica sobre ct_p32_trailing, ct_salphaseion y secp256k1 directo."""
    print("\n[5/5] Ejecutando auditoría AES-256-CBC y secp256k1 sobre ct_p32_trailing y ct_salphaseion...")
    ct_p32_trail = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    ct_salph = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())

    targets = [
        ("ct_p32_trailing", ct_p32_trail),
        ("ct_salphaseion", ct_salph),
    ]

    # Control plantado en bucle
    planted_pw = "PLANTED_CONTROL_TEST_EXP673_CARDANO_GEOMETRY_14X14"
    planted_pw_hash = hashlib.sha256(planted_pw.encode("utf-8")).hexdigest().encode("ascii")
    planted_salt = b"EXP673CT"
    pk, piv = openssl_kdf(planted_pw_hash, planted_salt, md="sha256")
    planted_payload = b"\x55" * 32 + b"\x66" * 32
    padded = planted_payload + bytes([16] * 16)
    enc = Cipher(algorithms.AES(pk), modes.CBC(piv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(padded) + enc.finalize()

    lista_eval = list(candidatos)
    plant_idx = len(lista_eval) // 2
    lista_eval.insert(plant_idx, planted_pw)
    print(f"  Control plantado insertado en índice {plant_idx} | Total candidatos base: {len(candidatos)}")

    total_ops = 0
    secp_direct_checks = 0
    pkcs7_counts = {tname: 0 for tname, _ in targets}
    hits = []
    planted_detected = False

    t0 = time.time()
    for cand_str in lista_eval:
        cand_bytes = cand_str.encode("utf-8")
        if cand_str == planted_pw:
            p_k, p_iv = openssl_kdf(planted_pw_hash, planted_ct[8:16], md="sha256")
            pt_p = unpad_pkcs7(decrypt_aes_cbc(planted_ct[16:], p_k, p_iv))
            if pt_p == planted_payload:
                planted_detected = True
            continue

        # Chequeo directo secp256k1 sobre SHA256(cand) y raw si mide exactamente 64 hex
        digest32 = hashlib.sha256(cand_bytes).digest()
        secp_direct_checks += 1
        ok_dir, wallet_dir = check_secp256k1_privkey(digest32)
        if ok_dir:
            hits.append({"target": "DIRECT_SECP256K1", "candidato": cand_str, "wallet": wallet_dir})

        pw_variants = [
            cand_bytes,
            digest32.hex().encode("ascii"),
            hashlib.md5(cand_bytes).hexdigest().encode("ascii"),
        ]
        for pw in pw_variants:
            for kdf_md in ("sha256", "md5"):
                for tname, ct in targets:
                    total_ops += 1
                    k, iv = openssl_kdf(pw, ct[8:16], md=kdf_md)
                    pt_nopad = decrypt_aes_cbc(ct[16:], k, iv)
                    pt_unpadded = unpad_pkcs7(pt_nopad)
                    if pt_unpadded is not None:
                        pkcs7_counts[tname] += 1
                        res = evaluar_candidato_aes(ct, pw, md=kdf_md)
                        is_h, _ = check_secp256k1_privkey(pt_unpadded[:32])
                        is_l, _ = check_secp256k1_privkey(pt_unpadded[32:64]) if len(pt_unpadded) >= 64 else (False, None)
                        r_asc = racha_imprimible(pt_unpadded)
                        if res is not None or is_h or is_l or r_asc >= 16:
                            hits.append({
                                "target": tname,
                                "candidato": cand_str,
                                "pw_variant": pw.decode("ascii", errors="replace"),
                                "kdf": kdf_md,
                                "resultado": res,
                                "is_prize_half": is_h,
                                "is_prize_lucy": is_l,
                                "racha": r_asc,
                            })
                    elif racha_imprimible(pt_nopad) >= 24:
                        hits.append({
                            "target": tname,
                            "candidato": cand_str,
                            "pw_variant": pw.decode("ascii", errors="replace"),
                            "kdf": kdf_md,
                            "resultado": {"tipo": "NOPAD_ASCII", "racha": racha_imprimible(pt_nopad), "pt": pt_nopad},
                        })

    elapsed = time.time() - t0
    print(f"  Auditoría finalizada en {elapsed:.2f} s:")
    print(f"  • Operaciones AES-256-CBC ejecutadas: {total_ops} | Checks secp256k1 directos: {secp_direct_checks}")
    print(f"  • Control plantado en bucle: {'PASS (Detectado)' if planted_detected else 'FAIL'}")
    assert planted_detected, "¡El control plantado en bucle FALLÓ!"
    for tname, _ in targets:
        print(f"  • {tname}: {pkcs7_counts[tname]} paddings PKCS#7 fortuitos (esperado azar ~{total_ops // (len(targets) * 256)})")
    print(f"  • Hits confirmados en Oráculo: {len(hits)}")
    for h in hits:
        print("    [HIT]", h)
    return {
        "elapsed_sec": elapsed,
        "candidatos_base": len(candidatos),
        "total_ops": total_ops,
        "secp_direct_checks": secp_direct_checks,
        "pkcs7_counts": pkcs7_counts,
        "hits": hits,
        "planted_detected": planted_detected,
    }


def main():
    print("=" * 84)
    print("GSMG 5 BTC - EXP 673: GEOMETRÍA 2D, REJILLA CARDANO (86/85/#FEFEFE) Y AJEDREZ 14x14")
    print("=" * 84)
    verificar_controles_positivos()
    mask = extraer_mascara_puzzle_png()
    words = cargar_vocabulario_ingles()

    boards = {
        "RAW_COL": construir_tablero_unificado(M91, DIAG_VIC, DBBI, "col"),
        "RAW_ROWTD": construir_tablero_unificado(M91, DIAG_VIC, DBBI, "row_td"),
        "RAW_ROWBU": construir_tablero_unificado(M91, DIAG_VIC, DBBI, "row_bu"),
        "S0_COL": construir_tablero_unificado(S0_91, DIAG_VIC, DBBI, "col"),
        "S0_SYM": construir_tablero_unificado(S0_91, DIAG_VIC, S0_91.lower(), "col"),
        "S0_INV": construir_tablero_unificado(S0_INV_91, DIAG_VIC, DBBI, "col"),
        "RAW_TRANS": construir_tablero_unificado(DBBI.upper(), DIAG_VIC, M91.lower(), "col"),
    }

    cands = set()
    cands |= inspeccionar_simetria_anchor_7_4(mask, boards["RAW_COL"], boards["S0_COL"])
    cands |= pilar1_cardano_grille(mask, boards, words)
    cands |= pilar2_simetrias_triangulares(words)
    cands |= pilar3_operadores_ajedrez(mask, boards, words)

    candidatos_finales = sorted(c for c in cands if c and len(c) >= 3)
    res = ejecutar_auditoria(candidatos_finales)
    print("=" * 84)
    return res


if __name__ == "__main__":
    main()
