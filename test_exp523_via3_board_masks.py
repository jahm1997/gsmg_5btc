#!/usr/bin/env python3
"""
Exp 523 (Frente 3 - Via 3: Tablero 14x14 de puzzle.png como mascara / rejilla de transposicion):
1) Control positivo obligatorio sobre Phase 2 y Phase 3.2 en gsmg_oracle.py.
2) Verifica la coincidencia exacta: en la espiral de 192 pasos de puzzle.png hay 101 unos y
   exactamente 91 ceros (igual a len(dbbi)=91).
3) Aplica mascaras del tablero 14x14 (bit==1, bit==0, black, white, blue, yellow, y 4 rotaciones
   estilo Turning Grille) sobre faed (570) y dbbi (91), midiendo IC y Base-10/Base-9 -> Hex -> ASCII.
4) Evalua candidatos resultantes (directos + sha256_hex) contra salph_inner, p32_trailing y cosmic.
"""

import base64
import hashlib
import sys
import time
from collections import Counter
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def run_positive_controls():
    ct_p2 = load_ct("ct_phase2.txt")
    k_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, k_p2, md="sha256")
    assert res_p2 is not None, "Control positivo Phase 2 fallo"

    ct_p32 = load_ct("ct_phase32.txt")
    k_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, k_p32, md="sha256")
    assert res_p32 is not None, "Control positivo Phase 3.2 fallo"
    print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")


def extract_board():
    img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
    colors = []
    bits = []
    for r in range(14):
        rc, rb = [], []
        y = int((r + 0.5) * 1047 / 14)
        for c in range(14):
            x = int((c + 0.5) * 1047 / 14)
            hx = "{:02x}{:02x}{:02x}".format(*img.getpixel((x, y)))
            rc.append(hx)
            rb.append(1 if hx in ("000000", "3f48cc") else 0)
        colors.append(rc)
        bits.append(rb)
    return colors, bits


def spiral_192_coords():
    # Espiral antihoraria empezando arriba-izquierda hacia abajo (down-first)
    seen = [[False] * 14 for _ in range(14)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    coords = []
    for _ in range(192):
        coords.append((r, c))
        seen[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < 14 and 0 <= nc < 14 and not seen[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return coords


def rotate_grid(g, k):
    cur = [row[:] for row in g]
    for _ in range(k):
        cur = [[cur[13 - c][r] for c in range(14)] for r in range(14)]
    return cur


def try_dec_hex(s: str, base: int):
    if not s:
        return 0, b""
    digits = "".join(str(ord(c) - ord("a") + (1 if base == 10 else 0)) for c in s)
    val = int(digits, base)
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    try:
        bs = bytes.fromhex(hx)
        return gsmg_oracle.racha_imprimible(bs), bs
    except Exception:
        return 0, b""


def main():
    t0 = time.time()
    run_positive_controls()

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0 = raw.split("z")[0]
    dbbi = p0[:91]
    faed = p0[91 + 104 :]

    colors, bits = extract_board()
    sp192 = spiral_192_coords()
    sp_bits = [bits[r][c] for r, c in sp192]
    print(f"[SPIRAL 192] unos={sum(sp_bits)}, ceros={len(sp_bits) - sum(sp_bits)} (len(dbbi)={len(dbbi)})")

    # 1. Aplicar mascaras 14x14 (y sus 4 rotaciones) sobre faed[0:196], faed[196:392], faed[374:570]
    # y sobre dbbi (en 196 ciclico y en los 91 ceros de la espiral)
    extracted = []
    for rot in range(4):
        b_rot = rotate_grid(bits, rot)
        c_rot = rotate_grid(colors, rot)
        flat_b = [b_rot[r][c] for r in range(14) for c in range(14)]
        flat_c = [c_rot[r][c] for r in range(14) for c in range(14)]

        for mask_name, pred in [
            ("bit1", lambda i: flat_b[i] == 1),
            ("bit0", lambda i: flat_b[i] == 0),
            ("blue", lambda i: flat_c[i] == "3f48cc"),
            ("yellow", lambda i: flat_c[i] == "fff200"),
            ("color24", lambda i: flat_c[i] in ("3f48cc", "fff200")),
        ]:
            # Sobre 3 bloques de faed
            for blk_idx, start in enumerate((0, 196, 374)):
                sub = "".join(faed[start + i] for i in range(196) if start + i < len(faed) and pred(i))
                extracted.append((f"faed_b{blk_idx}_r{rot}_{mask_name}", sub))
            # Sobre dbbi mod 91
            sub_d = "".join(dbbi[i % 91] for i in range(196) if pred(i))
            extracted.append((f"dbbi_r{rot}_{mask_name}", sub_d))

    # Lectura espiral de faed (3 bloques) y dbbi (ceros de la espiral)
    for rot in range(4):
        # Ordenar dbbi por coordenadas de ceros de la espiral (91 ceros)
        zero_coords = [(r, c) for r, c in sp192 if bits[r][c] == 0]
        # Mapeo fila-major de esos 91 ceros
        row_major_zeros = sorted(zero_coords)
        idx_map = {pos: i for i, pos in enumerate(zero_coords)}
        reordered_dbbi = "".join(dbbi[idx_map[pos]] for pos in row_major_zeros)
        extracted.append((f"dbbi_zeros_rowmajor_r{rot}", reordered_dbbi))
        break

    # Auditar Base-10 y Base-9 -> Hex -> ASCII de todas las extracciones
    best_ascii = (0, "", b"")
    cands = set()
    for label, s in extracted:
        if not s:
            continue
        cands.add(s)
        for base in (10, 9):
            run, bs = try_dec_hex(s, base)
            if run > best_ascii[0]:
                best_ascii = (run, f"{label}_b{base}", bs)
            if run >= 4:
                try:
                    txt = bs.decode("ascii")
                    cands.add(txt)
                except Exception:
                    pass

    print(f"[MASCARAS 14x14] Extracciones={len(extracted)} | Mejor racha ASCII en Base10/9={best_ascii[0]} ({best_ascii[1]}): {repr(best_ascii[2][:60])}")

    # Evaluar en Oraculo AES
    passphrases = set()
    for s in cands:
        b = s.encode("utf-8", errors="ignore")
        passphrases.add(b)
        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]

    evals = 0
    hits = []
    for pw in sorted(passphrases):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits.append((ct_name, md, pw[:60], res))
                    print(f"[HIT] {ct_name} ({md}) pw={pw[:60]} -> {res}")

    print("=== RESULTADOS EXP 523 (VIA 3: MASCARAS Y RUTAS 14x14 DE puzzle.png) ===")
    print(f"Passphrases unicas: {len(passphrases)} | Evaluaciones AES: {evals} | Hits reales: {len(hits)}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
