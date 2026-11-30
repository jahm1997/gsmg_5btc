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

def extract_puzzle_matrices():
    img = np.array(Image.open(os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png")).convert("RGB"))[:1047, :1048]
    grid_14 = []
    bin_14 = []
    for R in range(14):
        row_c, row_b = [], []
        for C in range(14):
            y0, y1 = int(R * 1047 / 14.0) + 5, int((R + 1) * 1047 / 14.0) - 5
            x0, x1 = int(C * 1048 / 14.0) + 5, int((C + 1) * 1048 / 14.0) - 5
            patch = img[y0:y1, x0:x1].reshape(-1, 3)
            vals, cts = np.unique(patch, axis=0, return_counts=True)
            rgb = tuple(vals[np.argmax(cts)])
            if rgb == (0,0,0):
                row_c.append("K"); row_b.append(1)
            elif rgb == (255,255,255):
                row_c.append("W"); row_b.append(0)
            elif rgb == (63,72,204):
                row_c.append("B"); row_b.append(1)
            elif rgb == (255,242,0):
                row_c.append("Y"); row_b.append(0)
            elif rgb == (254,254,254):
                row_c.append("F"); row_b.append(0)
        grid_14.append(row_c)
        bin_14.append(row_b)

    # Extraer retícula 70x70 binaria exacta (Negro=1, resto=0) para capturar el conejo
    grid_70 = []
    for r70 in range(70):
        row70 = []
        y = int((r70 + 0.5) * 1047 / 70.0)
        for c70 in range(70):
            x = int((c70 + 0.5) * 1048 / 70.0)
            rgb = img[y, x]
            row70.append(1 if (rgb[0] < 50 and rgb[1] < 50 and rgb[2] < 50) else 0)
        grid_70.append(row70)

    return grid_14, bin_14, grid_70

def main():
    grid_14, bin_14, grid_70 = extract_puzzle_matrices()
    sopa_raw = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), encoding="utf-8").read().strip()
    p0 = sopa_raw.split("z")[0]
    dbbi = p0[:91]
    faed = p0[195:]
    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

    cands = set()

    # 1. Operador binario 14x14 (196 bits) y 24 bits de color sobre M91, dbbi, faed y hashes
    flat_bits = [b for r in bin_14 for b in r]
    bit_str_196 = "".join(map(str, flat_bits))
    bytes_196 = int(bit_str_196, 2).to_bytes(25, "big")
    cands.add(bit_str_196.encode())
    cands.add(sha256_hex(bit_str_196).encode())
    cands.add(bytes_196.hex().encode())
    cands.add(sha256_hex(bytes_196.hex()).encode())

    # 24 bits de color (Azul=1, Amarillo=0) en orden fila-mayor y en orden espiral
    col_bits_row = "".join("1" if grid_14[r][c] == "B" else "0" for r in range(14) for c in range(14) if grid_14[r][c] in ("B", "Y"))
    cands.add(col_bits_row.encode())
    cands.add(sha256_hex(col_bits_row).encode())
    val24 = int(col_bits_row, 2)
    cands.add(str(val24).encode())
    cands.add(hex(val24)[2:].encode())

    # 2. Transposición de dbbi (91 = 7x13) y M91 (91 = 7x13) y de ancho 14
    for s in (dbbi, m91, m91.lower(), faed):
        for w in (7, 13, 14):
            # Leer por columnas
            cols_out = "".join(s[i] for col in range(w) for i in range(col, len(s), w))
            cands.add(cols_out.encode())
            cands.add(sha256_hex(cols_out).encode())
            # Leer por columnas en reversa
            cands.add(cols_out[::-1].encode())
            cands.add(sha256_hex(cols_out[::-1]).encode())

    # 3. Suma / resta modular de dbbi (1..9) con bits 14x14 y con M91
    dbbi_nums = [ord(c) - ord("a") + 1 for c in dbbi]
    for mode in ("add", "sub", "xor"):
        res_91 = []
        for i, d in enumerate(dbbi_nums):
            b = flat_bits[i]
            if mode == "add": v = (d + b) % 10
            elif mode == "sub": v = (d - b) % 10
            else: v = d ^ b
            res_91.append(str(v))
        s_res = "".join(res_91)
        cands.add(s_res.encode())
        cands.add(sha256_hex(s_res).encode())

    # 4. Nido del conejo 70x70: extraer la caja 20x20 central (filas 30..49, cols 30..49 -> 400 bits = 50 bytes)
    # y la caja de las 7 celdas blancas del conejo (175 bits)
    rabbit_cells = [(6,6),(6,7),(7,6),(7,7),(7,8),(7,9),(8,6)]
    nest_bits = ""
    for R, C in rabbit_cells:
        for sr in range(5):
            for sc in range(5):
                nest_bits += str(grid_70[R*5 + sr][C*5 + sc])
    cands.add(nest_bits.encode())
    cands.add(sha256_hex(nest_bits).encode())
    nest_hex = hex(int(nest_bits, 2))[2:]
    cands.add(nest_hex.encode())
    cands.add(sha256_hex(nest_hex).encode())

    # Caja exacta 20x20 del nucleo 4x4 (filas 6..9, cols 6..9 -> 20x20 = 400 bits)
    core_bits = "".join(str(grid_70[r][c]) for r in range(30, 50) for c in range(30, 50))
    cands.add(core_bits.encode())
    cands.add(sha256_hex(core_bits).encode())
    core_hex = hex(int(core_bits, 2))[2:]
    cands.add(core_hex.encode())
    cands.add(sha256_hex(core_hex).encode())

    # 5. XOR de hashes conocidos (Fase 1, Fase 2, Fase 3, Fase 3.2, SalPhaseIon) de 32 bytes entre si
    known_hashes = [
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", # P1
        "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf", # P2
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5", # P3
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c", # P3.2
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", # SalPhaseIon
    ]
    h_bytes = [bytes.fromhex(h) for h in known_hashes]
    for i in range(len(h_bytes)):
        for j in range(i + 1, len(h_bytes)):
            x = bytes(a ^ b for a, b in zip(h_bytes[i], h_bytes[j])).hex()
            cands.add(x.encode())
            cands.add(sha256_hex(x).encode())

    # XOR de los 5 hashes acumulados
    x_all = h_bytes[0]
    for hb in h_bytes[1:]:
        x_all = bytes(a ^ b for a, b in zip(x_all, hb))
    cands.add(x_all.hex().encode())
    cands.add(sha256_hex(x_all.hex()).encode())

    print(f"=== EXP 463: OPERADORES MATRIZ 14x14, NIDO 70x70 Y XOR DE HASHES ===")
    print(f"Candidatos únicos: {len(cands)}")
    t0 = time.time()
    hits, evals = 0, 0
    for pwd in cands:
        for tname, ct in [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32)]:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"[¡HIT REAL!] {tname} {md} pwd={pwd!r} pt={res['pt'][:160]!r}")
    print(f"Evaluadas {evals} combinaciones AES en {time.time()-t0:.2f}s -> {hits} hits reales.")

if __name__ == "__main__":
    main()

