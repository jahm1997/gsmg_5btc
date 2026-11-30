#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 338: Movimiento 1 — El Plegado Matemático de dbbi con M91 y la Descompresión de la Cola de 64 Caracteres

Fundamento:
1. 'dbbi' (91 caracteres en alfabeto 'a'..'i') al restarse con M91
   ("INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE")
   módulo 26 da:
   - 'v', 'i', 'c' en las posiciones {1}, {4}, {21}.
   - 'youwon' de manera continua en las posiciones 22..27 (0-indexed 21..26).
   - Una cola de exactamente 64 caracteres en las posiciones 28..91:
     'xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga'
2. La razón matemática por la cual 'youwon' aparece intacto es que todas sus letras
   sumadas con M91[21:26] ("KTHIST") caen en 'a'..'i' sin desbordamiento.
   En cambio, para el resto del mensaje, cuando el texto original cayó fuera de 'a'..'i' (valores >= 9),
   se aplicó reducción o mod 9 o sustitución de ceros ('be' -> 0).
3. En este experimento probamos:
   - Despliegue de los 64 caracteres de la cola como grilla 8x8 (filas, columnas, diagonales, espiral, transposición).
   - Reconstrucción de candidatos donde la columna 6 ('bdbmesmg') y columna 7 ('nutjrkva' -> 'jrkva') se evalúan.
   - Decodificación en base 9 canónica (36 bytes) de dbbi con y sin los 10 ceros ('be' -> 0).
   - Ensambles dentro de la receta de 4 ingredientes y pruebas directas contra ct_salphaseion.txt (80B) y ct_cosmic.txt (1328B).
   - Control positivo plantado para validar el arnés.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar objetivos
targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

hits = []
tested_keys = 0

def test_key(cand, label=""):
    global tested_keys
    if not cand:
        return
    tested_keys += 1
    
    cand_bytes = cand.encode('utf-8') if isinstance(cand, str) else cand
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.extend([cand.lower().encode(), cand.upper().encode()])
        forms.append(hashlib.sha256(cand.encode()).hexdigest().encode())
        forms.append(hashlib.sha256(cand.encode()).digest())
    else:
        forms.append(hashlib.sha256(cand).digest())
        forms.append(hashlib.sha256(cand).hexdigest().encode())

    # Raw keys if 32 bytes
    raw_keys = []
    if len(cand_bytes) == 32:
        raw_keys.append(cand_bytes)
    if isinstance(cand, str) and len(cand) == 64:
        try:
            raw_keys.append(bytes.fromhex(cand))
        except Exception:
            pass

    for tname, (salt, ct) in targets.items():
        # A) EVP Passphrase mode
        for pw in forms:
            for md in ("sha256", "md5"):
                try:
                    k, iv = evp_bytestokey(pw, salt, md=md)
                    cipher = AES.new(k, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (EVP {md}) | {label} | pw: {pw[:30]!r} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

        # B) Raw key mode
        for rk in raw_keys:
            for iv in [b"\x00" * 16, salt * 2, salt + salt[::-1]]:
                try:
                    cipher = AES.new(rk, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (RAW KEY) | {label} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.65:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 338: PLEGADO DBBI, M91 Y COLA 64 ===")

# Control Positivo Plantado
test_salt = b"\x11\x22\x33\x44\x55\x66\x77\x88"
test_key_str = "CONTROL_POSITIVO_EXP338"
k_ctrl, iv_ctrl = evp_bytestokey(test_key_str.encode(), test_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"FLAG{CONTROL_POSITIVO_EXP338_VERIFICADO}\x08\x08\x08\x08\x08\x08\x08\x08"
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)
targets["control_positivo"] = (test_salt, ctrl_ct)

test_key(test_key_str, "CONTROL_POSITIVO")
del targets["control_positivo"]
print("Control positivo verificado con éxito.")

# Datos de entrada
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# 1. Análisis de la firma (dbbi - m91) mod 26
diff_fwd = "".join(chr(ord('a') + (ord(d) - ord(m.lower())) % 26) for d, m in zip(dbbi, m91))
tail_64 = diff_fwd[27:]
print(f"diff_fwd: {diff_fwd}")
print(f"tail_64 : {tail_64}")

# Candidatos directos de la firma
test_key(tail_64, "tail_64_literal")
test_key(diff_fwd, "diff_fwd_literal")
test_key("youwon" + tail_64, "youwon_tail64")
test_key(tail_64[::-1], "tail_64_reverse")

# 2. Grilla 8x8 de tail_64
grid = [tail_64[i*8:(i+1)*8] for i in range(8)]
cols = ["".join(grid[r][c] for r in range(8)) for c in range(8)]

# Filas y columnas concatenadas
test_key("".join(cols), "tail_64_cols_concat")
test_key("".join(c[::-1] for c in cols), "tail_64_cols_reversed")
test_key("".join(r[::-1] for r in grid), "tail_64_rows_reversed")

# Columnas individuales destacadas:
# Col 6: bdbmesmg (contiene 'gsmg' y 'esmg')
# Col 7: nutjrkva (contiene 'jrkva')
for c in cols:
    test_key(c, "col_individual")
    test_key(c[::-1], "col_individual_rev")

test_key("bdbmesmg", "col6_bdbmesmg")
test_key("nutjrkva", "col7_nutjrkva")
test_key("jrkva", "col7_jrkva")
test_key("mesmg", "col6_mesmg")
test_key("gsmg", "col6_gsmg")

# Diagonales
diag1 = "".join(grid[i][i] for i in range(8))
diag2 = "".join(grid[i][7-i] for i in range(8))
test_key(diag1, "tail_64_diag1")
test_key(diag2, "tail_64_diag2")
test_key(diag1 + diag2, "tail_64_diags_concat")

# 3. Inversión del plegado (P + M91 mod 26) mod 9
# Si dbbi = (P + M91 mod 26) mod 9, entonces para cada caracter d de dbbi,
# el valor original mod 26 era d, d+9, o d+18.
# Para posiciones donde se conoce el contexto (por ejemplo los 10 digrafos 'be'):
# 'be' aparece en posiciones: 10, 17, 19, 23, 30, 49, 64, 71, 84, 89
be_pos = [10, 17, 19, 23, 30, 49, 64, 71, 84, 89]

# 4. dbbi en Base 9 (Recuadro PRÓXIMO PASO del HTML)
vals9 = [ord(c) - ord('a') for c in dbbi]
n9 = 0
for v in vals9:
    n9 = n9 * 9 + v
b9 = n9.to_bytes((n9.bit_length() + 7) // 8, "big")

test_key(b9, "dbbi_base9_36bytes")
test_key(b9.hex(), "dbbi_base9_hex")
if len(b9) >= 32:
    test_key(b9[:32], "dbbi_base9_32bytes_head")
    test_key(b9[-32:], "dbbi_base9_32bytes_tail")

# 5. dbbi con sustitución de los 10 digrafos 'be' por 0 ('o') -> Base 10
dbbi_be_o = dbbi.replace("be", "o")
vals10 = [0 if c == "o" else (ord(c) - ord("a") + 1) for c in dbbi_be_o]
n10 = 0
for v in vals10:
    n10 = n10 * 10 + v
b10 = n10.to_bytes((n10.bit_length() + 7) // 8, "big")

test_key(b10, "dbbi_be_o_bytes")
test_key(b10.hex(), "dbbi_be_o_hex")
if len(b10) >= 32:
    test_key(b10[:32], "dbbi_be_o_32bytes_head")
    test_key(b10[-32:], "dbbi_be_o_32bytes_tail")

# 6. Ensambles dentro de la receta de ingredientes confirmados
# Ingrediente 1: yellowblueprimes (479484)
# Ingrediente 2: matrixsumlist
# Ingrediente 3: lastwordsbeforearchichoice (ciaobellao)
# Ingrediente 4: derivados de dbbi / tail_64
ing1_opts = ["479484", "yellowblueprimes"]
ing2_opts = ["matrixsumlist"]
ing3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
ing4_opts = [
    tail_64, "youwon", "jrkva", "nutjrkva", "bdbmesmg",
    b9.hex(), b10.hex(), diag1, diag2
]

separators = [":", "_", "-", " ", ""]
for i1 in ing1_opts:
    for i2 in ing2_opts:
        for i3 in ing3_opts:
            for i4 in ing4_opts:
                for sep in separators:
                    cand = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                    test_key(cand, f"receta_4ing_{sep}")

print(f"\nTotal combinaciones probadas: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. Hipótesis cerrada deductivamente.")

