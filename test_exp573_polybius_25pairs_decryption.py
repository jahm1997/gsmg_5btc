"""
EXP 573: Descifrado Polybius 5x5 derivado de los 25 pares exactos de dbbi
aplicado sobre los 436 tokens de faed y los 63 tokens de dbbi.
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import numpy as np
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
RAW_SOUP = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
FAED = P0[195:765]

# Cuadrícula Polybius 5x5 derivada de los 25 pares de dbbi
POLY_GRID_PAIRS = [
    ['b', 'e', 'g', 'h', 'g'],
    ['b', 'b', 'e', 'f', 'b'],
    ['b', 'b', 'e', 'c', 'd'],
    ['c', 'e', 'h', 'b', 'b'],
    ['b', 'e', 'e', 'f', 'g'],
]

# Alfabeto estándar 5x5 (sin 'j')
POLY_GRID_STD_NO_J = [
    ['a', 'b', 'c', 'd', 'e'],
    ['f', 'g', 'h', 'i', 'k'],
    ['l', 'm', 'n', 'o', 'p'],
    ['q', 'r', 's', 't', 'u'],
    ['v', 'w', 'x', 'y', 'z'],
]

# Alfabeto estándar 5x5 (sin 'q')
POLY_GRID_STD_NO_Q = [
    ['a', 'b', 'c', 'd', 'e'],
    ['f', 'g', 'h', 'i', 'j'],
    ['k', 'l', 'm', 'n', 'o'],
    ['p', 'r', 's', 't', 'u'],
    ['v', 'w', 'x', 'y', 'z'],
]

# Alfabeto Keyed por los caracteres únicos de los 25 pares: 'b', 'e', 'g', 'h', 'f', 'c', 'd'
KEYED_CHARS = ['b', 'e', 'g', 'h', 'f', 'c', 'd']
REMAINING_NO_J = [c for c in "abcdefghiklmnopqrstuvwxyz" if c not in KEYED_CHARS]
KEYED_ALPHA_25 = KEYED_CHARS + REMAINING_NO_J
POLY_GRID_KEYED = [KEYED_ALPHA_25[r * 5 : (r + 1) * 5] for r in range(5)]


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qfile = BASE_DIR / "quadgrams_generated.tsv"
    if qfile.exists():
        with open(qfile, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) == 2:
                    qg[parts[0].upper()] = float(parts[1])
    floor = min(qg.values()) - 1.0 if qg else -20.0
    return qg, floor


QG, QG_FLOOR = load_quadgrams()


def qg_score(text: str) -> float:
    letters = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(letters) < 4:
        return QG_FLOOR * 4
    return sum(QG.get(letters[i : i + 4], QG_FLOOR) for i in range(len(letters) - 3)) / (len(letters) - 3)


def tokenize_dbbi(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ('b', 'e') and i + 1 < len(s):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens


def tokenize_faed(s: str) -> list[str]:
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ('g', 'i') and i + 1 < len(s):
            tokens.append(s[i : i + 2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens


def run_controls() -> None:
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648
    assert r32 and r32["racha"] == 447
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Ctrl 2: Polybius encode / decode identity
    test_msg = "HELLOWORLD"
    pos_map = {POLY_GRID_STD_NO_J[r][c].upper(): (r, c) for r in range(5) for c in range(5)}
    encoded_pairs = [pos_map[ch] for ch in test_msg]
    decoded_msg = "".join(POLY_GRID_STD_NO_J[r][c].upper() for r, c in encoded_pairs)
    assert decoded_msg == test_msg
    print("  [CTRL 2 PASS] Cifrado/Descifrado exacto en cuadrícula Polybius 5x5 verificado")

    # Ctrl 3: Tokenizer exact length verification
    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    assert len(tok_d) == 63, f"Esperado 63 tokens en dbbi, obtenido {len(tok_d)}"
    assert len(tok_f) == 436, f"Esperado 436 tokens en faed, obtenido {len(tok_f)}"
    print(f"  [CTRL 3 PASS] Tokenización verificada: dbbi = {len(tok_d)} tokens, faed = {len(tok_f)} tokens")

    # Ablation 1: Mutating one grid entry used in test_msg ('H' at 1, 2) breaks test recovery
    bad_grid = [row.copy() for row in POLY_GRID_STD_NO_J]
    bad_grid[1][2] = 'z'  # 'h' is at (1, 2)
    dec_bad = "".join(bad_grid[r][c].upper() for r, c in encoded_pairs)
    assert dec_bad != test_msg
    print("  [ABL 1 PASS] Mutación unitaria en cuadrícula rompe descifrado Polybius")


def sec1_polybius_decoding(cands: set[str]) -> list[tuple[str, str, float]]:
    print("\n" + "=" * 80)
    print("=== [1] DESCIFRADO POLYBIUS 5x5 SOBRE TOKENS DE dbbi (63) Y faed (436) ===")
    print("=" * 80)

    tok_d = tokenize_dbbi(DBBI)
    tok_f = tokenize_faed(FAED)
    print(f"Tokens dbbi: {len(tok_d)} tokens (ej: {tok_d[:8]}...)")
    print(f"Tokens faed: {len(tok_f)} tokens (ej: {tok_f[:8]}...)")

    grids = [
        ("Pairs_dbbi_grid", POLY_GRID_PAIRS),
        ("Standard_no_j", POLY_GRID_STD_NO_J),
        ("Standard_no_q", POLY_GRID_STD_NO_Q),
        ("Keyed_P25_unique", POLY_GRID_KEYED),
    ]

    scored: list[tuple[str, str, float]] = []

    # Map tokens to coordinates (0..4)
    # A token can be mapped by:
    # 1) Length or character value
    # 2) First character ord % 5
    # 3) Numeric value: ord(c) - 96 % 5 or (ord(c) - 97) % 5

    def token_to_coord(t: str, method: str) -> int:
        if method == "ord_mod5":
            return (ord(t[0]) - 96) % 5
        elif method == "ord0_mod5":
            return (ord(t[0]) - 97) % 5
        elif method == "len_and_ord":
            val = len(t) * 3 + (ord(t[-1]) - 96)
            return val % 5
        elif method == "char_div2":
            return min(4, max(0, (ord(t[0]) - 97) // 2))
        return 0

    methods = ["ord_mod5", "ord0_mod5", "len_and_ord", "char_div2"]

    for gname, grid in grids:
        print(f"\n--- Evaluando cuadrícula: {gname} ---")

        # 1.1 Decodificar dbbi (63 tokens -> 31 pares)
        for m_name in methods:
            coords = [token_to_coord(t, m_name) for t in tok_d]
            # Tomar pares consecutivos (c_2k, c_2k+1)
            dec_chars = []
            for k in range(0, len(coords) - 1, 2):
                r = coords[k]
                c = coords[k + 1]
                dec_chars.append(grid[r][c])
            s_dec = "".join(dec_chars)
            sc = qg_score(s_dec)
            cands.add(s_dec)
            scored.append((f"dbbi_{gname}_{m_name}", s_dec, sc))

            # Transpuesta (c, r)
            dec_tr = [grid[coords[k + 1]][coords[k]] for k in range(0, len(coords) - 1, 2)]
            s_tr = "".join(dec_tr)
            cands.add(s_tr)
            scored.append((f"dbbi_{gname}_{m_name}_tr", s_tr, qg_score(s_tr)))

        # 1.2 Decodificar faed (436 tokens -> 218 pares)
        for m_name in methods:
            coords_f = [token_to_coord(t, m_name) for t in tok_f]
            dec_f = []
            for k in range(0, len(coords_f) - 1, 2):
                r = coords_f[k]
                c = coords_f[k + 1]
                dec_f.append(grid[r][c])
            s_f = "".join(dec_f)
            sc_f = qg_score(s_f)
            cands.add(s_f)
            scored.append((f"faed_{gname}_{m_name}", s_f, sc_f))

            # Transpuesta (c, r)
            dec_f_tr = [grid[coords_f[k + 1]][coords_f[k]] for k in range(0, len(coords_f) - 1, 2)]
            s_f_tr = "".join(dec_f_tr)
            cands.add(s_f_tr)
            scored.append((f"faed_{gname}_{m_name}_tr", s_f_tr, qg_score(s_f_tr)))

            print(f"  dbbi({m_name:<11}): '{s_dec}' [QG={sc:.3f}]")
            print(f"  faed({m_name:<11}): '{s_f[:40]}...' [QG={sc_f:.3f}]")

    # 1.3 Mapeo directo sobre los 91 dígitos de dbbi y 570 de faed (sin tokenizar)
    print("\n--- Mapeo directo de pares de caracteres adyacentes en dbbi y faed ---")
    d19 = [ord(c) - 96 for c in DBBI]
    f19 = [ord(c) - 96 for c in FAED]

    for gname, grid in grids:
        # dbbi 91 chars -> 45 pares
        s_d_direct = "".join(grid[(d19[2 * k] - 1) % 5][(d19[2 * k + 1] - 1) % 5] for k in range(45))
        sc_dd = qg_score(s_d_direct)
        cands.add(s_d_direct)
        scored.append((f"dbbi_raw_pairs_{gname}", s_d_direct, sc_dd))

        # faed 570 chars -> 285 pares
        s_f_direct = "".join(grid[(f19[2 * k] - 1) % 5][(f19[2 * k + 1] - 1) % 5] for k in range(285))
        sc_fd = qg_score(s_f_direct)
        cands.add(s_f_direct)
        scored.append((f"faed_raw_pairs_{gname}", s_f_direct, sc_fd))

        print(f"  Raw dbbi 45-pairs ({gname:<16}): '{s_d_direct}' [QG={sc_dd:.3f}]")
        print(f"  Raw faed 285-pairs ({gname:<16}): '{s_f_direct[:40]}...' [QG={sc_fd:.3f}]")

    return scored


def sec2_oracle_eval(cands: set[str]) -> int:
    print("\n" + "=" * 80)
    print("=== [2] EVALUACION RIGUROSA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    pws: set[bytes] = set()
    for c in cands:
        if not c or len(c) > 300:
            continue
        b = c.encode("utf-8", errors="ignore")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

        # Receta cósmica
        cb1 = ("479484matrixsumlistciaobellao" + c).encode("utf-8")
        cb2 = (c + "479484matrixsumlistciaobellao").encode("utf-8")
        pws.add(cb1)
        pws.add(cb2)
        pws.add(hashlib.sha256(cb1).hexdigest().encode("ascii"))
        pws.add(hashlib.sha256(cb2).hexdigest().encode("ascii"))

    print(f"Total passphrases únicas generadas: {len(pws)}")
    print(f"Total evaluaciones criptográficas: {len(pws) * len(cts) * 2} (3 CTs x 2 KDFs)")

    hits = 0
    t_start = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:48]}...")
                    print(f"    Resultado: {res}")

    print(f"\nEvaluación en Oráculo completada en {time.time() - t_start:.2f}s | Hits encontrados: {hits}")
    return hits


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    run_controls()

    cands: set[str] = set()
    scored = sec1_polybius_decoding(cands)

    scored.sort(key=lambda x: x[2], reverse=True)
    print("\n" + "=" * 80)
    print("=== TOP 15 CANDIDATOS GENERADOS EN EXP 573 POR SCORE DE QUADGRAMAS ===")
    print("=" * 80)
    for rank, (label, s, sc) in enumerate(scored[:15], start=1):
        print(f"  #{rank:02d}: {s[:48]}... (QG={sc:.3f}, len={len(s)}) <- {label}")

    hits = sec2_oracle_eval(cands)

    print("\n" + "=" * 80)
    print(f"EXP 573 COMPLETADO CON EXITO en {time.time() - t0:.2f}s (Hits={hits})")
    print("=" * 80)


if __name__ == "__main__":
    main()
