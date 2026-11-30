#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 232: Lecturas Geométricas y Criptoanálisis de la Rejilla 8x8 de tail_64
================================================================================
tail_64: 'xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga'
Contiene palabras y siglas visibles:
- Col 7 contiene 'jrk' (alias del creador Jork Bogart)
- Col 6 contiene 'smg' (de GSMG)
- Fila 5 contiene 'desk'
- Fila 4 contiene 'wer'

Buscamos:
1. Lecturas espirales (CW, CCW, dentro hacia afuera).
2. Lecturas diagonales y boustrophedon.
3. Transposición por columnas según claves (GSMG, LUCY, VIC, ARCHITECT, MATRIX).
4. Pruebas directas de cada lectura contra salph_inner, p32_trailing y cosmic.
"""
import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

def load_oracle(fn):
    raw = (BASE_DIR / fn).read_bytes().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
grid = [list(tail_64[i*8:(i+1)*8]) for i in range(8)]

print("=== REJILLA 8x8 DE TAIL_64 ===")
for r in range(8):
    print(f"Row {r}: " + " ".join(grid[r]))

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        h = hashlib.md5() if md == "md5" else hashlib.sha256()
        h.update(d_i + pw + salt)
        d_i = h.digest()
        out += d_i
    return out[:32], out[32:48]

tested = 0
hits = []

def test_cand(s, desc=""):
    global tested
    if not s: return
    tested += 1
    pwb = s.encode() if isinstance(s, str) else s
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(pwb, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    pr = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13)) / max(1, len(clean))
                    if pr >= 0.65:
                        print(f"🎉 BINGO EN {oname} [{md}] con {desc}!")
                        print(f"  Plaintext: {clean}")
                        hits.append((oname, desc, clean))
            except: pass

# 1. Columnas normales y reversas
cols = ["".join(grid[r][c] for r in range(8)) for c in range(8)]
cols_str = "".join(cols)
cols_rev = "".join(c[::-1] for c in cols)
test_cand(cols_str, "cols_normal")
test_cand(cols_rev, "cols_rev")

# 2. Boustrophedon por filas (izq->der, der->izq alternado)
boustro_rows = "".join("".join(grid[r] if r % 2 == 0 else grid[r][::-1]) for r in range(8))
test_cand(boustro_rows, "boustro_rows")

# Boustrophedon por columnas (arriba->abajo, abajo->arriba)
boustro_cols = "".join("".join(grid[r][c] for r in (range(8) if c % 2 == 0 else range(7, -1, -1))) for c in range(8))
test_cand(boustro_cols, "boustro_cols")

# 3. Espiral en el sentido de las agujas del reloj (CW)
def spiral_cw(g):
    res = []
    top, bottom, left, right = 0, 7, 0, 7
    while top <= bottom and left <= right:
        for c in range(left, right + 1): res.append(g[top][c])
        top += 1
        for r in range(top, bottom + 1): res.append(g[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): res.append(g[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): res.append(g[r][left])
            left += 1
    return "".join(res)

sp_cw = spiral_cw(grid)
test_cand(sp_cw, "spiral_cw")
test_cand(sp_cw[::-1], "spiral_cw_rev")

# 4. Espiral antihoraria (CCW - igual que la espiral Génesis de Fase 0)
def spiral_ccw(g):
    res = []
    top, bottom, left, right = 0, 7, 0, 7
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): res.append(g[r][left])
        left += 1
        for c in range(left, right + 1): res.append(g[bottom][c])
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): res.append(g[r][right])
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): res.append(g[top][c])
            top += 1
    return "".join(res)

sp_ccw = spiral_ccw(grid)
test_cand(sp_ccw, "spiral_ccw")
test_cand(sp_ccw[::-1], "spiral_ccw_rev")

# 5. Diagonales (SW-NE y NW-SE)
diags_nw_se = []
for p in range(15):
    for r in range(8):
        c = p - r
        if 0 <= c < 8:
            diags_nw_se.append(grid[r][c])
str_nw_se = "".join(diags_nw_se)
test_cand(str_nw_se, "diags_nw_se")
test_cand(str_nw_se[::-1], "diags_nw_se_rev")

# 6. Reordenamiento por clave de transposición
# Claves de 8 letras o acortadas
keys_8 = [
    "GSMGIO5B", "ARCHITEC", "MATRIXHA", "FUBCDORA", "JORKBOGA",
    "THEMATRIX", "WHITERAB", "CIAOBELL", "YOURSELF", "GOODLUCK"
]
for k in keys_8:
    order = sorted(range(len(k[:8])), key=lambda i: k[i])
    trans_cols = "".join("".join(grid[r][col] for r in range(8)) for col in order)
    test_cand(trans_cols, f"trans_{k[:8]}")

# 7. Cruce de las lecturas en la Receta Cósmica
msl = "6108766549978798108108736759668"
lw = "yourselfselfgoodlucknever"
for read_cand in [sp_cw, sp_ccw, boustro_rows, boustro_cols, str_nw_se, cols_str]:
    for yy in ["yinyang", "salvation"]:
        receta = f"{read_cand}{msl}{lw}{yy}"
        test_cand(receta, f"cosmic_receta_{read_cand[:10]}")
        test_cand(hashlib.sha256(receta.encode()).hexdigest(), f"cosmic_sha_{read_cand[:10]}")

print(f"\nTotal pruebas ejecutadas en Exp 232: {tested}")
print(f"Hits: {len(hits)}")

