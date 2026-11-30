#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 635 — Arbol de jugadas legales forzadas del FEN de Fase 3 (1... Rxh7, 2. Kxh7, 3 plies)
+ straddle / straddlingcheckerboard + resumen estructurado de MAPA_ATAQUE_P32_TRAILING.md
y OBJETIVO_3_P32_TRAILING.md.
"""

from __future__ import annotations

import base64
import hashlib
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

FEN_PRE_BUDDHIST = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1"
FEN_PHASE3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"

PHASE31_PREFIX = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"


def run_positive_controls() -> None:
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", PHASE32_ANS, 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r, f"FAIL {fname}: {res}"
        print(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")


# --- Generador exacto de movimientos legales de ajedrez (sin enroque/en-passant) ---
FILES = "abcdefgh"
RANKS = "87654321"


def parse_fen(fen: str) -> tuple[list[list[str | None]], str, int, int]:
    parts = fen.split()
    rows = parts[0].split("/")
    board: list[list[str | None]] = [[None] * 8 for _ in range(8)]
    for r, row_str in enumerate(rows):
        c = 0
        for ch in row_str:
            if ch.isdigit():
                c += int(ch)
            else:
                board[r][c] = ch
                c += 1
    side = parts[1]
    halfm = int(parts[4])
    fullm = int(parts[5])
    return board, side, halfm, fullm


def board_to_placement(board: list[list[str | None]]) -> str:
    rows = []
    for r in range(8):
        empty = 0
        s = []
        for c in range(8):
            p = board[r][c]
            if p is None:
                empty += 1
            else:
                if empty:
                    s.append(str(empty))
                    empty = 0
                s.append(p)
        if empty:
            s.append(str(empty))
        rows.append("".join(s))
    return "/".join(rows)


def is_white(p: str) -> bool:
    return p.isupper()


def sq_name(r: int, c: int) -> str:
    return FILES[c] + RANKS[r]


def is_square_attacked(board: list[list[str | None]], tr: int, tc: int, by_white: bool) -> bool:
    # Peones
    p_atk_r = tr + 1 if by_white else tr - 1
    pawn_ch = "P" if by_white else "p"
    if 0 <= p_atk_r < 8:
        for dc in (-1, 1):
            nc = tc + dc
            if 0 <= nc < 8 and board[p_atk_r][nc] == pawn_ch:
                return True
    # Caballos
    kn_ch = "N" if by_white else "n"
    for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)):
        nr, nc = tr + dr, tc + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == kn_ch:
            return True
    # Rey
    kg_ch = "K" if by_white else "k"
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = tr + dr, tc + dc
            if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == kg_ch:
                return True
    # Diagonales (Alfil / Dama)
    b_ch, q_ch = ("B", "Q") if by_white else ("b", "q")
    for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        nr, nc = tr + dr, tc + dc
        while 0 <= nr < 8 and 0 <= nc < 8:
            p = board[nr][nc]
            if p is not None:
                if p in (b_ch, q_ch):
                    return True
                break
            nr += dr
            nc += dc
    # Ortogonales (Torre / Dama)
    r_ch = "R" if by_white else "r"
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = tr + dr, tc + dc
        while 0 <= nr < 8 and 0 <= nc < 8:
            p = board[nr][nc]
            if p is not None:
                if p in (r_ch, q_ch):
                    return True
                break
            nr += dr
            nc += dc
    return False


def in_check(board: list[list[str | None]], white_king: bool) -> bool:
    target = "K" if white_king else "k"
    for r in range(8):
        for c in range(8):
            if board[r][c] == target:
                return is_square_attacked(board, r, c, by_white=not white_king)
    return False


def generate_legal_moves(fen: str) -> list[tuple[str, str, str]]:
    """Retorna lista de (san_like, uci, new_fen_std_clock)."""
    board, side, halfm, fullm = parse_fen(fen)
    white_turn = side == "w"
    legal = []

    def try_move(r1, c1, r2, c2, promo: str | None = None):
        p = board[r1][c1]
        cap = board[r2][c2]
        nb = [row[:] for row in board]
        nb[r1][c1] = None
        nb[r2][c2] = promo if promo else p
        if in_check(nb, white_turn):
            return
        new_side = "b" if white_turn else "w"
        is_pawn = p.upper() == "P"
        new_half = 0 if (cap is not None or is_pawn) else (halfm + 1)
        new_full = fullm + (0 if white_turn else 1)
        chk = "+" if in_check(nb, not white_turn) else ""
        cap_sym = "x" if cap is not None else ""
        if is_pawn:
            san = (FILES[c1] + "x" if cap else "") + sq_name(r2, c2) + (f"={promo.upper()}" if promo else "") + chk
        else:
            san = p.upper() + cap_sym + sq_name(r2, c2) + chk
        uci = sq_name(r1, c1) + sq_name(r2, c2) + (promo.lower() if promo else "")
        new_fen = f"{board_to_placement(nb)} {new_side} - - {new_half} {new_full}"
        legal.append((san, uci, new_fen))

    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p is None or is_white(p) != white_turn:
                continue
            pt = p.upper()
            if pt == "P":
                dr = -1 if white_turn else 1
                start_r = 6 if white_turn else 1
                promo_r = 0 if white_turn else 7
                nr = r + dr
                if 0 <= nr < 8 and board[nr][c] is None:
                    if nr == promo_r:
                        for pr in ("Q", "R", "B", "N"):
                            try_move(r, c, nr, c, pr if white_turn else pr.lower())
                    else:
                        try_move(r, c, nr, c)
                        if r == start_r and board[r + 2 * dr][c] is None:
                            try_move(r, c, r + 2 * dr, c)
                for dc in (-1, 1):
                    nc = c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] is not None and is_white(board[nr][nc]) != white_turn:
                        if nr == promo_r:
                            for pr in ("Q", "R", "B", "N"):
                                try_move(r, c, nr, nc, pr if white_turn else pr.lower())
                        else:
                            try_move(r, c, nr, nc)
            elif pt == "N":
                for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        t = board[nr][nc]
                        if t is None or is_white(t) != white_turn:
                            try_move(r, c, nr, nc)
            elif pt == "K":
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            t = board[nr][nc]
                            if t is None or is_white(t) != white_turn:
                                try_move(r, c, nr, nc)
            else:
                dirs = []
                if pt in ("B", "Q"):
                    dirs.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])
                if pt in ("R", "Q"):
                    dirs.extend([(-1, 0), (1, 0), (0, -1), (0, 1)])
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    while 0 <= nr < 8 and 0 <= nc < 8:
                        t = board[nr][nc]
                        if t is None:
                            try_move(r, c, nr, nc)
                        else:
                            if is_white(t) != white_turn:
                                try_move(r, c, nr, nc)
                            break
                        nr += dr
                        nc += dc

    return legal


def expand_fen_variants(fen_std: str) -> list[str]:
    parts = fen_std.split()
    placement, side = parts[0], parts[1]
    out = [
        fen_std,
        fen_std.replace(" ", ""),
        placement,
        f"{placement} {side} - - 0 1",
        f"{placement}{side}--01",
        f"{placement} {side} - - 0 2",
        f"{placement}{side}--02",
        f"{placement} {side} - - 1 1",
        f"{placement} {side} - - 1 2",
    ]
    return list(dict.fromkeys(out))


def build_candidates() -> tuple[list[str], dict]:
    # 1. Verificar 1-ply desde FEN_PHASE3
    m1 = generate_legal_moves(FEN_PHASE3)
    assert len(m1) == 1 and m1[0][0].startswith("Rxh7"), f"Esperado unico movimiento Rxh7, obtuve: {m1}"
    san1, uci1, fen1 = m1[0]

    # 2. 2-ply (respuestas blancas tras 1... Rxh7)
    m2 = generate_legal_moves(fen1)
    # 3. 3-ply desde 2. Kxh7 (y top respuestas blancas)
    m3_all = []
    for san2, uci2, fen2 in m2:
        if san2 in ("Kxh7", "Rxh7", "Rc7", "Rc8", "Rg6", "Rxb6"):
            for san3, uci3, fen3 in generate_legal_moves(fen2):
                m3_all.append((san2, san3, fen3))

    fens_all = [fen1] + [x[2] for x in m2] + [x[2] for x in m3_all]

    # Variantes con oracle-queen (Q/q) y proyeccion ancho 14
    queen_fens = [
        fen1.replace("7r", "7q"),
        fen1.replace("B5KR", "Q5KR"),
        "B5KR/7K/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "B5KR/7Q/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
    ]
    # Proyeccion ancho 14 (anadir 6 casillas vacias a cada fila)
    pl1 = fen1.split()[0]
    pl14 = "/".join(r + "6" for r in pl1.split("/"))
    queen_fens.append(f"{pl14} w - - 0 1")

    cands: list[str] = []
    fen_variants = []
    for f in fens_all + queen_fens:
        fen_variants.extend(expand_fen_variants(f))
    fen_variants = list(dict.fromkeys(fen_variants))
    cands.extend(fen_variants)

    # Notaciones algebraicas y straddle
    notations = [
        "Rxh7", "rxh7", "b7xh7", "1...Rxh7", "1... Rxh7",
        "Rxh7Kxh7", "Rc6Rxh7Kxh7", "Rc6+Rxh7Kxh7", "1. Rc6+ Rxh7 2. Kxh7",
        "straddle", "straddling", "straddlingcheckerboard", "straddling checkerboard",
        "straddlecheckerboard", "STRADDLE", "STRADDLINGCHECKERBOARD",
    ]
    cands.extend(notations)

    # Concatenaciones estilo Fase 3 / Fase 3.2 con los FENs clave (fen1, fen_Kxh7, fen_Rxh7_w)
    key_fens = [fen1]
    for s2, _, f2 in m2:
        if s2 in ("Kxh7", "Rxh7"):
            key_fens.append(f2)

    key_fen_vars = []
    for kf in key_fens:
        key_fen_vars.extend(expand_fen_variants(kf))
    key_fen_vars = list(dict.fromkeys(key_fen_vars))

    extras = [
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "ciaobellao",
        "FUBCDORACLETHINGKYMVPS",
        "fubcdoraclethingkymvps",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        M91,
        M91.lower(),
        "straddle",
        "straddlingcheckerboard",
    ]

    for fv in key_fen_vars:
        cands.append(PHASE31_PREFIX + fv)
        for ex in extras:
            cands.append(fv + ex)
            cands.append(ex + fv)
            cands.append(fv + " " + ex)
            cands.append(ex + " " + fv)

    for nt in notations:
        for ex in extras:
            cands.append(nt + ex)
            cands.append(ex + nt)

    meta = {
        "m1": m1,
        "m2_count": len(m2),
        "m2_sample": [(s, u, f) for s, u, f in m2[:10]],
        "m3_count": len(m3_all),
        "unique_fens": len(set(fens_all)),
    }
    return list(dict.fromkeys(cands)), meta


def summarize_p32_docs() -> None:
    print("\n" + "=" * 75)
    print("TAREA 2: RESUMEN DE MAPA_ATAQUE_P32_TRAILING.md Y OBJETIVO_3_P32_TRAILING.md")
    print("=" * 75)

    for fn in ("MAPA_ATAQUE_P32_TRAILING.md", "OBJETIVO_3_P32_TRAILING.md"):
        p = BASE_DIR / fn
        txt = p.read_text(encoding="utf-8")
        print(f"\n--- {fn} ({len(txt):,} chars / {len(txt.splitlines())} lineas) ---")
        for ln in txt.splitlines():
            s = ln.strip()
            if s.startswith("#") or "Sin probar" in s or "qued" in s.lower() or "cerrado" in s.lower():
                if len(s) <= 180:
                    print(" ", s)


def main() -> None:
    t0 = time.time()
    print("=== EXP 635: ARBOL FORZADO 1... Rxh7 DEL FEN DE FASE 3 + DOCS P32_TRAILING ===")
    run_positive_controls()

    # Verificar FEN pre-budista tiene Rc6+
    pre_moves = generate_legal_moves(FEN_PRE_BUDDHIST)
    has_rc6 = any(s.startswith("Rc6") for s, _, _ in pre_moves)
    print(f"\n[Verificacion FEN Pre-Budista] Movimientos legales: {len(pre_moves)} | Rc6+ presente: {has_rc6}")

    cands, meta = build_candidates()
    print(f"[Verificacion FEN Fase 3] Movimientos legales negros: {len(meta['m1'])} -> {meta['m1'][0]}")
    print(f"[Arbol 2-ply] Respuestas blancas legales tras 1...Rxh7: {meta['m2_count']}")
    for s, u, f in meta["m2_sample"]:
        print(f"    2. {s:8s} ({u}) -> {f}")
    print(f"[Arbol 3-ply] Continuaciones tras top respuestas blancas: {meta['m3_count']} | FENs unicos: {meta['unique_fens']}")

    pool: set[bytes] = set()
    for s in cands:
        b = s.encode("utf-8")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        pool.update((b, h1, h2))

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    hits = 0
    evals = 0
    for fn, ct in targets.items():
        for pw in pool:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"  [HIT] {fn} ({md}) pw={pw[:72]!r} -> {res}")

    print(f"\nRESUMEN EXP 635: cands_str={len(cands):,} | pool_bytes={len(pool):,} | evals={evals:,} | hits={hits} | tiempo={time.time() - t0:.2f}s")
    summarize_p32_docs()


if __name__ == "__main__":
    main()
