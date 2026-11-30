"""
Experimento 20: Ejecucion completa de los Puntos 1 y 2 (Ancla #FEFEFE = 64 Col-major / 104 Row-major + 8k+7 + dbbi/faed -> salph_inner)
=======================================================================================================================================
Ejecuta sistematicamente:
1. Punto 1: Tiras de 196 y 172 celdas (86 negras / 86 blancas) en Col-major (donde #FEFEFE=(7,4) es EXACTAMENTE la posicion 64 1-based),
   Row-major (103/104), Phase-0 spiral (164) y Ulam spiral (19):
   - Zero-out (poner en 0 o eliminar) la posicion 64 (#FEFEFE) y las posiciones primas 8k+7.
   - Tomar los primeros 64 bits hasta #FEFEFE, los 64 bits posteriores, y la combinacion con 'thispassword', 'enter',
     'ourfirsthintisyourlastcommand', 'fourfirsthintisyourlastcommand', 'anstoo', y los primos Ulam 8k+7.
   - Evaluar con SHA256 simple y DOBLE SHA256 (por los dos 'shabef' que envuelven a salph_inner).
2. Punto 2: Bloques 'dbbi' (91 chars) y 'faed' (570 chars):
   - Zero-out (reemplazar por '0'/'o' o eliminar, o insertar '0'/'o') en:
     * Posicion 64 (1-based y 0-based)
     * Posicion 103 y 104 (en faed)
     * Multiplos de 64 (64, 128, 192, 256, 320, 384, 448, 512)
     * Posiciones 8k+7 (7, 15, 23, 31, ...)
     * Primos de la forma 8k+7 (7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191, ...)
     * Todos los primos <= 570
     * Reordenamiento en matriz 7x13 (dbbi) y 19x30 / 15x38 / 10x57 (faed) leida por columnas, espiral CCW y Ulam.
   - Decodificar via a..i->1..9, o->0 -> int -> hex/bytes, y tambien en base-9 y ASCII directo,
     y probar cada resultado (mas sus combinaciones con 'thispassword'/'enter') contra los 4 oraculos (SALPH, P32, URLBLOB, COSMIC).
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

DBBI = "dbbibfbhccbegbihabebeiheggegebebbgehhebhhfbabfdhbeffcdbbfccecgbfbeeggecbedcibfbffgigbeeeabe"
FAED = (
    "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgb"
    "fgefgaiifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegd"
    "ebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceaicebgbgiecdeggfg"
    "egaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhic"
    "gaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafeh"
    "gcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiici"
    "gfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbechceabfb"
    "edbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
)
# Nota: verificamos longitud exacta de DBBI y FAED desde la sopa oficial
SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]
print(f"Longitudes exactas verificadas: DBBI={len(DBBI)}, FAED={len(FAED)}")

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True

# 1. Extraer tablero 14x14
img = Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB")
arr = np.array(img)[:1047, :1048]
ch, cw = 1047 / 14.0, 1048 / 14.0

grid = [["" for _ in range(14)] for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r*ch)+5:int((r+1)*ch)-5, int(c*cw)+5:int((c+1)*cw)-5]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid[r][c] = "F"
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 1500:
            grid[r][c] = "B"
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 1500:
            grid[r][c] = "Y"
        elif ((sr < 30) & (sg < 30) & (sb < 30)).mean() > 0.5:
            grid[r][c] = "K"
        else:
            grid[r][c] = "W"

col_coords = [(r, c) for c in range(14) for r in range(14)]
row_coords = [(r, c) for r in range(14) for c in range(14)]

def ccw_spiral(r_tot, c_tot):
    vis = [[False]*c_tot for _ in range(r_tot)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(r_tot*c_tot):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < r_tot and 0 <= nc < c_tot and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

def ulam_ccw(rows=14, cols=14, cr=7, cc=6):
    pos = [(cr, cc)]
    dirs = [(0,1),(-1,0),(0,-1),(1,0)]
    step=1; r,c=cr,cc
    while len(pos)<rows*cols:
        for di in range(4):
            dr,dc=dirs[di]
            for _ in range(step):
                r+=dr; c+=dc
                if 0<=r<rows and 0<=c<cols: pos.append((r,c))
            if di%2==1: step+=1
    return pos

p0_coords = ccw_spiral(14, 14)
ul_coords = ulam_ccw(14, 14, 7, 6)

# Semillas candidatas
seeds = {}
def add_seed(lbl: str, b: bytes):
    if b and lbl not in seeds:
        seeds[lbl] = b

# --- PUNTO 2: Transformaciones zero-out sobre DBBI (91) y FAED (570) ---
def generate_block_variants(name: str, block: str):
    n = len(block)
    # Distintos ordenamientos de lectura del bloque (lineal, reverso, matrices 2D en Col-major y Espiral CCW)
    orderings = [("lin", block), ("rev", block[::-1])]
    if n == 91:
        for R, C in [(7, 13), (13, 7)]:
            # Row-major -> leer en Col-major o Espiral
            mat = [list(block[r*C:(r+1)*C]) for r in range(R)]
            col_read = "".join(mat[r][c] for c in range(C) for r in range(R))
            sp_read  = "".join(mat[r][c] for r, c in ccw_spiral(R, C))
            orderings.append((f"col_{R}x{C}", col_read))
            orderings.append((f"sp_{R}x{C}", sp_read))
            # Llenado en espiral -> leer por filas/columnas
            mat_sp = [[""]*C for _ in range(R)]
            for idx_s, (r, c) in enumerate(ccw_spiral(R, C)):
                mat_sp[r][c] = block[idx_s]
            unsp_row = "".join(mat_sp[r][c] for r in range(R) for c in range(C))
            unsp_col = "".join(mat_sp[r][c] for c in range(C) for r in range(R))
            orderings.append((f"unsp_row_{R}x{C}", unsp_row))
            orderings.append((f"unsp_col_{R}x{C}", unsp_col))
    elif n == 570:
        for R, C in [(19, 30), (30, 19), (15, 38), (10, 57)]:
            mat = [list(block[r*C:(r+1)*C]) for r in range(R)]
            col_read = "".join(mat[r][c] for c in range(C) for r in range(R))
            sp_read  = "".join(mat[r][c] for r, c in ccw_spiral(R, C))
            orderings.append((f"col_{R}x{C}", col_read))
            orderings.append((f"sp_{R}x{C}", sp_read))

    # Conjuntos de posiciones (1-based) para hacer zero-out
    pos_sets = {
        "none": set(),
        "pos64": {64},
        "pos64_0b": {65},
        "pos104": {104},
        "pos103": {103},
        "pos64_104": {64, 104},
        "pos64_103": {64, 103},
        "mult64": {k for k in range(64, n+1, 64)},
        "mult8": {k for k in range(8, n+1, 8)},
        "8k7_1b": {8*k + 7 for k in range(n) if 8*k + 7 <= n},
        "8k7_0b": {8*k + 8 for k in range(n) if 8*k + 8 <= n},
        "primes_8k7": {8*k + 7 for k in range(n) if 8*k + 7 <= n and is_prime(8*k + 7)},
        "primes_all_1b": {k for k in range(1, n+1) if is_prime(k)},
        "primes_all_0b": {k+1 for k in range(n) if is_prime(k)},
        "comp_all_1b": {k for k in range(1, n+1) if not is_prime(k)},
        "fefefe_101010": {k for k in range(1, n+1) if ((k-1) % 6) in (0, 2, 4)},  # patron 101010
    }

    trans_1_9 = str.maketrans("abcdefghio", "1234567890")
    trans_0_8 = str.maketrans("abcdefghi", "012345678")

    for oname, seq in orderings:
        # Cortar en 64 o 104 directamente
        for cut in (64, 103, 104):
            if cut < len(seq):
                s_cut = seq[:cut]
                num_c = int(s_cut.translate(trans_1_9))
                hx_c  = hex(num_c)[2:]
                if len(hx_c) % 2: hx_c = "0" + hx_c
                add_seed(f"{name}_{oname}_cut{cut}_hex", hx_c.encode())
                add_seed(f"{name}_{oname}_cut{cut}_raw", bytes.fromhex(hx_c))

        for pname, pset in pos_sets.items():
            # Modo A: reemplazar posiciones en pset por 'o' ('0')
            chars_zero = ["o" if (i+1) in pset else ch for i, ch in enumerate(seq)]
            s_zero = "".join(chars_zero).translate(trans_1_9)
            if s_zero.strip("0"):
                val = int(s_zero)
                hx = hex(val)[2:]
                if len(hx) % 2: hx = "0" + hx
                raw = bytes.fromhex(hx)
                add_seed(f"{name}_{oname}_{pname}_z0_raw", raw)
                add_seed(f"{name}_{oname}_{pname}_z0_hex", hx.encode())
                add_seed(f"{name}_{oname}_{pname}_z0_dec", s_zero.encode())

            # Modo B: eliminar posiciones en pset (ASCII 127 DEL)
            chars_del = [ch for i, ch in enumerate(seq) if (i+1) not in pset]
            if chars_del:
                s_del = "".join(chars_del).translate(trans_1_9)
                val_d = int(s_del)
                hx_d = hex(val_d)[2:]
                if len(hx_d) % 2: hx_d = "0" + hx_d
                raw_d = bytes.fromhex(hx_d)
                add_seed(f"{name}_{oname}_{pname}_del_raw", raw_d)
                add_seed(f"{name}_{oname}_{pname}_del_hex", hx_d.encode())
                add_seed(f"{name}_{oname}_{pname}_del_dec", s_del.encode())
                # Base 9 (a=0..i=8)
                s_b9 = "".join(chars_del).translate(trans_0_8)
                val_b9 = int(s_b9, 9)
                hx_b9 = hex(val_b9)[2:]
                if len(hx_b9) % 2: hx_b9 = "0" + hx_b9
                add_seed(f"{name}_{oname}_{pname}_b9_raw", bytes.fromhex(hx_b9))
                add_seed(f"{name}_{oname}_{pname}_b9_hex", hx_b9.encode())

        # Modo C: Zero-out por valor de caracter (primos b,c,e,g={2,3,5,7} -> '0' o compuestos a,d,f,h,i -> '0')
        for cname, cset in [("val_primes_bceg", set("bceg")), ("val_comp_adfhi", set("adfhi")), ("val_f1_e0", set("ef"))]:
            if cname == "val_f1_e0":
                # Regla binaria primos: b,c,e,g -> 1 y resto -> 0
                bits_p = "".join("1" if ch in "bceg" else "0" for ch in seq)
                val_bp = int(bits_p, 2)
                hx_bp = hex(val_bp)[2:]
                if len(hx_bp) % 2: hx_bp = "0" + hx_bp
                add_seed(f"{name}_{oname}_primebits_raw", bytes.fromhex(hx_bp))
                add_seed(f"{name}_{oname}_primebits_hex", hx_bp.encode())
                add_seed(f"{name}_{oname}_primebits_bin", bits_p.encode())
            else:
                s_vz = "".join("0" if ch in cset else ch.translate(trans_1_9) for ch in seq)
                if s_vz.strip("0"):
                    val_vz = int(s_vz)
                    hx_vz = hex(val_vz)[2:]
                    if len(hx_vz) % 2: hx_vz = "0" + hx_vz
                    add_seed(f"{name}_{oname}_{cname}_z0_raw", bytes.fromhex(hx_vz))
                    add_seed(f"{name}_{oname}_{cname}_z0_hex", hx_vz.encode())

generate_block_variants("dbbi", DBBI)
generate_block_variants("faed", FAED)

# --- PUNTO 1: Combinaciones de Col-major 64 / 86-86 con thispassword / enter / shabef ---
col_bits196 = "".join("1" if grid[r][c] in ("K", "B") else "0" for r, c in col_coords)
# En col_coords, el indice 63 (64 1-based) es #FEFEFE (7,4)!
col_64_before_F = col_bits196[:64]
col_64_after_F  = col_bits196[64:128]
col_196_zF      = col_bits196[:63] + "1" + col_bits196[64:]  # invertir F

# Tira de 172 celdas Yin-Yang en Col-major:
col_yy_coords = [(r, c) for r, c in col_coords if grid[r][c] in ("K", "W", "F")]
col_yy_bits   = "".join("1" if grid[r][c] == "K" else "0" for r, c in col_yy_coords)
col_yy_64a    = col_yy_bits[:64]
col_yy_64b    = col_yy_bits[64:128]

point1_pieces = [
    ("col64a_hex", f"{int(col_64_before_F, 2):016x}"),
    ("col64b_hex", f"{int(col_64_after_F, 2):016x}"),
    ("colyy64a_hex", f"{int(col_yy_64a, 2):016x}"),
    ("colyy64b_hex", f"{int(col_yy_64b, 2):016x}"),
    ("col196_hex", hex(int(col_bits196, 2))[2:]),
    ("col196zF_hex", hex(int(col_196_zF, 2))[2:]),
    ("colyy172_hex", hex(int(col_yy_bits, 2))[2:]),
    ("k_sums", "5876564378776778597535657667"),
    ("w_sums", "7467768954666564646797774775"),
    ("ulam_primes", "72331477179103127151167191"),
    ("ulam_colors", "BYYYBBBYBBB"),
    ("ulam_mask", "0x477"),
    ("ulam_24mask", "89DCFD"),
    ("fefefe_64", "64"),
    ("fefefe_104", "104"),
    ("fefefe_bin", "101010"),
]

soup_commands = [
    "",
    "thispassword",
    "enter",
    "enterthispassword",
    "thispasswordenter",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
]

for p1_name, p1_val in point1_pieces:
    for cmd in soup_commands:
        for sep in ("", " "):
            s_a = (p1_val + sep + cmd) if cmd else p1_val
            s_b = (cmd + sep + p1_val) if cmd else p1_val
            add_seed(f"P1_{p1_name}_{cmd}_A", s_a.encode())
            add_seed(f"P1_{p1_name}_{cmd}_B", s_b.encode())

print(f"Total semillas generadas (Puntos 1 y 2): {len(seeds)}")

ORACLES = [
    ("SALPH",  base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")),
    ("P32",    base64.b64decode("U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46zgKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4")),
    ("URLBLOB", base64.b64decode("".join((BASE_DIR / "ct_urlblob.txt").read_text().split()))),
    ("COSMIC",  base64.b64decode("".join((BASE_DIR / "ct_cosmic.txt").read_text().split()))),
]

def evp_md5(pw: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 6:
        return False
    pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr >= 0.80

hits = []
tested = 0
for sname, sbytes in seeds.items():
    # Chequear si el propio sbytes ya es ASCII legible (por si dbbi o faed decodifican directo a texto plano!)
    if len(sbytes) >= 6 and not sname.endswith("_hex") and not sname.endswith("_dec") and not sname.endswith("_bin") and not sname.startswith("P1_"):
        pr_direct = sum(1 for b in sbytes if 32 <= b <= 126) / len(sbytes)
        if pr_direct >= 0.85:
            print(f"★ DECODIFICACION DIRECTA LEGIBLE [{sname}]: {sbytes}")

    h1 = hashlib.sha256(sbytes).digest()
    h1_hex = h1.hex().encode()
    h2_raw = hashlib.sha256(h1).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()

    pw_list = [
        ("raw", sbytes),
        ("sha1_raw", h1),
        ("sha1_hex", h1_hex),
        ("sha2_raw", h2_raw),
        ("sha2_hex", h2_hex),
    ]
    for oname, blob in ORACLES:
        salt = blob[8:16]
        enc  = blob[16:]
        for vname, pwb in pw_list:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc)
                tested += 1
                if check_pt(pt):
                    body = pt[:-pt[-1]]
                    hits.append((oname, sname, vname, kname, body))

print(f"Total desencripciones ejecutadas: {tested}")
print(f"Hits encontrados: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

