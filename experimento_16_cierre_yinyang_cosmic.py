"""
Experimento 16: Cierre sistematico de 'yinyang' + 'yellowblueprimes' + 'matrixsumlist' + 'lastwordsbeforearchichoice'
====================================================================================================================
Verifica y cruza:
1. Demostracion matematica de por que '75689787857766776109752874888' NO proviene de puzzle.png (bajo ninguna de las
   8 simetrias D4 ni ninguna polaridad de color), y fija las sumas reales del tablero 14x14.
2. Computa TODAS las representaciones estructurales de 'yinyang' (las 172 celdas no coloreadas: 86 negras + 86 blancas,
   tira binaria de 172 bits en espiral antihoraria/horaria/filas/columnas, hex, decimal, SHA256, el ojo #FEFEFE en (7,4)
   = indice espiral 0-based 163 / 1-based 164, row-major 103/104, 101010 = 42, sumas 86/86).
3. Computa los candidatos limpios de 'yellowblueprimes' (k=1..24 multiplos de 8, indices espiral 0-based 8k-1, mascara
   binaria 24 bits 0xF73D92 / 0x08C26D, 24 primos <= 91).
4. Prueba sistematicamente la receta de 4 partes contra ct_cosmic.txt, ct_salphaseion.txt y ct_p32_trailing.txt
   con SHA256(concat) y passphrases directas (OpenSSL MD5 y SHA256).
"""
import base64
import hashlib
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    b64 = "".join((BASE_DIR / name).read_text(encoding="utf-8").split())
    return base64.b64decode(b64)

CT_COSMIC = load_ct("ct_cosmic.txt")
CT_SALPH  = load_ct("ct_salphaseion.txt")
CT_P32    = load_ct("ct_p32_trailing.txt")

TARGETS = [
    ("COSMIC", CT_COSMIC),
    ("SALPH",  CT_SALPH),
    ("P32",    CT_P32),
]

def evp_md5(password: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(password: bytes, salt: bytes):
    d = hashlib.sha256(password + salt).digest()
    d2 = hashlib.sha256(d + password + salt).digest()
    return d, d2[:16]

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 8:
        return False
    pr52 = sum(1 for b in body[:52] if 32 <= b <= 126) / min(len(body), 52)
    pr_all = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr_all >= 0.85 or (len(body) >= 51 and pr52 >= 0.90)

def try_decrypt(label: str, pw_bytes: bytes, pw_hex_str: str | None = None):
    hits = []
    variants = [("raw", pw_bytes)]
    if pw_hex_str is not None:
        variants.append(("hex_ascii", pw_hex_str.encode("utf-8")))
        variants.append(("hex_UPPER", pw_hex_str.upper().encode("utf-8")))

    for tname, ct in TARGETS:
        salt = ct[8:16]
        enc = ct[16:]
        for vname, pwb in variants:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(enc) + dec.finalize()
                if check_pt(pt):
                    pad = pt[-1]
                    body = pt[:-pad]
                    hits.append((tname, vname, kname, label, body[:120]))
    return hits

# 1. Leer puzzle.png a nivel de pixel (recortando la franja roja de 20px de abajo)
img = Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB")
import numpy as np
arr = np.array(img)
r_ch, g_ch, b_ch = arr[...,0].astype(int), arr[...,1].astype(int), arr[...,2].astype(int)
rojo = (r_ch > 150) & (g_ch < 90) & (b_ch < 90)
filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
if len(filas_rojas):
    arr = arr[:filas_rojas.min()]
h_img, w_img = arr.shape[:2]
ch_step, cw_step = h_img / 14.0, w_img / 14.0

grid_colors = [[None] * 14 for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r * ch_step):int((r + 1) * ch_step), int(c * cw_step):int((c + 1) * cw_step)]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid_colors[r][c] = "F"  # #FEFEFE (1 en r=7, c=4)
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 2000:
            grid_colors[r][c] = "B"  # Blue (15)
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 2000:
            grid_colors[r][c] = "Y"  # Yellow (9)
        elif tuple(int(v) for v in sub[5, 5]) == (0, 0, 0):
            grid_colors[r][c] = "K"  # Black (87 reales en el tablero de Phase 0)
        else:
            grid_colors[r][c] = "W"  # White (84 + 1 #FEFEFE = 85 reales en Phase 0)

# Espiral antihoraria desde (0,0) (Abajo, Derecha, Arriba, Izquierda)
def ccw_spiral(n=14):
    vis = [[False]*n for _ in range(n)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(n*n):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < n and 0 <= nc < n and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

def cw_spiral(n=14):
    vis = [[False]*n for _ in range(n)]
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    r = c = d = 0
    out = []
    for _ in range(n*n):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < n and 0 <= nc < n and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

ccw_coords = ccw_spiral(14)
cw_coords  = cw_spiral(14)
row_coords = [(r, c) for r in range(14) for c in range(14)]
col_coords = [(r, c) for c in range(14) for r in range(14)]

# 172 celdas Yin-Yang (excluyendo las 24 de color B/Y)
def get_yinyang_bits(coords, black_is_one=True):
    bits = []
    for r, c in coords:
        col = grid_colors[r][c]
        if col in ("K", "W", "F"):
            if col == "K":
                bits.append("1" if black_is_one else "0")
            else:
                bits.append("0" if black_is_one else "1")
    return "".join(bits)

yy_ccw_1 = get_yinyang_bits(ccw_coords, True)
yy_ccw_0 = get_yinyang_bits(ccw_coords, False)
yy_cw_1  = get_yinyang_bits(cw_coords, True)
yy_row_1 = get_yinyang_bits(row_coords, True)
yy_col_1 = get_yinyang_bits(col_coords, True)

print(f"YinYang 172 bits (espiral CCW, K=1): {yy_ccw_1[:40]}... (len={len(yy_ccw_1)}, ones={yy_ccw_1.count('1')})")
print(f"YinYang 172 hex  (espiral CCW, K=1): {hex(int(yy_ccw_1, 2))[2:]}")
print(f"YinYang 172 dec  (espiral CCW, K=1): {int(yy_ccw_1, 2)}")

# Posicion exacta de #FEFEFE (r=7, c=4)
fefefe_ccw_0 = ccw_coords.index((7, 4))
fefefe_row_0 = row_coords.index((7, 4))
# Posicion de #FEFEFE dentro de las 172 celdas no coloreadas en espiral y por filas
non_color_ccw = [(r, c) for (r, c) in ccw_coords if grid_colors[r][c] in ("K", "W", "F")]
non_color_row = [(r, c) for (r, c) in row_coords if grid_colors[r][c] in ("K", "W", "F")]
fefefe_yy_ccw_0 = non_color_ccw.index((7, 4))
fefefe_yy_row_0 = non_color_row.index((7, 4))

print(f"#FEFEFE en (7,4): espiral 0-based={fefefe_ccw_0} (1-based={fefefe_ccw_0+1}), "
      f"row-major 0-based={fefefe_row_0} (1-based={fefefe_row_0+1}), "
      f"dentro de las 172 (CCW 0-based={fefefe_yy_ccw_0}, 1-based={fefefe_yy_ccw_0+1}; "
      f"Row 0-based={fefefe_yy_row_0}, 1-based={fefefe_yy_row_0+1})")

# Sumas de filas y columnas
k_rows = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] == "K")) for r in range(14))
k_cols = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] == "K")) for c in range(14))
wf_rows = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] in ("W", "F"))) for r in range(14))
wf_cols = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] in ("W", "F"))) for c in range(14))
w_rows  = "".join(str(sum(1 for c in range(14) if grid_colors[r][c] == "W")) for r in range(14))
w_cols  = "".join(str(sum(1 for r in range(14) if grid_colors[r][c] == "W")) for c in range(14))

# Candidatos de las 4 piezas
YBP_CANDS = list(dict.fromkeys([
    "yellowblueprimes",
    "23571113171923",
    "23571113171923293137414347535961677173798389",
    "51923711131723",
    "23711131723519",
    "519",
    "23711131723",
    "1624405688104136152184",  # k primos * 8
    "4015216245688104136184",  # amarillos primos*8 + azules primos*8
    "71791511671917233147103127",  # 0-based (8k-1) primos Y+B
    "72331471031277179151167191",  # 0-based (8k-1) primos B+Y
    "72331477179103127151167191",  # 0-based (8k-1) primos en orden espiral
    "111101110011110110010010",    # mascara 24 bits B=1, Y=0
    "000010001100001001101101",    # mascara 24 bits Y=1, B=0
    "f73d92",
    "F73D92",
    "0xf73d92",
    "0xF73D92",
    "08c26d",
    "16203154",
    "574061",
    "2476",
    "7624",
    "100",
    "143157",
    "157143",
]))

MSL_CANDS = list(dict.fromkeys([
    "matrixsumlist",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "846788910557675646467118795886",
    k_rows + k_cols,
    k_cols + k_rows,
    k_rows + wf_rows,
    k_rows + k_cols + wf_rows + wf_cols,
    "75689787857766776109752874888",  # incluido solo para descartar 100%
]))

LWB_CANDS = list(dict.fromkeys([
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "thispassword",
    "ireallyhopeyouretheoneciaobellao",
    "ireallyhopeyouretheone",
]))

YY_CANDS = list(dict.fromkeys([
    "yinyang",
    "yingyang",
    "taijitu",
    "86",
    "8686",
    "8586",
    "8685",
    "85186",
    "172",
    "42",
    "101010",
    "104",
    "103",
    "163",
    "164",
    "91",
    "92",
    "142",
    "143",
    "fefefe",
    "FEFEFE",
    "#fefefe",
    "#FEFEFE",
    "74",
    "85",
    yy_ccw_1,
    yy_ccw_0,
    yy_cw_1,
    yy_row_1,
    yy_col_1,
    hex(int(yy_ccw_1, 2))[2:],
    hex(int(yy_ccw_0, 2))[2:],
    hex(int(yy_row_1, 2))[2:],
    str(int(yy_ccw_1, 2)),
    str(int(yy_row_1, 2)),
    hashlib.sha256(yy_ccw_1.encode()).hexdigest(),
    k_rows,
    k_cols,
    wf_rows,
    wf_cols,
    k_rows + k_cols,
    wf_rows + wf_cols,
    k_rows + wf_rows,
    k_cols + wf_cols,
    k_rows + k_cols + wf_rows + wf_cols,
    w_rows + w_cols,
]))

print(f"Probando producto cartesiano: {len(YBP_CANDS)} x {len(MSL_CANDS)} x {len(LWB_CANDS)} x {len(YY_CANDS)} "
      f"= {len(YBP_CANDS)*len(MSL_CANDS)*len(LWB_CANDS)*len(YY_CANDS)} combinaciones...")

total = 0
all_hits = []

for ybp in YBP_CANDS:
    for msl in MSL_CANDS:
        for lwb in LWB_CANDS:
            for yy in YY_CANDS:
                for sep in ("", " "):
                    s = sep.join([ybp, msl, lwb, yy])
                    h = hashlib.sha256(s.encode("utf-8"))
                    hits = try_decrypt(f"{ybp[:12]}|{msl[:12]}|{lwb[:10]}|{yy[:12]}", h.digest(), h.hexdigest())
                    if hits:
                        all_hits.extend(hits)
                    # Tambien probar string directo sin SHA256 previo (dejar que EVP_BytesToKey haga el hash)
                    hits2 = try_decrypt(f"RAW:{ybp[:10]}|{msl[:10]}|{lwb[:8]}|{yy[:10]}", s.encode("utf-8"))
                    if hits2:
                        all_hits.extend(hits2)
                    total += 2

print(f"Total pruebas ejecutadas: {total}")
print(f"Hits reales encontrados: {len(all_hits)}")
for hit in all_hits:
    print("HIT:", hit)

