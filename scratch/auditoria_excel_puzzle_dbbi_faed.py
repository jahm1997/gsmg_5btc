"""
Auditoria matematica sin parametros libres:
1) Verificacion de controles positivos (ct_phase2.txt y espiral CCW 192 bits de puzzle.png).
2) Reorganizaciones estilo hoja de calculo y mosaicos sobre puzzle.png (14x14 y 4 cuadrantes 7x7):
   - Ordenamiento por sumas de fila y columna (matrixsumlist, asc/desc, estable e inverso)
   - 24 permutaciones S_4 de los 4 cuadrantes 7x7 + rotaciones + reflejo Yin-Yang
   - 7 anillos concentricos, escalera diagonal, zigzag/espiga, par/impar y primo/compuesto
   - Extraccion de flujos 192 y 196 bits en ASCII 8-bit e involucion H8
3) Reordenamiento estilo Excel ("Sort by matrixsumlist") sobre dbbi (7x13) y faed (570: 6x95, 10x57, 15x38, 19x30, 30x19):
   - Ordenamiento por row_sums / col_sums (a=1..9)
   - Separacion de columnas primas {2,3,5,7,11,13} (y primos <= W) vs compuestas
   - Lectura por anillos concentricos y espiga
   - Evaluacion como texto, digitos 1..9, BigInt Base-9/Base-10 y hex(sha256)
4) Evaluacion completa en gsmg_oracle.py (3 candados + ct_urlblob) y secp256k1.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14  # noqa: E402


ORACLE_FILES = (
    "ct_salphaseion.txt",
    "ct_p32_trailing.txt",
    "ct_cosmic.txt",
)

PRIME_COLS_FIXED = {2, 3, 5, 7, 11, 13}


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_soup_segments() -> tuple[str, str]:
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0 = raw.split("z")[0]
    dbbi = p0[:91]
    faed = p0[195:]
    assert len(dbbi) == 91 and len(faed) == 570
    assert dbbi.startswith("dbbi") and faed.startswith("faed")
    return dbbi, faed


def h8_involution(data: bytes) -> bytes:
    """Involucion H8: inversion de bits en cada byte e inversion del orden de bytes."""
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data[::-1])


def bit_reverse_bytes(data: bytes) -> bytes:
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data)


def extract_puzzle_matrix() -> tuple[np.ndarray, np.ndarray]:
    """
    Extrae la cuadricula 14x14 superior de puzzle.png.
    Clasifica cada celda por color dominante (evitando bordes del conejito central)
    y retorna (matriz_binaria_14x14, matriz_etiquetas_color).
    """
    img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
    arr = np.array(img)
    cell_w = 1048.0 / 14.0
    cell_h = 1047.0 / 14.0

    bin_mat = np.zeros((14, 14), dtype=np.int64)
    col_mat = np.empty((14, 14), dtype="<U1")
    for r in range(14):
        y0 = int(r * cell_h + 6)
        y1 = int((r + 1) * cell_h - 6)
        for c in range(14):
            x0 = int(c * cell_w + 6)
            x1 = int((c + 1) * cell_w - 6)
            patch = arr[y0:y1, x0:x1]
            # Mediana por canal para ser inmune al trazo fino del conejo en el centro
            R, G, B = np.median(patch.reshape(-1, 3), axis=0)
            if R > 180 and G > 180 and B < 120:
                ctype, bit = "Y", 0
            elif B > 150 and R < 120 and G < 120:
                ctype, bit = "B", 1
            elif R < 60 and G < 60 and B < 60:
                ctype, bit = "K", 1
            else:
                ctype, bit = "W", 0
            col_mat[r, c] = ctype
            bin_mat[r, c] = bit
    return bin_mat, col_mat


def spiral_coords(nrows: int, ncols: int, ccw: bool = True, inward: bool = True) -> list[tuple[int, int]]:
    """Coordenadas en espiral rectangular para cualquier matriz R x C."""
    coords: list[tuple[int, int]] = []
    top, bottom, left, right = 0, nrows - 1, 0, ncols - 1
    while top <= bottom and left <= right:
        if ccw:
            for r in range(top, bottom + 1):
                coords.append((r, left))
            left += 1
            if left <= right:
                for c in range(left, right + 1):
                    coords.append((bottom, c))
                bottom -= 1
            if top <= bottom and left <= right:
                for r in range(bottom, top - 1, -1):
                    coords.append((r, right))
                right -= 1
            if top <= bottom and left <= right:
                for c in range(right, left - 1, -1):
                    coords.append((top, c))
                top += 1
        else:
            for c in range(left, right + 1):
                coords.append((top, c))
            top += 1
            if top <= bottom:
                for r in range(top, bottom + 1):
                    coords.append((r, right))
                right -= 1
            if top <= bottom and left <= right:
                for c in range(right, left - 1, -1):
                    coords.append((bottom, c))
                bottom -= 1
            if top <= bottom and left <= right:
                for r in range(bottom, top - 1, -1):
                    coords.append((r, left))
                left += 1
    return coords if inward else coords[::-1]


def concentric_rings_coords(nrows: int, ncols: int, ccw: bool = True, outward: bool = False) -> list[tuple[int, int]]:
    """Anillos concentricos rectangulares ordenados anillo por anillo."""
    rings: list[list[tuple[int, int]]] = []
    top, bottom, left, right = 0, nrows - 1, 0, ncols - 1
    while top <= bottom and left <= right:
        ring: list[tuple[int, int]] = []
        if top == bottom:
            for c in range(left, right + 1):
                ring.append((top, c))
        elif left == right:
            for r in range(top, bottom + 1):
                ring.append((r, left))
        else:
            if ccw:
                for r in range(top, bottom + 1):
                    ring.append((r, left))
                for c in range(left + 1, right + 1):
                    ring.append((bottom, c))
                for r in range(bottom - 1, top - 1, -1):
                    ring.append((r, right))
                for c in range(right - 1, left, -1):
                    ring.append((top, c))
            else:
                for c in range(left, right + 1):
                    ring.append((top, c))
                for r in range(top + 1, bottom + 1):
                    ring.append((r, right))
                for c in range(right - 1, left - 1, -1):
                    ring.append((bottom, c))
                for r in range(bottom - 1, top, -1):
                    ring.append((r, left))
        rings.append(ring)
        top += 1
        bottom -= 1
        left += 1
        right -= 1
    if outward:
        rings.reverse()
    return [rc for ring in rings for rc in ring]


def bits_to_bytes_msb(bits: list[int] | np.ndarray) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for b in bits[i : i + 8]:
            val = (val << 1) | int(b)
        out.append(val)
    return bytes(out)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


def sort_indices_by_sum(sums: list[int], direction: str, tie_mode: str) -> list[int]:
    """
    Retorna indices ordenados segun suma.
    direction: 'orig' | 'asc' | 'desc'
    tie_mode: 'stable' (indice original creciente) | 'reverse' (indice decreciente)
    """
    n = len(sums)
    if direction == "orig":
        return list(range(n))
    idxs = list(range(n))
    if direction == "asc":
        if tie_mode == "stable":
            idxs.sort(key=lambda i: (sums[i], i))
        else:
            idxs.sort(key=lambda i: (sums[i], -i))
    elif direction == "desc":
        if tie_mode == "stable":
            idxs.sort(key=lambda i: (-sums[i], i))
        else:
            idxs.sort(key=lambda i: (-sums[i], -i))
    else:
        raise ValueError(direction)
    return idxs


def sort_matrix_by_sums(mat: np.ndarray, row_dir: str, col_dir: str, tie_mode: str) -> np.ndarray:
    r_sums = [int(x) for x in mat.sum(axis=1)]
    c_sums = [int(x) for x in mat.sum(axis=0)]
    r_idx = sort_indices_by_sum(r_sums, row_dir, tie_mode)
    c_idx = sort_indices_by_sum(c_sums, col_dir, tie_mode)
    return mat[np.ix_(r_idx, c_idx)]


def read_matrix_orders(mat: np.ndarray, prefix: str, include_extras: bool = True) -> list[tuple[str, list]]:
    """Genera lecturas geometricas estandar de una matriz R x C."""
    R, C = mat.shape
    out: list[tuple[str, list]] = []
    out.append((f"{prefix}:row", mat.ravel().tolist()))
    out.append((f"{prefix}:col", mat.T.ravel().tolist()))
    if not include_extras:
        return out

    out.append((f"{prefix}:spiral_ccw_in", [mat[r, c] for r, c in spiral_coords(R, C, ccw=True, inward=True)]))
    out.append((f"{prefix}:spiral_cw_in", [mat[r, c] for r, c in spiral_coords(R, C, ccw=False, inward=True)]))
    out.append((f"{prefix}:rings_ccw_in", [mat[r, c] for r, c in concentric_rings_coords(R, C, ccw=True, outward=False)]))
    out.append((f"{prefix}:rings_cw_in", [mat[r, c] for r, c in concentric_rings_coords(R, C, ccw=False, outward=False)]))
    out.append((f"{prefix}:rings_ccw_out", [mat[r, c] for r, c in concentric_rings_coords(R, C, ccw=True, outward=True)]))
    out.append((f"{prefix}:rings_cw_out", [mat[r, c] for r, c in concentric_rings_coords(R, C, ccw=False, outward=True)]))

    # Zigzag / espiga horizontal y vertical
    zz_h = []
    for r in range(R):
        row = mat[r, :].tolist()
        zz_h.extend(row if r % 2 == 0 else row[::-1])
    out.append((f"{prefix}:zigzag_h", zz_h))

    zz_h_inv = []
    for r in range(R):
        row = mat[r, :].tolist()
        zz_h_inv.extend(row[::-1] if r % 2 == 0 else row)
    out.append((f"{prefix}:zigzag_h_inv", zz_h_inv))

    zz_v = []
    for c in range(C):
        col = mat[:, c].tolist()
        zz_v.extend(col if c % 2 == 0 else col[::-1])
    out.append((f"{prefix}:zigzag_v", zz_v))

    # Escalera diagonal (r+c=k y r-c=k) y espiga diagonal
    diag_sum_seq = []
    diag_sum_zig = []
    for s in range(R + C - 1):
        pts = [(r, s - r) for r in range(R) if 0 <= s - r < C]
        diag_sum_seq.extend(mat[r, c] for r, c in pts)
        diag_sum_zig.extend(mat[r, c] for r, c in (pts if s % 2 == 0 else pts[::-1]))
    out.append((f"{prefix}:diag_sum", diag_sum_seq))
    out.append((f"{prefix}:diag_chevron", diag_sum_zig))

    diag_diff_seq = []
    for d in range(-(C - 1), R):
        pts = [(r, r - d) for r in range(R) if 0 <= r - d < C]
        diag_diff_seq.extend(mat[r, c] for r, c in pts)
    out.append((f"{prefix}:diag_diff", diag_diff_seq))
    return out


def verify_positive_controls(bin_mat: np.ndarray) -> None:
    print("=== [0] CONTROLES POSITIVOS ===")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"),
        hashlib.sha256(b"causality").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2 is not None and res_p2.get("tipo") == "ASCII_TEXT" and res_p2.get("racha") == 648
    res_p2_fast = eval_oracle_fast(
        load_ct("ct_phase2.txt"),
        hashlib.sha256(b"causality").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2_fast is not None and res_p2_fast.get("racha") == 648
    print(f"  [PASS] ct_phase2.txt ('causality') -> tipo={res_p2['tipo']}, racha={res_p2['racha']}")

    genesis_np = np.array(GENESIS_14X14, dtype=np.int64)
    assert np.array_equal(bin_mat, genesis_np), "Matriz extraida de puzzle.png difiere de GENESIS_14X14!"
    sp_coords = spiral_coords(14, 14, ccw=True, inward=True)
    bits_192 = [int(bin_mat[r, c]) for r, c in sp_coords[:192]]
    decoded_192 = bits_to_bytes_msb(bits_192)
    assert decoded_192 == b"gsmg.io/theseedisplanted", f"Decodificacion espiral fallo: {decoded_192!r}"
    print(f"  [PASS] puzzle.png (14x14 == GENESIS_14X14) espiral CCW 192 bits == {decoded_192!r}")


def run_puzzle_experiments(bin_mat: np.ndarray, targets: dict[str, bytes]) -> dict:
    print("\n=== [1] EVALUACION DE puzzle.png (14x14 / 4 CUADRANTES 7x7) ===")
    t0 = time.time()
    streams_196: list[tuple[str, list[int]]] = []

    # (a) Ordenamiento por row_sums / col_sums (matrixsumlist)
    dirs = [
        ("asc", "asc"), ("asc", "desc"), ("desc", "asc"), ("desc", "desc"),
        ("asc", "orig"), ("desc", "orig"), ("orig", "asc"), ("orig", "desc"),
    ]
    for rdir, cdir in dirs:
        for tie in ("stable", "reverse"):
            m_ord = sort_matrix_by_sums(bin_mat, rdir, cdir, tie)
            lbl = f"sort_{rdir}_{cdir}_{tie}"
            streams_196.extend(read_matrix_orders(m_ord, lbl, include_extras=True))

    # (b) 4 cuadrantes 7x7: 24 permutaciones S_4, rotaciones y reflejo Yin-Yang
    Q = [
        bin_mat[0:7, 0:7],
        bin_mat[0:7, 7:14],
        bin_mat[7:14, 0:7],
        bin_mat[7:14, 7:14],
    ]

    def assemble_quads(qlist: list[np.ndarray]) -> np.ndarray:
        top = np.hstack([qlist[0], qlist[1]])
        bot = np.hstack([qlist[2], qlist[3]])
        return np.vstack([top, bot])

    for perm in itertools.permutations(range(4)):
        p_tag = "".join(map(str, perm))
        base_q = [Q[i] for i in perm]
        # Rotaciones uniformes k=0..3 + rotacion progresiva (0,1,2,3)
        rot_configs = [
            ("rot0", (0, 0, 0, 0)),
            ("rot90", (1, 1, 1, 1)),
            ("rot180", (2, 2, 2, 2)),
            ("rot270", (3, 3, 3, 3)),
            ("rot0123", (0, 1, 2, 3)),
            ("rot0321", (0, 3, 2, 1)),
        ]
        for rname, ks in rot_configs:
            rq = [np.rot90(base_q[j], ks[j]) for j in range(4)]
            m_q = assemble_quads(rq)
            streams_196.extend(read_matrix_orders(m_q, f"S4_{p_tag}_{rname}", include_extras=False))
            # Lectura cuadrante-a-cuadrante (row-major dentro de cada cuadrante 7x7)
            streams_196.append((f"S4_{p_tag}_{rname}:quad_seq", [int(x) for q in rq for x in q.ravel()]))

            if rname in ("rot0", "rot180"):
                # Reflejos Yin-Yang sobre la disposicion permutada
                streams_196.extend(read_matrix_orders(np.fliplr(m_q), f"S4_{p_tag}_{rname}_fliplr", include_extras=False))
                streams_196.extend(read_matrix_orders(np.flipud(m_q), f"S4_{p_tag}_{rname}_flipud", include_extras=False))
                streams_196.extend(read_matrix_orders(1 - m_q, f"S4_{p_tag}_{rname}_inv", include_extras=False))
                # Polaridad Yin-Yang en diagonal de cuadrantes (0,3) vs (1,2)
                m_diag_yy = assemble_quads([1 - rq[0], rq[1], rq[2], 1 - rq[3]])
                streams_196.extend(read_matrix_orders(m_diag_yy, f"S4_{p_tag}_{rname}_yyDiag", include_extras=False))
                m_anti_yy = assemble_quads([rq[0], 1 - rq[1], 1 - rq[2], rq[3]])
                streams_196.extend(read_matrix_orders(m_anti_yy, f"S4_{p_tag}_{rname}_yyAnti", include_extras=False))

    # (c) Anillos concentricos, escalera diagonal, zigzag/espiga, par/impar, primo/compuesto en matriz original y polaridad inversa
    for pol_lbl, mat_p in (("orig", bin_mat), ("inv", 1 - bin_mat)):
        streams_196.extend(read_matrix_orders(mat_p, f"geom_{pol_lbl}", include_extras=True))

        even_r = [r for r in range(14) if r % 2 == 0]
        odd_r = [r for r in range(14) if r % 2 == 1]
        even_c = [c for c in range(14) if c % 2 == 0]
        odd_c = [c for c in range(14) if c % 2 == 1]

        prime1_idx = [i for i in range(14) if is_prime(i + 1)]  # 1-based: {2,3,5,7,11,13} -> {1,2,4,6,10,12}
        comp1_idx = [i for i in range(14) if not is_prime(i + 1)]
        prime0_idx = [i for i in range(14) if is_prime(i)]
        comp0_idx = [i for i in range(14) if not is_prime(i)]

        reorders = [
            ("r_even_odd", even_r + odd_r, list(range(14))),
            ("r_odd_even", odd_r + even_r, list(range(14))),
            ("c_even_odd", list(range(14)), even_c + odd_c),
            ("c_odd_even", list(range(14)), odd_c + even_c),
            ("rc_even_odd", even_r + odd_r, even_c + odd_c),
            ("rc_odd_even", odd_r + even_r, odd_c + even_c),
            ("c_prime1_comp", list(range(14)), prime1_idx + comp1_idx),
            ("c_comp1_prime", list(range(14)), comp1_idx + prime1_idx),
            ("r_prime1_comp", prime1_idx + comp1_idx, list(range(14))),
            ("rc_prime1_comp", prime1_idx + comp1_idx, prime1_idx + comp1_idx),
            ("c_prime0_comp", list(range(14)), prime0_idx + comp0_idx),
            ("rc_prime0_comp", prime0_idx + comp0_idx, prime0_idx + comp0_idx),
        ]
        for rname, ri, ci in reorders:
            m_sub = mat_p[np.ix_(ri, ci)]
            streams_196.extend(read_matrix_orders(m_sub, f"deint_{pol_lbl}_{rname}", include_extras=True))

    # Extraer flujos de 192 y 196 bits en ASCII 8-bit y H8
    unique_bufs: dict[bytes, tuple[int, str]] = {}
    ranked_runs: list[tuple[int, str, bytes]] = []

    for label, seq in streams_196:
        assert len(seq) == 196
        b192_head = bits_to_bytes_msb(seq[:192])
        b192_tail = bits_to_bytes_msb(seq[4:196])
        b196_pad0 = bits_to_bytes_msb(seq + [0, 0, 0, 0])
        b196_pre0 = bits_to_bytes_msb([0, 0, 0, 0] + seq)

        variants = [
            (f"{label}|192h|raw", b192_head),
            (f"{label}|192h|H8", h8_involution(b192_head)),
            (f"{label}|192h|bitrev", bit_reverse_bytes(b192_head)),
            (f"{label}|192t|raw", b192_tail),
            (f"{label}|192t|H8", h8_involution(b192_tail)),
            (f"{label}|196p0|raw", b196_pad0),
            (f"{label}|196p0|H8", h8_involution(b196_pad0)),
            (f"{label}|196pre0|raw", b196_pre0),
            (f"{label}|196pre0|H8", h8_involution(b196_pre0)),
        ]
        for vlabel, buf in variants:
            racha = gsmg_oracle.racha_imprimible(buf)
            prev = unique_bufs.get(buf)
            if prev is None or racha > prev[0]:
                unique_bufs[buf] = (racha, vlabel)

    for buf, (racha, vlabel) in unique_bufs.items():
        ranked_runs.append((racha, vlabel, buf))
    ranked_runs.sort(key=lambda x: (-x[0], x[1]))

    print(f"  Total streams 196b generados: {len(streams_196)} | Buffers unicos (192/196b raw/H8): {len(unique_bufs)}")
    print("  Top 10 por racha_imprimible (sin control positivo):")
    shown = 0
    for racha, vlabel, buf in ranked_runs:
        if buf == b"gsmg.io/theseedisplanted":
            print(f"    [CONTROL EN TOP] racha={racha:2d} | {vlabel} | {buf!r}")
            continue
        if shown < 10:
            print(f"    racha={racha:2d} | {vlabel} | hex={buf.hex()} | ascii={buf!r}")
            shown += 1

    # Evaluar en oraculo todos los candidatos con racha >= 4 o top 250 + sus sha256 hex/digest
    eval_cands: dict[bytes, str] = {}
    for racha, vlabel, buf in ranked_runs[:300]:
        if racha < 4 and len(eval_cands) >= 150:
            break
        eval_cands.setdefault(buf, vlabel)
        eval_cands.setdefault(hashlib.sha256(buf).hexdigest().encode("ascii"), f"sha256hex({vlabel})")
        eval_cands.setdefault(hashlib.sha256(buf).digest(), f"sha256raw({vlabel})")

    oracle_hits = []
    secp_hits = []
    aes_evals = len(eval_cands) * len(targets) * 2
    oh, sh = _eval_worker((list(eval_cands.items()), targets))
    oracle_hits.extend(oh)
    secp_hits.extend(sh)
    for clabel, m in secp_hits:
        print(f"  [SECP HIT] {clabel} -> {m}")
    for tname, md, clabel, res in oracle_hits:
        print(f"  [ORACLE HIT] {tname} ({md}) | {clabel} -> {res['tipo']}")

    print(f"  Oraculo puzzle.png: {len(eval_cands)} claves unicas, {aes_evals} descifrados AES, hits={len(oracle_hits)}, secp_hits={len(secp_hits)} ({time.time()-t0:.2f}s)")
    return {
        "streams": len(streams_196),
        "unique_bufs": len(unique_bufs),
        "top_non_ctrl": [(r, l, b) for r, l, b in ranked_runs if b != b"gsmg.io/theseedisplanted"][:5],
        "aes_evals": aes_evals,
        "oracle_hits": oracle_hits,
        "secp_hits": secp_hits,
    }


def bigint_from_digits(digits: str, base: int) -> list[tuple[str, bytes]]:
    if not digits:
        return []
    val = int(digits, base)
    if val == 0:
        return [("zero", b"\x00")]
    nbytes = (val.bit_length() + 7) // 8
    be = val.to_bytes(nbytes, "big")
    return [("be", be), ("le", be[::-1])]


def run_dbbi_faed_experiments(dbbi: str, faed: str, targets: dict[str, bytes]) -> dict:
    print("\n=== [2] REORDENAMIENTO ESTILO EXCEL SOBRE dbbi (7x13) Y faed (570) ===")
    t0 = time.time()

    specs = [
        ("dbbi_7x13", dbbi, 7, 13),
        ("dbbi_13x7", dbbi, 13, 7),
        ("faed_6x95", faed, 6, 95),
        ("faed_10x57", faed, 10, 57),
        ("faed_15x38", faed, 15, 38),
        ("faed_19x30", faed, 19, 30),
        ("faed_30x19", faed, 30, 19),
    ]

    trans_19 = str.maketrans("abcdefghi", "123456789")
    trans_08 = str.maketrans("abcdefghi", "012345678")
    inv_19 = {i: chr(96 + i) for i in range(1, 10)}

    reordered_strings: dict[str, list[str]] = {}

    def register_str(s: str, label: str) -> None:
        reordered_strings.setdefault(s, []).append(label)

    for mname, src, R, C in specs:
        assert len(src) == R * C
        num_mat = np.array([ord(ch) - 96 for ch in src], dtype=np.int64).reshape(R, C)

        # 1. Sort by row_sums y col_sums (matrixsumlist)
        dirs = [
            ("asc", "asc"), ("asc", "desc"), ("desc", "asc"), ("desc", "desc"),
            ("asc", "orig"), ("desc", "orig"), ("orig", "asc"), ("orig", "desc"),
        ]
        for rdir, cdir in dirs:
            for tie in ("stable", "reverse"):
                m_ord = sort_matrix_by_sums(num_mat, rdir, cdir, tie)
                for rlbl, seq in read_matrix_orders(m_ord, f"{mname}:sort_{rdir}_{cdir}_{tie}", include_extras=False):
                    register_str("".join(inv_19[int(v)] for v in seq), rlbl)

        # 2. Separar columnas primas {2,3,5,7,11,13} (y primos <= C) de compuestas
        p_fixed_1 = [c for c in range(C) if (c + 1) in PRIME_COLS_FIXED]
        c_fixed_1 = [c for c in range(C) if (c + 1) not in PRIME_COLS_FIXED]
        p_all_1 = [c for c in range(C) if is_prime(c + 1)]
        c_all_1 = [c for c in range(C) if not is_prime(c + 1)]
        p_fixed_0 = [c for c in range(C) if c in PRIME_COLS_FIXED]
        c_fixed_0 = [c for c in range(C) if c not in PRIME_COLS_FIXED]

        col_splits = [
            ("pFix1_comp", p_fixed_1 + c_fixed_1),
            ("comp_pFix1", c_fixed_1 + p_fixed_1),
            ("pAll1_comp", p_all_1 + c_all_1),
            ("comp_pAll1", c_all_1 + p_all_1),
            ("pFix0_comp", p_fixed_0 + c_fixed_0),
        ]
        for sname, c_order in col_splits:
            m_split = num_mat[:, c_order]
            for rlbl, seq in read_matrix_orders(m_split, f"{mname}:{sname}", include_extras=False):
                register_str("".join(inv_19[int(v)] for v in seq), rlbl)
            # Tambien combinacion con sort de filas
            for rdir in ("asc", "desc"):
                m_sr = sort_matrix_by_sums(m_split, rdir, "orig", "stable")
                for rlbl, seq in read_matrix_orders(m_sr, f"{mname}:{sname}_r{rdir}", include_extras=False):
                    register_str("".join(inv_19[int(v)] for v in seq), rlbl)

        # 3. Anillos concentricos y espiga sobre original y sort asc/desc
        for base_lbl, m_target in (
            ("orig", num_mat),
            ("sort_asc_asc", sort_matrix_by_sums(num_mat, "asc", "asc", "stable")),
            ("sort_desc_desc", sort_matrix_by_sums(num_mat, "desc", "desc", "stable")),
        ):
            for rlbl, seq in read_matrix_orders(m_target, f"{mname}:{base_lbl}", include_extras=True):
                register_str("".join(inv_19[int(v)] for v in seq), rlbl)

    # Generar representaciones: texto, digitos 1..9, BigInt Base-9 / Base-10 y hex(sha256)
    cands: dict[bytes, str] = {}
    best_bigint_runs: list[tuple[int, str, bytes]] = []

    for s, labels in reordered_strings.items():
        lbl0 = labels[0]
        d19 = s.translate(trans_19)
        d08 = s.translate(trans_08)

        base_items: list[tuple[str, bytes]] = [
            (f"{lbl0}|txt", s.encode("ascii")),
            (f"{lbl0}|dig19", d19.encode("ascii")),
        ]
        for end, b9 in bigint_from_digits(d08, 9):
            base_items.append((f"{lbl0}|b9_{end}", b9))
            best_bigint_runs.append((gsmg_oracle.racha_imprimible(b9), f"{lbl0}|b9_{end}", b9))
        for end, b10 in bigint_from_digits(d19, 10):
            base_items.append((f"{lbl0}|b10_{end}", b10))
            best_bigint_runs.append((gsmg_oracle.racha_imprimible(b10), f"{lbl0}|b10_{end}", b10))

        for ilbl, raw_b in base_items:
            cands.setdefault(raw_b, ilbl)
            h_dig = hashlib.sha256(raw_b).digest()
            h_hex = h_dig.hex().encode("ascii")
            cands.setdefault(h_hex, f"hexsha256({ilbl})")
            cands.setdefault(h_dig, f"rawsha256({ilbl})")

    best_bigint_runs.sort(key=lambda x: (-x[0], x[1]))
    print(f"  Cadenas reorganizadas unicas: {len(reordered_strings)} | Candidatos totales (txt/dig/B9/B10/sha256): {len(cands)}")
    print("  Top 5 rachas imprimibles en BigInt Base-9 / Base-10:")
    for racha, ilbl, b in best_bigint_runs[:5]:
        print(f"    racha={racha:2d} | len={len(b):3d}B | {ilbl} | head={b[:32]!r}")

    oracle_hits = []
    secp_hits = []
    aes_evals = len(cands) * len(targets) * 2
    items = list(cands.items())
    # Secuencial por lotes de 2000 con progreso (evita overhead de spawn en Windows)
    t_eval = time.time()
    for idx in range(0, len(items), 500):
        batch = items[idx : idx + 500]
        oh, sh = _eval_worker((batch, targets))
        oracle_hits.extend(oh)
        secp_hits.extend(sh)
        print(f"    progreso dbbi/faed: {min(idx + 500, len(items))}/{len(items)} ({time.time() - t_eval:.1f}s)")
    for clabel, m in secp_hits:
        print(f"  [SECP HIT] {clabel} -> {m}")
    for tname, md, clabel, res in oracle_hits:
        print(f"  [ORACLE HIT] {tname} ({md}) | {clabel} -> {res['tipo']}")

    print(f"  Oraculo dbbi/faed: {len(cands)} claves unicas, {aes_evals} descifrados AES, hits={len(oracle_hits)}, secp_hits={len(secp_hits)} ({time.time()-t0:.2f}s)")
    return {
        "unique_strings": len(reordered_strings),
        "total_cands": len(cands),
        "top_bigint": best_bigint_runs[:5],
        "aes_evals": aes_evals,
        "oracle_hits": oracle_hits,
        "secp_hits": secp_hits,
    }


ASCII_RUN24_RE = re.compile(rb"[\x20-\x7e\t\r\n]{24,}")


def _build_ebcdic_trans(enc: str) -> bytes:
    table = bytearray(256)
    for b in range(256):
        dec = bytes([b]).decode(enc, errors="ignore").encode("latin1")
        if len(dec) == 1 and (32 <= dec[0] <= 126 or dec[0] in (9, 10, 13)):
            table[b] = ord("1")
        else:
            table[b] = ord("0")
    return bytes(table)


CP037_TRANS = _build_ebcdic_trans("cp037")
CP500_TRANS = _build_ebcdic_trans("cp500")
ONES24_RE = re.compile(rb"1{24,}")


def eval_oracle_fast(ct_raw: bytes, passphrase: bytes, md: str = "sha256"):
    """
    Equivalente exacto en texto/PKCS7/EBCDIC/entropia a gsmg_oracle.evaluar_candidato_aes,
    evitando el bucle O(N) de 1296 ventanas secp256k1 cuando ct_cosmic produce padding 0x01 aleatorio.
    """
    if len(ct_raw) < 16 or not ct_raw.startswith(b"Salted__"):
        return None
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
    if not pt_nopad:
        return None

    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)
    if pt_unpadded is not None:
        # Si es corto (<= 64B) delegar al oraculo oficial completo
        if len(pt_unpadded) <= 64:
            return gsmg_oracle.evaluate_plaintext(pt_nopad)
        # Si es largo (ct_cosmic ~1328B), verificar texto/entropia primero y secp alineado (0, -32)
        if (
            ASCII_RUN24_RE.search(pt_unpadded) is not None
            or ONES24_RE.search(pt_unpadded.translate(CP037_TRANS)) is not None
            or ONES24_RE.search(pt_unpadded.translate(CP500_TRANS)) is not None
        ):
            return gsmg_oracle.evaluate_plaintext(pt_nopad)
        if len(pt_unpadded) >= 32:
            ent = gsmg_oracle.entropia_shannon(pt_unpadded)
            umbral_ent = min(6.8, (len(pt_unpadded).bit_length() - 1) - 0.8)
            if ent < umbral_ent + 0.5:
                return gsmg_oracle.evaluate_plaintext(pt_nopad)
            for off in (0, len(pt_unpadded) - 32):
                ok, _ = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[off : off + 32])
                if ok:
                    return gsmg_oracle.evaluate_plaintext(pt_nopad)
        return None

    # Sin padding PKCS7 valido: solo verificar racha ASCII/EBCDIC >= 24 o secp alineado en candados cortos (<= 64B)
    if (
        ASCII_RUN24_RE.search(pt_nopad) is not None
        or ONES24_RE.search(pt_nopad.translate(CP037_TRANS)) is not None
        or ONES24_RE.search(pt_nopad.translate(CP500_TRANS)) is not None
    ):
        return gsmg_oracle.evaluate_plaintext(pt_nopad)

    if len(pt_nopad) in (32, 64):
        for off in ((0,) if len(pt_nopad) == 32 else (0, 32)):
            ok, _ = gsmg_oracle.check_secp256k1_privkey(pt_nopad[off : off + 32])
            if ok:
                return gsmg_oracle.evaluate_plaintext(pt_nopad)
    return None


def _eval_worker(args: tuple[list[tuple[bytes, str]], dict[str, bytes]]) -> tuple[list, list]:
    chunk, targets = args
    oh = []
    sh = []
    for cand, clabel in chunk:
        if len(cand) >= 32:
            m = scan_secp_fast(cand)
            if m:
                sh.append((clabel, m))
        for tname, ct_raw in targets.items():
            for md in ("sha256", "md5"):
                res = eval_oracle_fast(ct_raw, cand, md=md)
                if res is not None:
                    oh.append((tname, md, clabel, res))
    return oh, sh


def scan_secp_fast(data: bytes):
    """Escanea ventanas [0:32] y [-32:] en secp256k1 (y todas si 32 <= len <= 40)."""
    n = len(data)
    if n < 32:
        return None
    if n == 32:
        ok, w = gsmg_oracle.check_secp256k1_privkey(data)
        return {"offset": 0, "wallet": w} if ok else None
    offsets = range(n - 31) if n <= 40 else (0, n - 32)
    for off in offsets:
        ok, w = gsmg_oracle.check_secp256k1_privkey(data[off : off + 32])
        if ok:
            return {"offset": off, "wallet": w}
    return None


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    bin_mat, col_mat = extract_puzzle_matrix()
    verify_positive_controls(bin_mat)
    dbbi, faed = load_soup_segments()
    targets = {name: load_ct(name) for name in ORACLE_FILES}

    res_puzzle = run_puzzle_experiments(bin_mat, targets)
    res_df = run_dbbi_faed_experiments(dbbi, faed, targets)

    print("\n=== RESUMEN FINAL ===")
    print(f"puzzle.png -> streams={res_puzzle['streams']}, unicos={res_puzzle['unique_bufs']}, aes={res_puzzle['aes_evals']}, hits={len(res_puzzle['oracle_hits'])}, secp={len(res_puzzle['secp_hits'])}")
    print(f"dbbi/faed  -> cadenas={res_df['unique_strings']}, cands={res_df['total_cands']}, aes={res_df['aes_evals']}, hits={len(res_df['oracle_hits'])}, secp={len(res_df['secp_hits'])}")


if __name__ == "__main__":
    main()
