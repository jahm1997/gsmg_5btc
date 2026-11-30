#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_14x14_triangle_fleissner.py
Frente 2: Auditoria geometrica unificada 14x14 (91 + 14 + 91 = 196),
proyeccion de mascaras de puzzle.png, rejillas giratorias de Fleissner
y verificacion en gsmg_oracle.py.
"""

from __future__ import annotations

import base64
import hashlib
import math
import os
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

ORACLE_TARGETS = ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")

PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2_ANS = "causality"
PHASE31_ANS = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
)
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
LASTWORDS_TOKEN = "lastwordsbeforearchichoice"
THISPASSWORD_TOKEN = "thispassword"
MATRIXS_TOKEN = "matrixsumlist"
ENTER_TOKEN = "enter"

PREV_PASSWORDS = {
    "P1": PHASE1_ANS,
    "P2": PHASE2_ANS,
    "P31": PHASE31_ANS,
    "P32": PHASE32_ANS,
    "SALPH_PRE": SALPH_ENTRY_PREIMAGE,
    "LASTWORDS": LASTWORDS_TOKEN,
    "THISPW": THISPASSWORD_TOKEN,
}

ALPHA26 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHA28_VIC = "FUBCDORA.LETHINGKYMVPS.JQZXW"
DIAG_14_CANON = "FUBCDORA.LETHI"


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def spiral_coords(nrows: int, ncols: int, start_corner: tuple[int, int] = (0, 0), ccw: bool = True) -> list[tuple[int, int]]:
    """Genera recorrido en espiral hacia adentro desde cualquiera de las 4 esquinas en sentido CCW o CW."""
    if start_corner == (0, 0):
        dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)] if ccw else [(0, 1), (1, 0), (0, -1), (-1, 0)]
    elif start_corner == (0, ncols - 1):
        dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)] if ccw else [(1, 0), (0, -1), (-1, 0), (0, 1)]
    elif start_corner == (nrows - 1, ncols - 1):
        dirs = [(-1, 0), (0, -1), (1, 0), (0, 1)] if ccw else [(0, -1), (-1, 0), (0, 1), (1, 0)]
    elif start_corner == (nrows - 1, 0):
        dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)] if ccw else [(-1, 0), (0, 1), (1, 0), (0, -1)]
    else:
        raise ValueError(f"Esquina invalida: {start_corner}")

    vis = [[False] * ncols for _ in range(nrows)]
    r, c = start_corner
    d = 0
    coords: list[tuple[int, int]] = []
    for _ in range(nrows * ncols):
        coords.append((r, c))
        vis[r][c] = True
        dr, dc = dirs[d]
        nr, nc = r + dr, c + dc
        if 0 <= nr < nrows and 0 <= nc < ncols and not vis[nr][nc]:
            r, c = nr, nc
        else:
            d = (d + 1) % 4
            dr, dc = dirs[d]
            r, c = r + dr, c + dc
    return coords


def ulam_center_coords(n: int = 14, start: tuple[int, int] = (7, 6), ccw: bool = True) -> list[tuple[int, int]]:
    """Espiral rectangular desde el centro hacia afuera dentro de una grilla n x n."""
    dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)] if ccw else [(0, 1), (1, 0), (0, -1), (-1, 0)]
    vis = [[False] * n for _ in range(n)]
    r, c = start
    coords = [(r, c)]
    vis[r][c] = True
    step = 1
    d = 0
    while len(coords) < n * n:
        for _ in range(2):
            dr, dc = dirs[d]
            for _ in range(step):
                r, c = r + dr, c + dc
                if 0 <= r < n and 0 <= c < n and not vis[r][c]:
                    vis[r][c] = True
                    coords.append((r, c))
            d = (d + 1) % 4
        step += 1
    return coords


def bits_to_bytes_msb(bits: list[int]) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i : i + 8]:
            v = (v << 1) | int(b)
        out.append(v)
    return bytes(out)


def extract_puzzle_png() -> dict:
    """Lee puzzle.png directamente y extrae dimensiones, colores 14x14, sumas y 24 yellowblueprimes."""
    png_path = BASE_DIR / "puzzle.png"
    img = Image.open(png_path)
    size_wh = img.size
    mode = img.mode
    arr = np.array(img.convert("RGB"))
    r, g, b = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    red_mask = (r > 150) & (g < 90) & (b < 90)
    red_rows = np.where(red_mask.mean(axis=1) > 0.5)[0]
    sep_y = int(red_rows.min()) if len(red_rows) else arr.shape[0]
    grid_img = arr[:sep_y]
    gh, gw = grid_img.shape[:2]
    ch, cw = gh / 14.0, gw / 14.0

    cmap = {
        (0, 0, 0): ("B", 1),
        (255, 255, 255): ("W", 0),
        (254, 254, 254): ("X", 0),
        (63, 72, 204): ("A", 1),
        (255, 242, 0): ("Y", 0),
    }
    col_mat = np.empty((14, 14), dtype="<U1")
    bin_mat = np.zeros((14, 14), dtype=np.int64)
    for row in range(14):
        y0, y1 = int(round(row * ch)), int(round((row + 1) * ch))
        for col in range(14):
            x0, x1 = int(round(col * cw)), int(round((col + 1) * cw))
            patch = grid_img[y0:y1, x0:x1]
            packed = (patch[..., 0].astype(np.int32) << 16) | (patch[..., 1].astype(np.int32) << 8) | patch[..., 2].astype(np.int32)
            vals, cnts = np.unique(packed, return_counts=True)
            dom_int = int(vals[cnts.argmax()])
            dom_rgb = ((dom_int >> 16) & 255, (dom_int >> 8) & 255, dom_int & 255)
            if dom_rgb not in cmap:
                raise ValueError(f"Color inesperado en ({row},{col}): {dom_rgb}")
            code, bit = cmap[dom_rgb]
            col_mat[row, col] = code
            bin_mat[row, col] = bit

    counts = Counter(col_mat.ravel().tolist())
    coords_by_color = {
        code: [(r0, c0) for r0 in range(14) for c0 in range(14) if col_mat[r0, c0] == code]
        for code in ("B", "W", "X", "A", "Y")
    }
    yb_coords = sorted(coords_by_color["A"] + coords_by_color["Y"])
    row_sums = [int(x) for x in bin_mat.sum(axis=1)]
    col_sums = [int(x) for x in bin_mat.sum(axis=0)]

    return {
        "size_wh": size_wh,
        "mode": mode,
        "sep_y": sep_y,
        "grid_shape": (gh, gw),
        "col_mat": col_mat,
        "bin_mat": bin_mat,
        "counts": dict(counts),
        "coords": coords_by_color,
        "yb_coords": yb_coords,
        "row_sums": row_sums,
        "col_sums": col_sums,
    }


def decode_vic_149(digits: str, board28: str = ALPHA28_VIC, markers: tuple[int, int] = (1, 4)) -> str:
    """Decodifica los 149 digitos de Fase 3.2 con tablero straddling checkerboard."""
    m1, m2 = str(markers[0]), str(markers[1])
    row0_cols = [str(d) for d in range(10) if str(d) not in (m1, m2)]
    table = {}
    for col_d, ch in zip(row0_cols, board28[:8]):
        table[col_d] = ch
    for i, ch in enumerate(board28[8:18]):
        table[m1 + str(i)] = ch
    for i, ch in enumerate(board28[18:28]):
        table[m2 + str(i)] = ch

    out = []
    i = 0
    while i < len(digits):
        if digits[i] in (m1, m2):
            out.append(table[digits[i : i + 2]])
            i += 2
        else:
            out.append(table[digits[i]])
            i += 1
    return "".join(out)


def verify_positive_controls(pz: dict) -> None:
    """Verifica controles positivos de gsmg_oracle.py, puzzle.png y control plantado."""
    print("=== [0] CONTROLES POSITIVOS ===")
    # Nota: gsmg_oracle.py aloja sus controles en __main__ (no exporta verify_positive_controls()).
    ct_p2 = load_ct("ct_phase2.txt")
    h_p2 = hashlib.sha256(PHASE2_ANS.encode("ascii")).hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    assert res_p2 and res_p2["tipo"] == "ASCII_TEXT" and res_p2["racha"] == 648 and res_p2["valido"] and res_p2["accepted"]

    ct_p32 = load_ct("ct_phase32.txt")
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("ascii")).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert res_p32 and res_p32["tipo"] == "ASCII_TEXT" and res_p32["racha"] == 447 and res_p32["valido"] and res_p32["accepted"]

    k2, iv2 = gsmg_oracle.openssl_kdf(h_p2, ct_p2[8:16], md="sha256")
    res_compat = gsmg_oracle.evaluate_plaintext(gsmg_oracle.decrypt_aes_cbc_key_iv(ct_p2[16:], k2, iv2))
    assert res_compat and res_compat["accepted"] and res_compat["valido"]

    sp0 = spiral_coords(14, 14, (0, 0), ccw=True)
    bits_192 = [int(pz["bin_mat"][r, c]) for r, c in sp0[:192]]
    url_dec = bits_to_bytes_msb(bits_192)
    assert url_dec == b"gsmg.io/theseedisplanted", url_dec

    assert gsmg_oracle.check_secp256k1_matches(b"\x00" * 64) is None

    print(f"  [PASS] ct_phase2.txt: {res_p2['tipo']} racha={res_p2['racha']}")
    print(f"  [PASS] ct_phase32.txt: {res_p32['tipo']} racha={res_p32['racha']}")
    print(f"  [PASS] decrypt_aes_cbc_key_iv + evaluate_plaintext: valido={res_compat['valido']}")
    print(f"  [PASS] puzzle.png espiral CCW 192 bits: {url_dec.decode('ascii')}")


def extract_components(pz: dict) -> dict:
    """Extrae M91, dbbi, faed y construye las diagonales candidatas de 14 chars."""
    print("\n=== [1] EXTRACCION EXACTA DE COMPONENTES ===")
    # 1. M91 directo desde ct_phase32.txt
    ct_p32 = load_ct("ct_phase32.txt")
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("ascii")).hexdigest().encode("ascii")
    pt_p32 = gsmg_oracle.unpad_pkcs7(gsmg_oracle.decrypt_aes_cbc(*((ct_p32[16:],) + gsmg_oracle.openssl_kdf(h_p32, ct_p32[8:16], "sha256"))))
    m_digits = re.search(rb"\r\n\r\n(\d{149})\r\n\r\n", pt_p32)
    assert m_digits is not None
    digits_149 = m_digits.group(1).decode("ascii")
    m91_decoded = decode_vic_149(digits_149)

    wt_text = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
    assert m91_decoded in wt_text
    assert len(m91_decoded) == 91
    assert not m91_decoded.startswith("F")
    print(f"  M91 VIC-149 exacto ({len(m91_decoded)} chars): {m91_decoded}")
    print(f"  Verificacion FINCASE...: len('F'+M91)={len('F'+m91_decoded)} (F inicial es errata externa; no figura en VIC-149 ni walkthrough)")

    m91_spaced = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
    m91_punct = "IN CASE YOU MANAGE TO CRACK THIS, THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF, AND THEY ALSO NEED FUNDS TO LIVE."

    # 2. dbbi y faed
    import json
    soup = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    dbbi = soup["dbbi"]
    faed = soup["faed"]
    assert len(dbbi) == 91 and len(faed) == 570
    print(f"  dbbi ({len(dbbi)} chars): {dbbi}")
    print(f"  faed ({len(faed)} chars): {faed[:40]}...{faed[-20:]}")

    # 3. puzzle.png
    print(f"  puzzle.png: {pz['size_wh']} {pz['mode']} | sep_y={pz['sep_y']} | top_grid={pz['grid_shape']}")
    print(f"  Conteos 14x14: {pz['counts']} (total={sum(pz['counts'].values())})")
    print(f"  row_sums ({len(pz['row_sums'])}): {pz['row_sums']} -> '{''.join(map(str, pz['row_sums']))}' | sum={sum(pz['row_sums'])}")
    print(f"  col_sums ({len(pz['col_sums'])}): {pz['col_sums']} -> '{''.join(map(str, pz['col_sums']))}' | sum={sum(pz['col_sums'])}")
    print(f"  24 yellowblueprimes: A(15)={pz['coords']['A']} | Y(9)={pz['coords']['Y']}")

    # 4. Diagonales candidatas de 14 chars
    cm, bm = pz["col_mat"], pz["bin_mat"]
    diag_bits = "".join(str(bm[i, i]) for i in range(14))
    adiag_bits = "".join(str(bm[i, 13 - i]) for i in range(14))
    diag_cols = "".join(cm[i, i] for i in range(14))
    adiag_cols = "".join(cm[i, 13 - i] for i in range(14))
    diag_hex_pad = hex(int(diag_bits, 2))[2:].zfill(4).ljust(14, "0")
    adiag_hex_pad = hex(int(adiag_bits, 2))[2:].zfill(4).ljust(14, "0")

    row_str = "".join(map(str, pz["row_sums"]))  # len 15
    col_str = "".join(map(str, pz["col_sums"]))  # len 16
    row_hex14 = "".join(f"{x:x}" for x in pz["row_sums"])  # 14 chars!
    col_hex14 = "".join(f"{x:x}" for x in pz["col_sums"])  # 14 chars!
    row_a14 = "".join(chr(ord("a") + x) for x in pz["row_sums"])
    col_a14 = "".join(chr(ord("a") + x) for x in pz["col_sums"])

    diags_14 = {
        "VIC_CANON": DIAG_14_CANON,
        "VIC_SLASH": "FUBCDORA/LETHI",
        "VIC_NODOT_DOT": "FUBCDORALETHI.",
        "VIC_ROW2": "NGKYMVPS.JQZXW",
        "VIC_ORACLE": "FUBCDORACLETHI",
        "PNG_DIAG_BITS": diag_bits,
        "PNG_ADIAG_BITS": adiag_bits,
        "PNG_DIAG_COLS": diag_cols,
        "PNG_ADIAG_COLS": adiag_cols,
        "MSUM_ROW_HEX14": row_hex14,
        "MSUM_COL_HEX14": col_hex14,
        "MSUM_ROW_A14": row_a14,
        "MSUM_COL_A14": col_a14,
        "MSUM_ROW_PRE14": row_str[:14],
        "MSUM_ROW_SUF14": row_str[1:],
        "MSUM_COL_PRE14": col_str[:14],
        "MSUM_COL_SUF14": col_str[2:],
        "BEAUFORT_KEY14": "THEMATRIXHASYO",
        "BEAUFORT_TAIL14": "EMATRIXHASYOU.",
    }
    for pad in (".", "_", " ", "0", "x", "9"):
        diags_14[f"MSUM_ROW13_{pad}"] = row_str[:13] + pad
        diags_14[f"MSUM_COL13_{pad}"] = col_str[:13] + pad
    # Subcadenas de 14 chars de claves maestras
    for name, val in [
        ("P1", PHASE1_ANS),
        ("P2", PHASE2_ANS + "causality"[:5]),
        ("P31", PHASE31_ANS),
        ("P32", PHASE32_ANS),
        ("SALPH", SALPH_ENTRY_PREIMAGE),
        ("LASTW", LASTWORDS_TOKEN),
        ("THISP", THISPASSWORD_TOKEN),
        ("MSUM", MATRIXS_TOKEN + "."),
    ]:
        if len(val) >= 14:
            diags_14[f"KEY_{name}_PRE14"] = val[:14]
            diags_14[f"KEY_{name}_SUF14"] = val[-14:]
    diags_14["PNG_DIAG_HEXPAD"] = diag_hex_pad
    diags_14["PNG_ADIAG_HEXPAD"] = adiag_hex_pad

    for k, v in diags_14.items():
        assert len(v) == 14, f"{k} len={len(v)} ({v})"
    print(f"  Diagonales candidatas de 14 chars construidas: {len(diags_14)}")

    return {
        "m91": m91_decoded,
        "m91_spaced": m91_spaced,
        "m91_punct": m91_punct,
        "digits_149": digits_149,
        "dbbi": dbbi,
        "faed": faed,
        "diags_14": diags_14,
    }


def _ic(seq: str) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    cnt = Counter(seq)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def _chi2_uniform(seq: str, alphabet_size: int) -> float:
    n = len(seq)
    exp = n / alphabet_size
    cnt = Counter(seq)
    return sum((c - exp) ** 2 / exp for c in cnt.values()) + (alphabet_size - len(cnt)) * exp


def _max_period_ic(seq: str, p_min: int = 2, p_max: int = 20) -> tuple[float, int]:
    best_ic, best_p = 0.0, 0
    for p in range(p_min, p_max + 1):
        cols = [seq[i::p] for i in range(p)]
        avg = sum(_ic(col) for col in cols) / p
        if avg > best_ic:
            best_ic, best_p = avg, p
    return best_ic, best_p


def run_route1_mirror_and_nulls(m91: str, dbbi: str) -> dict:
    """Ruta 1: Espejo transpuesto bajo las 8 simetrias D4 y ordenes triangulares vs 1000 nulos."""
    print("\n=== [2.1] RUTA 1: ESPEJO TRANSPUESTO D4 + 1000 PERMUTACIONES NULAS ===")
    # Ordenes de llenado para el triangulo superior UR (r < c) y sus 4 regiones D4
    ur_row = [(r, c) for r in range(13) for c in range(r + 1, 14)]
    ur_col = [(r, c) for c in range(1, 14) for r in range(c)]

    ll_col = [(r, c) for c in range(13) for r in range(c + 1, 14)]
    ll_row_td = [(r, c) for r in range(1, 14) for c in range(r)]
    ll_row_bu = [(r, c) for r in range(13, 0, -1) for c in range(r)]
    ll_col_bu = [(r, c) for c in range(12, -1, -1) for r in range(c + 1, 14)]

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

    # Llenado de las 4 regiones triangulares bajo fila/col y simetria
    def coords_in_region(tri_set: set[tuple[int, int]], mode: str) -> list[tuple[int, int]]:
        if mode == "row_td":
            return sorted(tri_set, key=lambda x: (x[0], x[1]))
        if mode == "row_bu":
            return sorted(tri_set, key=lambda x: (-x[0], x[1]))
        if mode == "col_td":
            return sorted(tri_set, key=lambda x: (x[1], x[0]))
        if mode == "col_bu":
            return sorted(tri_set, key=lambda x: (-x[1], x[0]))
        raise ValueError(mode)

    vic28_idx = {ch: i for i, ch in enumerate(ALPHA28_VIC)}
    diag14_idx = {ch: i for i, ch in enumerate(DIAG_14_CANON)}
    alpha27 = ALPHA26 + "."

    def eval_ops(pairs: list[tuple[str, str]]) -> dict[str, tuple[str, int]]:
        """Aplica todas las operaciones entre (m, d) y retorna dict[op_name] -> (stream, alphabet_size)."""
        m_idx = [ord(m) - 65 for m, _ in pairs]
        d_idx0 = [ord(d) - 97 for _, d in pairs]  # a=0..i=8
        d_idx1 = [x + 1 for x in d_idx0]         # a=1..i=9

        out = {}
        out["bft_d_m_26"] = ("".join(ALPHA26[(d - m) % 26] for m, d in zip(m_idx, d_idx0)), 26)
        out["vig_m_d_26"] = ("".join(ALPHA26[(m - d) % 26] for m, d in zip(m_idx, d_idx0)), 26)
        out["add_m_d_26"] = ("".join(ALPHA26[(m + d) % 26] for m, d in zip(m_idx, d_idx0)), 26)
        out["bft_d1_m_26"] = ("".join(ALPHA26[(d - m) % 26] for m, d in zip(m_idx, d_idx1)), 26)
        out["add_m_d1_26"] = ("".join(ALPHA26[(m + d) % 26] for m, d in zip(m_idx, d_idx1)), 26)
        out["sub_m_d1_26"] = ("".join(ALPHA26[(m - d) % 26] for m, d in zip(m_idx, d_idx1)), 26)

        out["add_mod9"] = ("".join(str((m + d) % 9) for m, d in zip(m_idx, d_idx0)), 9)
        out["sub_mod9"] = ("".join(str((m - d) % 9) for m, d in zip(m_idx, d_idx0)), 9)
        out["bft_mod9"] = ("".join(str((d - m) % 9) for m, d in zip(m_idx, d_idx0)), 9)

        out["add_mod27"] = ("".join(alpha27[(m + d) % 27] for m, d in zip(m_idx, d_idx0)), 27)
        out["sub_mod27"] = ("".join(alpha27[(m - d) % 27] for m, d in zip(m_idx, d_idx0)), 27)
        out["bft_mod27"] = ("".join(alpha27[(d - m) % 27] for m, d in zip(m_idx, d_idx0)), 27)

        out["xor_ascii_ul"] = ("".join(f"{ord(m) ^ ord(d):02x}" for m, d in pairs), 16)
        out["xor_ascii_uu"] = ("".join(f"{ord(m) ^ ord(d.upper()):02x}" for m, d in pairs), 16)
        out["xor_idx"] = ("".join(ALPHA26[(m ^ d) % 26] for m, d in zip(m_idx, d_idx0)), 26)

        out["vic28_add"] = ("".join(ALPHA28_VIC[(vic28_idx[m] + d) % 28] for m, d in zip([p[0] for p in pairs], d_idx0)), 28)
        out["vic28_sub"] = ("".join(ALPHA28_VIC[(vic28_idx[m] - d) % 28] for m, d in zip([p[0] for p in pairs], d_idx0)), 28)
        out["vic28_bft"] = ("".join(ALPHA28_VIC[(d - vic28_idx[m]) % 28] for m, d in zip([p[0] for p in pairs], d_idx0)), 28)

        # Indexacion mediante FUBCDORA.LETHI (posicion de m si existe en diag14, desplazada por d)
        out["diag14_shift"] = ("".join(DIAG_14_CANON[(diag14_idx[m] + d) % 14] if m in diag14_idx else m for m, d in zip([p[0] for p in pairs], d_idx0)), 26)
        out["diag14_key_bft"] = ("".join(ALPHA26[(ord(DIAG_14_CANON[(i + d) % 14]) - 65 - m) % 26] for i, (m, d) in enumerate(zip(m_idx, d_idx0))), 26)
        return out

    # Ensamblar todas las geometrias D4 x ordenes de llenado
    pairings: dict[str, list[tuple[str, str]]] = {}
    for m_name, m_coords in [("M_row", ur_row), ("M_col", ur_col)]:
        m_map = {pt: ch for pt, ch in zip(m_coords, m91)}
        for g_name, g_fn in d4_maps.items():
            target_tri = {g_fn(r, c) for r, c in m_coords}
            for d_mode in ("col_td", "row_td", "row_bu", "col_bu"):
                d_coords = coords_in_region(target_tri, d_mode)
                d_map = {pt: ch for pt, ch in zip(d_coords, dbbi)}
                pairs = [(m_map[pt], d_map[g_fn(*pt)]) for pt in m_coords]
                pairings[f"{m_name}|{g_name}|D_{d_mode}"] = pairs

    # Incluir explicitamente (r,c)<->(c,r) con dbbi en LL (col_td, row_td, row_bu)
    for d_name, d_coords in [("LL_col", ll_col), ("LL_rowTD", ll_row_td), ("LL_rowBU", ll_row_bu), ("LL_colBU", ll_col_bu)]:
        d_map = {pt: ch for pt, ch in zip(d_coords, dbbi)}
        for m_name, m_coords in [("M_row", ur_row), ("M_col", ur_col)]:
            m_map = {pt: ch for pt, ch in zip(m_coords, m91)}
            pairings[f"{m_name}|MirrorTranspose|{d_name}"] = [(m_map[r, c], d_map[c, r]) for r, c in m_coords]

    obs_records = []
    extracted_cands = set()
    for p_tag, pairs in pairings.items():
        ops = eval_ops(pairs)
        for op_name, (seq, alpha_sz) in ops.items():
            # Evitar metricas en strings hex duplicados (182 chars) vs simbolos reales (91 chars)
            if alpha_sz in (9, 26, 27, 28):
                ic_val = _ic(seq)
                max_f = max(Counter(seq).values()) / len(seq)
                chi2 = _chi2_uniform(seq, alpha_sz)
                pic, best_p = _max_period_ic(seq, 2, 20)
                obs_records.append((ic_val, chi2, pic, best_p, max_f, alpha_sz, f"{p_tag}|{op_name}", seq))
            extracted_cands.add(seq)
            extracted_cands.add(seq.lower())
            if len(seq) == 91:
                extracted_cands.update([seq[:64], seq[-64:], seq[27:91]])
            if "YOUWON" in seq or "DESK" in seq:
                for sub in ("YOUWON", "DESK", seq[21:27], seq[71:75]):
                    extracted_cands.add(sub)

    # Separar analisis por familia alfabetica exacta (mod26, mod27, vic28, mod9)
    obs_mod26 = [r for r in obs_records if r[5] == 26]
    obs_mod27 = [r for r in obs_records if r[5] == 27]
    obs_vic28 = [r for r in obs_records if r[5] == 28]
    obs_mod9 = [r for r in obs_records if r[5] == 9]

    best_26_ic = max(obs_mod26, key=lambda x: x[0])
    best_26_pic = max(obs_mod26, key=lambda x: x[2])
    best_27_ic = max(obs_mod27, key=lambda x: x[0])
    best_28_ic = max(obs_vic28, key=lambda x: x[0])
    best_mod9_ic = max(obs_mod9, key=lambda x: x[0])

    # Simulacion Monte Carlo: 1000 permutaciones nulas de dbbi emparejadas con M91 por cada familia exacta
    rng = random.Random(42)
    dbbi_list = list(dbbi)
    m91_idx = [ord(c) - 65 for c in m91]
    m91_vic = [vic28_idx[c] for c in m91]

    null_ic_26, null_chi_26, null_pic_26, null_maxf_26 = [], [], [], []
    null_ic_27 = []
    null_ic_28 = []
    null_ic_9 = []
    for _ in range(1000):
        rng.shuffle(dbbi_list)
        d0 = [ord(c) - 97 for c in dbbi_list]
        s26 = "".join(ALPHA26[(d - m) % 26] for m, d in zip(m91_idx, d0))
        s27 = "".join(alpha27[(d - m) % 27] for m, d in zip(m91_idx, d0))
        s28 = "".join(ALPHA28_VIC[(d - mv) % 28] for mv, d in zip(m91_vic, d0))
        s9 = "".join(str((d - m) % 9) for m, d in zip(m91_idx, d0))
        null_ic_26.append(_ic(s26))
        null_chi_26.append(_chi2_uniform(s26, 26))
        null_pic_26.append(_max_period_ic(s26, 2, 20)[0])
        null_maxf_26.append(max(Counter(s26).values()) / 91.0)
        null_ic_27.append(_ic(s27))
        null_ic_28.append(_ic(s28))
        null_ic_9.append(_ic(s9))

    def z_and_p(obs_val: float, null_vals: list[float]) -> tuple[float, float, float, float]:
        mu = sum(null_vals) / len(null_vals)
        sd = math.sqrt(sum((x - mu) ** 2 for x in null_vals) / len(null_vals))
        z = (obs_val - mu) / sd if sd > 0 else 0.0
        p = sum(1 for x in null_vals if x >= obs_val) / len(null_vals)
        return mu, sd, z, p

    mu_ic, sd_ic, z_ic, p_ic = z_and_p(best_26_ic[0], null_ic_26)
    mu_pic, sd_pic, z_pic, p_pic = z_and_p(best_26_pic[2], null_pic_26)
    mu_chi, sd_chi, z_chi, p_chi = z_and_p(best_26_ic[1], null_chi_26)
    mu_mf, sd_mf, z_mf, p_mf = z_and_p(best_26_ic[4], null_maxf_26)
    mu_ic27, sd_ic27, z_ic27, p_ic27 = z_and_p(best_27_ic[0], null_ic_27)
    mu_ic28, sd_ic28, z_ic28, p_ic28 = z_and_p(best_28_ic[0], null_ic_28)
    mu_ic9, sd_ic9, z_ic9, p_ic9 = z_and_p(best_mod9_ic[0], null_ic_9)

    print(f"  Emparejamientos D4xOrden: {len(pairings)} | Streams alfabeticos evaluados: {len(obs_records)}")
    print(f"  [Mod 26] Max IC    = {best_26_ic[0]:.5f} ({best_26_ic[6]}) | null={mu_ic:.5f}+-{sd_ic:.5f} | z={z_ic:+.2f}, p={p_ic:.3f}")
    print(f"  [Mod 26] Chi2      = {best_26_ic[1]:.2f} | null={mu_chi:.2f}+-{sd_chi:.2f} | z={z_chi:+.2f}, p={p_chi:.3f}")
    print(f"  [Mod 26] MaxFrq    = {best_26_ic[4]:.4f} | null={mu_mf:.4f}+-{sd_mf:.4f} | z={z_mf:+.2f}, p={p_mf:.3f}")
    print(f"  [Mod 26] MaxPerIC  = {best_26_pic[2]:.5f} (p={best_26_pic[3]}, {best_26_pic[6]}) | null={mu_pic:.5f}+-{sd_pic:.5f} | z={z_pic:+.2f}, p={p_pic:.3f}")
    print(f"  [Mod 27] Max IC    = {best_27_ic[0]:.5f} ({best_27_ic[6]}) | null={mu_ic27:.5f}+-{sd_ic27:.5f} | z={z_ic27:+.2f}, p={p_ic27:.3f}")
    print(f"  [VIC 28] Max IC    = {best_28_ic[0]:.5f} ({best_28_ic[6]}) | null={mu_ic28:.5f}+-{sd_ic28:.5f} | z={z_ic28:+.2f}, p={p_ic28:.3f} (2 puntos '.' en VIC28)")
    print(f"  [Mod 9]  Max IC    = {best_mod9_ic[0]:.5f} ({best_mod9_ic[6]}) | null={mu_ic9:.5f}+-{sd_ic9:.5f} | z={z_ic9:+.2f}, p={p_ic9:.3f}")
    print(f"  Top Mod26 MaxIC: {best_26_ic[7]}")

    # Verificar el famoso s0 canonico
    s0_canon = "".join(ALPHA26[(ord(d) - 97 - (ord(m) - 65)) % 26] for m, d in zip(m91, dbbi))
    print(f"  s0 canonico (M_row <-> LL_col, d-m mod 26): IC={_ic(s0_canon):.5f} | {s0_canon}")

    return {
        "cands": extracted_cands,
        "best_26_ic": best_26_ic,
        "best_26_pic": best_26_pic,
        "best_28_ic": best_28_ic,
        "best_mod9_ic": best_mod9_ic,
        "stats_ic": (mu_ic, sd_ic, z_ic, p_ic),
        "stats_pic": (mu_pic, sd_pic, z_pic, p_pic),
        "stats_ic28": (mu_ic28, sd_ic28, z_ic28, p_ic28),
        "stats_mod9": (mu_ic9, sd_ic9, z_ic9, p_ic9),
    }


def assemble_14x14(upper_91: str, diag_14: str, lower_91: str, lower_mode: str = "col") -> np.ndarray:
    grid = np.empty((14, 14), dtype="<U1")
    for i in range(14):
        grid[i, i] = diag_14[i]
    k = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid[r, c] = upper_91[k]
            k += 1
    k = 0
    if lower_mode == "col":
        for c in range(13):
            for r in range(c + 1, 14):
                grid[r, c] = lower_91[k]
                k += 1
    elif lower_mode == "row_td":
        for r in range(1, 14):
            for c in range(r):
                grid[r, c] = lower_91[k]
                k += 1
    elif lower_mode == "row_bu":
        for r in range(13, 0, -1):
            for c in range(r):
                grid[r, c] = lower_91[k]
                k += 1
    else:
        raise ValueError(lower_mode)
    return grid


def run_route2_spirals_and_borders(m91: str, dbbi: str, diags_14: dict[str, str]) -> set[str]:
    """Ruta 2: 8 espirales hacia adentro, 8 hacia afuera, Ulam centro, diagonales y bordes."""
    print("\n=== [2.2] RUTA 2: ESPIRAL DE FASE 0, DIAGONALES Y BORDES ===")
    cands = set()
    corners = [(0, 0), (0, 13), (13, 13), (13, 0)]
    inward_orders = []
    for corner in corners:
        for ccw in (True, False):
            inward_orders.append((f"in_{corner}_{'CCW' if ccw else 'CW'}", spiral_coords(14, 14, corner, ccw)))

    outward_orders = [(name.replace("in_", "out_"), coords[::-1]) for name, coords in inward_orders]
    ulam_orders = [
        (f"ulam_{st}_{'CCW' if ccw else 'CW'}", ulam_center_coords(14, st, ccw))
        for st in ((6, 6), (6, 7), (7, 6), (7, 7))
        for ccw in (True, False)
    ]

    # Tablero canonico con diagonal VIC
    g_canon = assemble_14x14(m91, DIAG_14_CANON, dbbi, "col")
    # Verificar borde derecho escalonado y columna 12 / 13
    row_slices = ["".join(g_canon[r, r + 1 :]) for r in range(13)]
    col11 = "".join(g_canon[r, 11] for r in range(14))
    col12 = "".join(g_canon[r, 12] for r in range(14))
    col13 = "".join(g_canon[r, 13] for r in range(14))
    adiag_canon = "".join(g_canon[i, 13 - i] for i in range(14))
    print(f"  Punta triangulo sup filas 8..12: {row_slices[8:]}")
    print(f"  Col 11={col11} | Col 12={col12} | Col 13={col13}")
    print(f"  Antidiagonal tablero canonico (r+c=13): {adiag_canon}")

    cands.update([col11, col12, col13, adiag_canon, "".join(row_slices[8:])])
    for rs in row_slices[8:]:
        cands.add(rs)

    # Barrer todas las diagonales candidatas x lower_modes sobre las espirales
    for diag_name, diag_val in diags_14.items():
        for lmode in ("col", "row_td", "row_bu"):
            if lmode != "col" and diag_name != "VIC_CANON":
                continue
            g = assemble_14x14(m91, diag_val, dbbi, lmode)
            for oname, coords in inward_orders + outward_orders + ulam_orders:
                s = "".join(g[r, c] for r, c in coords)
                cands.update([s, s.lower(), s[:64], s[-64:], s[:192], s[4:]])
            adiag = "".join(g[i, 13 - i] for i in range(14))
            cands.update([adiag, adiag.lower(), diag_val, diag_val.lower()])

    print(f"  Cadenas unicas acumuladas tras Ruta 2: {len(cands)}")
    return cands


def _apply_d4(mat: np.ndarray) -> dict[str, np.ndarray]:
    out = {}
    for k in range(4):
        rot = np.rot90(mat, -k)
        out[f"r{k * 90}"] = rot
        out[f"r{k * 90}_fh"] = np.fliplr(rot)
    return out


def _fold_faed_variants(faed: str, dbbi: str) -> dict[str, list[np.ndarray]]:
    """Pliega faed (570) y dbbi+faed (661) en 14x40, 14x41, 3x196 y grillas 14x14."""
    variants: dict[str, list[np.ndarray]] = {}

    def to_grid(s: str, rows: int, cols: int) -> np.ndarray:
        return np.array(list(s)).reshape((rows, cols))

    # 14x40 (560) dejando 10
    variants["faed_14x40_pre"] = [to_grid(faed[:560], 14, 40)]
    variants["faed_14x40_suf"] = [to_grid(faed[10:], 14, 40)]
    # 14x41 (574) con relleno
    for pad in (".", "0", "a", faed[:4]):
        s574 = faed + (pad * 4 if len(pad) == 1 else pad)
        variants[f"faed_14x41_{pad}"] = [to_grid(s574, 14, 41)]
    # 3x196 (588) con relleno y bloques consecutivos 14x14
    for pad_lbl, s588 in [
        ("dot", faed + "." * 18),
        ("zero", faed + "0" * 18),
        ("wrap", faed + faed[:18]),
    ]:
        variants[f"faed_3x196_{pad_lbl}"] = [to_grid(s588[i * 196 : (i + 1) * 196], 14, 14) for i in range(3)]
    variants["faed_tail196"] = [to_grid(faed[570 - 196 :], 14, 14)]

    # dbbi + faed = 661 chars -> segmentos de 196
    df = dbbi + faed
    variants["df_3x196"] = [to_grid(df[i * 196 : (i + 1) * 196], 14, 14) for i in range(3)]
    variants["df_tail196"] = [to_grid(df[len(df) - 196 :], 14, 14)]
    return variants


def run_route3_4_and_fleissner(pz: dict, m91: str, dbbi: str, faed: str) -> dict:
    """Rutas 3 y 4 (proyeccion de mascaras de puzzle.png) y Rejillas Giratorias de Fleissner."""
    print("\n=== [2.3] RUTAS 3-4 (MASCARAS puzzle.png) Y REJILLA FLEISSNER ===")
    cm = pz["col_mat"]
    cands = set()

    # 1. Tableros 14x14 base
    g_raw = assemble_14x14(m91, DIAG_14_CANON, dbbi, "col")
    s0_91 = "".join(ALPHA26[(ord(d) - 97 - (ord(m) - 65)) % 26] for m, d in zip(m91, dbbi))
    g_s0 = assemble_14x14(s0_91, DIAG_14_CANON, dbbi, "col")
    g_rowbu = assemble_14x14(m91, DIAG_14_CANON, dbbi, "row_bu")

    sp0 = spiral_coords(14, 14, (0, 0), ccw=True)
    row_coords = [(r, c) for r in range(14) for c in range(14)]
    col_coords = [(r, c) for c in range(14) for r in range(14)]

    mask_sets = {
        "B": {"B"},
        "W": {"W"},
        "WX": {"W", "X"},
        "A": {"A"},
        "Y": {"Y"},
        "AY24": {"A", "Y"},
        "BA": {"B", "A"},
        "WY": {"W", "Y"},
        "X": {"X"},
    }

    # Proyeccion sobre tableros 14x14
    d4_masks = _apply_d4(cm)
    for b_lbl, brd in [("RAW", g_raw), ("S0", g_s0), ("ROWBU", g_rowbu)]:
        for d4_lbl, m_d4 in d4_masks.items():
            for m_lbl, mset in mask_sets.items():
                for ord_lbl, coords in [("row", row_coords), ("col", col_coords), ("sp", sp0)]:
                    ext = "".join(brd[r, c] for r, c in coords if m_d4[r, c] in mset)
                    if ext:
                        cands.update([ext, ext.lower(), ext[::-1], ext[::-1].lower()])

    # Proyeccion sobre faed plegado (14x40, 14x41, 3x196)
    folded = _fold_faed_variants(faed, dbbi)
    cands.update([faed[:10], faed[560:]])  # restos de 14x40
    for f_lbl, grids in folded.items():
        for gi, fg in enumerate(grids):
            nrows, ncols = fg.shape
            for m_lbl, mset in mask_sets.items():
                # Proyeccion tiling horizontal (para 14x40 y 14x41) o directa (14x14)
                ext = "".join(fg[r, c] for r in range(nrows) for c in range(ncols) if cm[r, c % 14] in mset)
                if ext:
                    cands.update([ext, ext.upper()])

    # Analisis Fleissner sobre mascaras de puzzle.png y cuadrantes 7x7
    print("  --- Auditoria Fleissner (4 rotaciones sobre 14x14 = 196) ---")
    fleissner_audit = {}
    fleissner_grilles: dict[str, np.ndarray] = {}

    def check_fleissner(hole_bool: np.ndarray) -> tuple[int, int, int, int]:
        hits = sum(np.rot90(hole_bool, -k).astype(int) for k in range(4))
        holes = int(hole_bool.sum())
        covered = int((hits > 0).sum())
        collisions = int((hits > 1).sum())
        uncovered = 196 - covered
        return holes, covered, collisions, uncovered

    for m_lbl, mset in mask_sets.items():
        hb = np.isin(cm, list(mset))
        h, cov, col, unc = check_fleissner(hb)
        fleissner_audit[m_lbl] = (h, cov, col, unc)
        print(f"    Mascara {m_lbl:4s}: holes={h:3d} | 4x_covered={cov:3d}/196 | colisiones={col:3d} | sin_cubrir={unc:3d}")

    # Cuadrantes 7x7 (cada cuadrante es una rejilla Fleissner exacta 49/196 con 0 colisiones)
    q_slices = {
        "Q0_TL": (slice(0, 7), slice(0, 7)),
        "Q1_TR": (slice(0, 7), slice(7, 14)),
        "Q2_BL": (slice(7, 14), slice(0, 7)),
        "Q3_BR": (slice(7, 14), slice(7, 14)),
    }
    for qname, (rs, cs) in q_slices.items():
        hb = np.zeros((14, 14), dtype=bool)
        hb[rs, cs] = True
        h, cov, col, unc = check_fleissner(hb)
        fleissner_audit[qname] = (h, cov, col, unc)
        fleissner_grilles[qname] = hb
        assert (h, cov, col, unc) == (49, 196, 0, 0)

    # Construccion determinista de rejillas Fleissner 49-huecos desde orbitas 4-rotacionales de puzzle.png
    # Hay 49 orbitas disjuntas de tamano 4: (r, c), (c, 13-r), (13-r, 13-c), (13-c, r) para 0<=r<7, 0<=c<7
    orbits = []
    for r in range(7):
        for c in range(7):
            orbits.append([(r, c), (c, 13 - r), (13 - r, 13 - c), (13 - c, r)])

    for prio_name, prio_order in [
        ("PRIO_XAYBW", {"X": 0, "A": 1, "Y": 2, "B": 3, "W": 4}),
        ("PRIO_AYWBX", {"A": 0, "Y": 1, "W": 2, "B": 3, "X": 4}),
        ("PRIO_BAWYX", {"B": 0, "A": 1, "W": 2, "Y": 3, "X": 4}),
        ("PRIO_WAYBX", {"W": 0, "A": 1, "Y": 2, "B": 3, "X": 4}),
    ]:
        hb = np.zeros((14, 14), dtype=bool)
        for orb in orbits:
            best_pt = min(orb, key=lambda pt: prio_order[cm[pt]])
            hb[best_pt] = True
        h, cov, col, unc = check_fleissner(hb)
        assert (h, cov, col, unc) == (49, 196, 0, 0)
        fleissner_grilles[prio_name] = hb

    # Lectura con mascaras giratorias (Fleissner validas + casi-validas como A/Y/AY24)
    all_rot_masks = dict(fleissner_grilles)
    for k_m in ("A", "Y", "AY24", "B", "WX"):
        all_rot_masks[f"COLOR_{k_m}"] = np.isin(cm, list(mask_sets[k_m]))

    target_196_boards = {
        "UNIFIED_RAW": g_raw,
        "UNIFIED_S0": g_s0,
        "UNIFIED_ROWBU": g_rowbu,
        "FAED_0_196": folded["faed_3x196_dot"][0],
        "FAED_196_392": folded["faed_3x196_dot"][1],
        "FAED_392_570dot": folded["faed_3x196_dot"][2],
        "FAED_TAIL196": folded["faed_tail196"][0],
        "DF_0_196": folded["df_3x196"][0],
        "DF_196_392": folded["df_3x196"][1],
        "DF_392_588": folded["df_3x196"][2],
        "DF_TAIL196": folded["df_tail196"][0],
    }

    for b_lbl, brd in target_196_boards.items():
        for m_lbl, hb in all_rot_masks.items():
            for dir_lbl, ks in [("CW", (0, 1, 2, 3)), ("CCW", (0, 3, 2, 1))]:
                for ord_lbl, coords in [("row", row_coords), ("sp", sp0)]:
                    seq = "".join(
                        brd[r, c]
                        for k in ks
                        for r, c in coords
                        if np.rot90(hb, -k)[r, c]
                    )
                    if seq:
                        cands.update([seq, seq.lower(), seq.upper()])
                        if len(seq) >= 64:
                            cands.update([seq[:64], seq[-64:]])
                        if m_lbl == "COLOR_AY24" and ord_lbl == "row" and b_lbl in ("UNIFIED_RAW", "UNIFIED_S0", "FAED_0_196"):
                            print(f"    [AY24 4-rot {dir_lbl}] {b_lbl}: {seq}")

    print(f"  Rejillas Fleissner validas 49/196 probadas: {len(fleissner_grilles)} | Cands acumulados: {len(cands)}")
    return {"cands": cands, "fleissner_audit": fleissner_audit}


ASCII_RUN24_RE = re.compile(rb"[\x20-\x7e\t\r\n]{24,}")


def _ebcdic_trans(enc: str) -> bytes:
    tbl = bytearray(256)
    for b in range(256):
        dec = bytes([b]).decode(enc, errors="ignore").encode("latin1")
        tbl[b] = ord("1") if (len(dec) == 1 and (32 <= dec[0] <= 126 or dec[0] in (9, 10, 13))) else ord("0")
    return bytes(tbl)


CP037_T = _ebcdic_trans("cp037")
CP500_T = _ebcdic_trans("cp500")
ONES24_RE = re.compile(rb"1{24,}")


def eval_oracle_exact(ct_raw: bytes, passphrase: bytes, md: str = "sha256"):
    """Filtro rapido equivalente a gsmg_oracle.evaluar_candidato_aes; delega en el oraculo oficial ante cualquier senal."""
    salt = ct_raw[8:16]
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_raw[16:], key, iv)
    if not pt_nopad:
        return None
    pt_unp = gsmg_oracle.unpad_pkcs7(pt_nopad)
    if pt_unp is not None:
        if len(pt_unp) <= 64:
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
        if (
            ASCII_RUN24_RE.search(pt_unp) is not None
            or ONES24_RE.search(pt_unp.translate(CP037_T)) is not None
            or ONES24_RE.search(pt_unp.translate(CP500_T)) is not None
        ):
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
        if len(pt_unp) >= 32:
            ent = gsmg_oracle.entropia_shannon(pt_unp)
            umbral = min(6.8, math.log2(len(pt_unp)) - 0.8)
            if ent < umbral:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
            for off in (0, len(pt_unp) - 32):
                ok, _ = gsmg_oracle.check_secp256k1_privkey(pt_unp[off : off + 32])
                if ok:
                    return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
        return None

    if (
        ASCII_RUN24_RE.search(pt_nopad) is not None
        or ONES24_RE.search(pt_nopad.translate(CP037_T)) is not None
        or ONES24_RE.search(pt_nopad.translate(CP500_T)) is not None
    ):
        return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
    if len(pt_nopad) in (32, 64):
        for off in ((0,) if len(pt_nopad) == 32 else (0, 32)):
            ok, _ = gsmg_oracle.check_secp256k1_privkey(pt_nopad[off : off + 32])
            if ok:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, passphrase, md=md)
    return None


def run_oracle_verification(base_strings: set[str], diags_14: dict[str, str]) -> dict:
    """Pasa todas las cadenas extraidas (raw, lower, upper, hex, sha256hex, + 7 passwords) por gsmg_oracle.py."""
    print("\n=== [3] VERIFICACION EN ORACULO (gsmg_oracle.py) ===")
    t0 = time.time()
    targets = {fn: load_ct(fn) for fn in ORACLE_TARGETS}

    # Construir diccionario unico de passphrases en bytes
    pw_map: dict[bytes, str] = {}

    def reg(b: bytes, lbl: str):
        if b and b not in pw_map:
            pw_map[b] = lbl

    # 1. Cadenas base y variantes
    clean_base = sorted({s for s in base_strings if s and len(s) >= 4})
    for s in clean_base:
        for variant, vtag in [(s, "raw"), (s.lower(), "low"), (s.upper(), "upp")]:
            vb = variant.encode("utf-8")
            reg(vb, f"{vtag}:{variant[:24]}")
            if len(vb) <= 128 and vtag == "raw":
                reg(vb.hex().encode("ascii"), f"hex:{variant[:20]}")
            reg(hashlib.sha256(vb).hexdigest().encode("ascii"), f"sha256hex:{variant[:18]}")

    # 2. Combinaciones con las 7 contraseñas previas (para diagonales + cadenas representativas <= 200 chars)
    anchor_cands = sorted(
        {
            *diags_14.values(),
            "YOUWON", "DESK", "YOUWONDESK", "NEEDFUNDSTOLIVE",
            "AIEGDAHOFSLVE", "FUBCDORA.LETHI", "FUBCDORALETHI",
            "matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword",
        }
        | {s for s in clean_base if len(s) in (14, 15, 24, 49, 64, 91, 196)}
    )
    # Limitar combinacion cartesiana a un conjunto acotado y representativo para mantener tiempo razonable
    if len(anchor_cands) > 150:
        anchor_cands = anchor_cands[:150]
    for pw_lbl, pw_val in PREV_PASSWORDS.items():
        pw_sha = hashlib.sha256(pw_val.encode("utf-8")).hexdigest()
        reg(pw_val.encode("utf-8"), f"prev:{pw_lbl}")
        reg(pw_sha.encode("ascii"), f"prev_sha:{pw_lbl}")
        for ac in anchor_cands:
            for c_str, c_tag in [
                (pw_val + ac, f"{pw_lbl}+cand"),
                (ac + pw_val, f"cand+{pw_lbl}"),
                (pw_sha + ac, f"sha({pw_lbl})+cand"),
            ]:
                cb = c_str.encode("utf-8")
                reg(cb, c_tag)
                reg(hashlib.sha256(cb).hexdigest().encode("ascii"), f"sha256({c_tag})")

    # Control plantado dentro del barrido
    planted_pw = b"__PLANTED_FLEISSNER_CONTROL__"
    planted_hash = hashlib.sha256(planted_pw).hexdigest().encode("ascii")
    planted_salt = b"SALT1234"
    pk, piv = gsmg_oracle.openssl_kdf(planted_hash, planted_salt, "sha256")
    planted_msg = b"GSMG_PLANTED_POSITIVE_CONTROL_VERIFIED_OK_1234567"
    pad_n = 16 - (len(planted_msg) % 16)
    enc = Cipher(algorithms.AES(pk), modes.CBC(piv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(planted_msg + bytes([pad_n] * pad_n)) + enc.finalize()
    reg(planted_pw, "PLANTED_CONTROL")

    items = list(pw_map.items())
    aes_tests = 0
    secp_tests = 0
    oracle_hits = []
    secp_hits = []
    planted_ok = False

    HEX_CHARS = set(b"0123456789abcdefABCDEF")
    for idx, (cand_b, lbl) in enumerate(items):
        if cand_b == planted_pw:
            res_pl = eval_oracle_exact(planted_ct, planted_hash, md="sha256")
            if res_pl and res_pl["valido"] and res_pl["tipo"] == "ASCII_TEXT":
                planted_ok = True
            continue

        if len(cand_b) == 32:
            secp_tests += 1
            m = gsmg_oracle.check_secp256k1_matches(cand_b)
            if m:
                secp_hits.append((lbl, m))
        elif len(cand_b) == 64 and all(c in HEX_CHARS for c in cand_b):
            secp_tests += 1
            m = gsmg_oracle.check_secp256k1_matches(bytes.fromhex(cand_b.decode("ascii")))
            if m:
                secp_hits.append((f"unhex({lbl})", m))
        elif len(cand_b) > 32:
            secp_tests += 1
            m = gsmg_oracle.check_secp256k1_matches(cand_b[:32]) or gsmg_oracle.check_secp256k1_matches(cand_b[-32:])
            if m:
                secp_hits.append((lbl, m))

        for tname, ct_raw in targets.items():
            for md in ("sha256", "md5"):
                aes_tests += 1
                res = eval_oracle_exact(ct_raw, cand_b, md=md)
                if res is not None:
                    oracle_hits.append((tname, md, lbl, res))

        if (idx + 1) % 5000 == 0:
            print(f"    progreso oraculo: {idx + 1}/{len(items)} ({time.time() - t0:.1f}s)")

    assert planted_ok, "Fallo el control positivo plantado dentro del barrido!"
    elapsed = time.time() - t0
    print(f"  Claves unicas probadas: {len(items) - 1} | Pruebas AES totales: {aes_tests} | Chequeos secp256k1: {secp_tests}")
    print(f"  Control plantado en bucle: PASS | Tiempo: {elapsed:.2f}s")
    print(f"  Hits AES en Oraculo: {len(oracle_hits)} | Hits secp256k1: {len(secp_hits)}")
    for h in oracle_hits:
        print(f"    [ORACLE HIT] {h}")
    for sh in secp_hits:
        print(f"    [SECP HIT] {sh}")
    return {
        "unique_keys": len(items) - 1,
        "aes_tests": aes_tests,
        "secp_tests": secp_tests,
        "oracle_hits": oracle_hits,
        "secp_hits": secp_hits,
        "elapsed": elapsed,
    }


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    pz = extract_puzzle_png()
    verify_positive_controls(pz)
    comp = extract_components(pz)

    r1 = run_route1_mirror_and_nulls(comp["m91"], comp["dbbi"])
    r2_cands = run_route2_spirals_and_borders(comp["m91"], comp["dbbi"], comp["diags_14"])
    r34 = run_route3_4_and_fleissner(pz, comp["m91"], comp["dbbi"], comp["faed"])

    all_cands = (
        r1["cands"]
        | r2_cands
        | r34["cands"]
        | set(comp["diags_14"].values())
        | {comp["m91"], comp["m91_spaced"], comp["m91_punct"], comp["dbbi"], comp["faed"]}
    )
    ora = run_oracle_verification(all_cands, comp["diags_14"])
    print("\n=== AUDITORIA COMPLETADA ===")
    print(f"  Total candidatos string base: {len(all_cands)} | Pruebas AES={ora['aes_tests']} | Hits={len(ora['oracle_hits'])}")


if __name__ == "__main__":
    main()
