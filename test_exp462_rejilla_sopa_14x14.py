import os
import time
import base64
import hashlib
import numpy as np
from PIL import Image
try:
    from puzzles.gsmg_5btc import gsmg_oracle
except ModuleNotFoundError:
    import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_ct(filename):
    with open(os.path.join(BASE_DIR, filename), "r", encoding="utf-8") as f:
        return base64.b64decode("".join(f.read().split()))

CT_SAL = load_ct("ct_salphaseion.txt")
CT_COS = load_ct("ct_cosmic.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def extract_14x14_colors():
    img = np.array(Image.open(os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png")).convert("RGB"))[:1047, :1048]
    grid = []
    for R in range(14):
        row = []
        for C in range(14):
            y0, y1 = int(R * 1047 / 14.0) + 5, int((R + 1) * 1047 / 14.0) - 5
            x0, x1 = int(C * 1048 / 14.0) + 5, int((C + 1) * 1048 / 14.0) - 5
            patch = img[y0:y1, x0:x1].reshape(-1, 3)
            vals, cts = np.unique(patch, axis=0, return_counts=True)
            rgb = tuple(vals[np.argmax(cts)])
            if rgb == (0,0,0): row.append("K")
            elif rgb == (255,255,255): row.append("W")
            elif rgb == (63,72,204): row.append("B")
            elif rgb == (255,242,0): row.append("Y")
            elif rgb == (254,254,254): row.append("F")
            else: row.append("?")
        grid.append(row)
    return grid

def ccw_spiral_coords_14x14():
    """Devuelve las 196 coordenadas (r, c) en orden espiral CCW empezando en (0,0)."""
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1):
            coords.append((r, left))
        left += 1
        for c in range(left, right + 1):
            coords.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((top, c))
            top += 1
    return coords

def get_architect_monologue():
    raw = open(os.path.join(BASE_DIR, "pt_phase32_completo_raw.bin"), "rb").read().splitlines()[4]
    eb_ascii = raw.decode("latin1").encode("cp273").decode("ascii")
    key = "THEMATRIXHASYOU"
    return "".join(chr(((ord(key[i % len(key)].lower()) - ord(c.lower())) % 26) + ord("a")) for i, c in enumerate(eb_ascii))

def english_score(s: str) -> float:
    if not s:
        return 0.0
    vowels = sum(1 for c in s.lower() if c in "aeiou")
    common = sum(1 for c in s.lower() if c in "etaoinshrdlu")
    return (vowels / len(s)) * 0.4 + (common / len(s)) * 0.6

def main():
    grid = extract_14x14_colors()
    spiral = ccw_spiral_coords_14x14()
    row_major = [(r, c) for r in range(14) for c in range(14)]
    col_major = [(r, c) for c in range(14) for r in range(14)]

    sopa_raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), encoding="utf-8").read().strip()
    p0 = sopa_raw.split("z")[0]
    dbbi = p0[:91]
    faed = p0[195:]
    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    mono = get_architect_monologue()

    solved_chain = (
        "theseedisplanted"
        "theflowerblossomsthroughwhatseemstobeaconcretesurface"
        "causality"
        "SafenetLunaHSM11110"
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
        "matrixsumlist"
        "lastwordsbeforearchichoice"
        "thispassword"
        "ciaobellao"
    )

    texts = {
        "M91_rep": (m91 * 3)[:196],
        "M91_rev": (m91[::-1] * 3)[:196],
        "dbbi_rep": (dbbi * 3)[:196],
        "faed_0": faed[:196],
        "faed_196": faed[196:392],
        "faed_374": faed[-196:],
        "mono_head": mono[:196],
        "mono_tail": mono[-196:],
        "mono_source": mono[mono.find("returntothesourcecodes"):mono.find("returntothesourcecodes")+196],
        "solved_chain": (solved_chain * 2)[:196],
        "sopa_head": sopa_raw[:196],
        "day1": ("GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe" * 4)[:196],
    }

    masks = {
        "Y(9)": lambda r, c: grid[r][c] == "Y",
        "B(15)": lambda r, c: grid[r][c] == "B",
        "Y+B(24)": lambda r, c: grid[r][c] in ("Y", "B"),
        "W(85)": lambda r, c: grid[r][c] == "W",
        "W+F(86)": lambda r, c: grid[r][c] in ("W", "F"),
        "K(86)": lambda r, c: grid[r][c] == "K",
        "Rabbit7": lambda r, c: (r, c) in {(6,6),(6,7),(7,6),(7,7),(7,8),(7,9),(8,6)},
    }

    cands = set()
    notable = []
    for tname, txt in texts.items():
        for oname, coords in [("row", row_major), ("col", col_major), ("spiral", spiral)]:
            # Colocar cada letra en el tablero 14x14
            board = [[""] * 14 for _ in range(14)]
            for idx, (r, c) in enumerate(coords):
                board[r][c] = txt[idx]

            for mname, mfn in masks.items():
                # Lectura por filas de la mascara
                ext_row = "".join(board[r][c] for r in range(14) for c in range(14) if mfn(r, c))
                # Lectura por orden de coords de la mascara
                ext_ord = "".join(board[r][c] for r, c in coords if mfn(r, c))
                for ext in (ext_row, ext_ord):
                    cands.add(ext.encode())
                    cands.add(ext.lower().encode())
                    cands.add(sha256_hex(ext).encode())
                    cands.add(sha256_hex(ext.lower()).encode())
                    if mname in ("Y(9)", "B(15)", "Y+B(24)", "Rabbit7"):
                        sc = english_score(ext)
                        if sc > 0.56:
                            notable.append((sc, tname, oname, mname, ext))

    # También rotaciones 90/180/270 de la mascara Y+B sobre mono_tail, solved_chain, M91
    for rot_k in (1, 2, 3):
        arr = np.array(grid)
        rot_arr = np.rot90(arr, k=rot_k)
        for tname in ("M91_rep", "mono_tail", "solved_chain"):
            txt = texts[tname]
            board = [[""] * 14 for _ in range(14)]
            for idx, (r, c) in enumerate(row_major):
                board[r][c] = txt[idx]
            ext_yb = "".join(board[r][c] for r in range(14) for c in range(14) if rot_arr[r, c] in ("Y", "B"))
            cands.add(ext_yb.encode())
            cands.add(sha256_hex(ext_yb).encode())

    notable.sort(reverse=True)
    print(f"=== EXP 462: REJILLA / SOPA DE LETRAS 14x14 ===")
    print(f"Candidatos únicos generados: {len(cands)}")
    print("Top 10 lecturas más parecidas a inglés en máscaras Y / B / Y+B / Rabbit7:")
    for sc, tn, on, mn, ex in notable[:10]:
        print(f"  score={sc:.2f} | {tn:12s} | {on:6s} | {mn:7s} -> {ex}")

    t0 = time.time()
    hits, evals = 0, 0
    for pwd in cands:
        for tname, ct in [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32)]:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"[¡HIT REAL!] {tname} {md} pwd={pwd!r} pt={res['pt'][:150]!r}")

    print(f"Evaluadas {evals} combinaciones AES en {time.time()-t0:.2f}s -> {hits} hits reales.")

if __name__ == "__main__":
    main()

