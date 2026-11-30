#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.08: EL GRAN LIENZO VISUAL ASCII 2D ("TODO ES TODO @MAPA_GSMG.html")
           Y LA EVALUACIÓN CRIPTOGRÁFICA DE PATRONES VISUALES
Demostración 124 - Integración Exhaustiva de Todas las Piezas del Acertijo en Rejillas 2D,
                   Parrilla Ancho Génesis 14, Tablero Global de Filas y Filtros de Densidad Halftone / Yin-Yang

Directiva del Usuario:
"si dale continuemos, aunque como bien dije la idea no era solo ver el ascii con los numeros romanos,
 si no con todo lo que hoy tenemos, todo todo sin excepción debiamos ponerlo en ascii y revisar si daba
 alguna estructura, ahora bien no solo coger abba y ponerlo en ascii y ver que imagen daba, no,
 si no coger todo todo todo 1 en cada fila todo junto y ver que daba y mover e intercambiar entre filas
 y ver si daba algo... pero TODO ES TODO @puzzles/gsmg_5btc/MAPA_GSMG.html"

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador (729 generados).
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en las lecturas ortogonales y permutaciones de filas del Gran Lienzo.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF y LUCY.
"""

import sys
import os
import json
import time
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

print("=" * 85)
print("INICIANDO PASO 5.08: EL GRAN LIENZO VISUAL ASCII 2D ('TODO ES TODO @MAPA_GSMG.html')")
print("Demostración 124 - Parrilla Ancho Génesis 14, Tablero Global de Filas y Filtros Halftone")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico ("causality" -> SHA-256)
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256)
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Control 3: Verificación del Tablero Génesis 14x14 y matrixsumlist
with open(BASE_DIR / "tablero_genesis_14x14.json") as f:
    genesis_rows = json.load(f)
genesis_196 = "".join(genesis_rows)
assert len(genesis_196) == 196 == 14 * 14
assert genesis_196.count('K') == 86  # Negro
assert genesis_196.count('W') == 85  # Blanco
assert genesis_196.count('B') == 15  # Azul
assert genesis_196.count('Y') == 9   # Amarillo
assert genesis_196.count('F') == 1   # #FEFEFE
msl_str = "6108766549978798108108736759668"
assert len(msl_str) == 31
print("  [CONTROL 3] Tablero Génesis 14x14 y matrixsumlist verificados al 100%:")
print(f"    - Celdas: 196 (86 K, 85 W, 15 B, 9 Y, 1 F) == 14 filas x 14 columnas")
print(f"    - matrixsumlist: {len(msl_str)} dígitos == '{msl_str}'")

# Control 4: Sopa SalPhaseIon 1,075 caracteres
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_raw = f.read().strip()
assert len(sopa_raw) == 1075
chunks = sopa_raw.split('z')
assert len(chunks) == 5
assert len(chunks[0]) == 765
assert len(chunks[1]) == 63
assert len(chunks[2]) == 29
assert len(chunks[3]) == 98
assert len(chunks[4]) == 116
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)
dbbi_str = bloques_json["dbbi"]
abba1_str = bloques_json["abba1"]
faed_str = bloques_json["faed"]
assert chunks[0][:91] == dbbi_str
assert chunks[0][91:195] == abba1_str
assert chunks[0][195:] == faed_str
agda_str = chunks[1]
cfob_str = chunks[2]
assert len(agda_str) == 63
assert len(cfob_str) == 29
print("  [CONTROL 4] Sopa SalPhaseIon (1,075 caracteres) verificada al 100%:")
print(f"    - Chunk 0: 765 chars (dbbi=91, abba1=104, faed=570)")
print(f"    - Chunk 1: agda=63 chars | Chunk 2: cfob=29 chars")
print(f"    - Chunk 3: 98 chars | Chunk 4: 116 chars")
print(f"    - Suma total con 4 delimitadores 'z': 765 + 63 + 29 + 98 + 116 + 4 == 1,075")

# Control 5: Reconstrucción unívoca de payload_91, tail_64 y s0
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
s0 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91))
assert s0[21:27] == "youwon"
assert s0[71:75] == "desk"
payload_91 = s0.upper()
tail_64 = payload_91[27:]
assert len(tail_64) == 64 == 8 * 8
romans_u = set("IVXLCDM")
print("  [CONTROL 5] Reconstrucción de s0, payload_91 y tail_64 verificada al 100%:")
print(f"    - s0[21:27] == '{s0[21:27]}' (YOUWON)")
print(f"    - s0[71:75] == '{s0[71:75]}' (DESK)")
print(f"    - tail_64: {len(tail_64)} caracteres == 8 filas x 8 columnas")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# 2. CONSTRUCCIÓN DE LOS 3 GRANDES LIENZOS VISUALES ASCII 2D
# =============================================================================
print("\n" + "=" * 85)
print("2. CONSTRUCCIÓN DE LOS 3 GRANDES LIENZOS VISUALES ASCII 2D ('TODO ES TODO')")
print("=" * 85)

# Catálogo completo de componentes del MAPA_GSMG.html
hexg = "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E6168432039303032206E614A2033302073656D695420656854"
fen = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
f3_str = "causalitySafenetLunaHSM11110" + hexg + fen

componentes_catalogo = {
    "01_genesis_tablero": genesis_196,
    "02_theseedisplanted": "theseedisplanted",
    "03_matrixsumlist": msl_str,
    "04_yellowblueprimes": "479484",
    "05_fase1_flower": "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "06_fase2_causality": "causality",
    "07_fase3_ans227": f3_str,
    "08_fase32_jacque": pw_p32.decode("ascii"),
    "09_m91_plain": M91_str,
    "10_vigenere_vic": "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "11_vigenere_vic14": "FUBCDORA.LETHI",
    "12_payload_91": payload_91,
    "13_tail_64": tail_64,
    "14_s0_youwon_desk": s0,
    "15_ciaobellao": "ciaobellao",
    "16_dbbi": dbbi_str,
    "17_abba1": abba1_str,
    "18_faed": faed_str,
    "19_agda": agda_str,
    "20_cfob": cfob_str,
    "21_abba2": "abbaabababbabbbaabbbabaaabbaabababbbaaba",
    "22_hint_29": "ourfirsthintisyourlastcommand",
    "23_shabef": "shabef",
    "24_shabefanstoo": "shabefanstoo",
    "25_h1_b64": chunks[3][35:],
    "26_h2_b64": chunks[4][40:104],
    "27_sopa_1075": sopa_raw
}

lines_lienzo_txt = []
lines_lienzo_txt.append("=" * 100)
lines_lienzo_txt.append("EL GRAN LIENZO VISUAL ASCII 2D DEL RETO GSMG 5 BTC ('TODO ES TODO @MAPA_GSMG.html')")
lines_lienzo_txt.append("Directiva del Usuario: Poner todas las piezas en ASCII 2D, mover e intercambiar filas")
lines_lienzo_txt.append("=" * 100 + "\n")

# -----------------------------------------------------------------------------
# LIENZO 1: Parrilla Ancho Génesis 14 ("as wide as the first one seen")
# -----------------------------------------------------------------------------
lines_lienzo_txt.append("-" * 100)
lines_lienzo_txt.append("LIENZO 1: PARRILLA DE ANCHO GÉNESIS 14 ('as wide as the first one seen')")
lines_lienzo_txt.append("-" * 100)

grid14_all_rows = []
for name, data_str in componentes_catalogo.items():
    if name == "27_sopa_1075":
        continue  # Se incluye al final como bloque gigante
    num_rows = (len(data_str) + 13) // 14
    lines_lienzo_txt.append(f"\n[Componente: {name} (len={len(data_str)}, {num_rows} filas de 14)]")
    for r in range(num_rows):
        chunk_14 = data_str[r * 14 : (r + 1) * 14]
        padded_chunk = chunk_14.ljust(14, '.')
        row_str = f"  Fila {len(grid14_all_rows):03d} | {name[:18]:<18} | {padded_chunk} |"
        grid14_all_rows.append(padded_chunk)
        lines_lienzo_txt.append(row_str)

# -----------------------------------------------------------------------------
# LIENZO 2: El Tablero de 1 Fila por Componente ("1 en cada fila todo junto")
# -----------------------------------------------------------------------------
lines_lienzo_txt.append("\n\n" + "-" * 100)
lines_lienzo_txt.append("LIENZO 2: EL TABLERO GLOBAL (1 EN CADA FILA TODO JUNTO)")
lines_lienzo_txt.append("-" * 100)

for idx, (name, data_str) in enumerate(componentes_catalogo.items()):
    preview_len = min(64, len(data_str))
    preview_s = data_str[:preview_len]
    tag_end = f"... (len={len(data_str)})" if len(data_str) > 64 else ""
    row_render = f"  Fila {idx:02d} | {name:<22} | {preview_s} {tag_end}"
    lines_lienzo_txt.append(row_render)

# -----------------------------------------------------------------------------
# LIENZO 3: Mosaicos Bidimensionales con Filtros de Densidad y Símbolos (Estilo jahm1997)
# -----------------------------------------------------------------------------
lines_lienzo_txt.append("\n\n" + "-" * 100)
lines_lienzo_txt.append("LIENZO 3: MOSAICOS BIDIMENSIONALES CON FILTROS DE DENSIDAD HALFTONE Y YIN-YANG")
lines_lienzo_txt.append("-" * 100)

# Filtro 1: Tablero Génesis 14x14 Halftone
lines_lienzo_txt.append("\n--- TABLERO GÉNESIS 14x14 EN SOMBREADO HALFTONE (Negro='█', Blanco='.', Azul='#', Amarillo='*', F='@') ---")
halftone_map_genesis = {'K': '█', 'W': '.', 'B': '#', 'Y': '*', 'F': '@'}
for r, row in enumerate(genesis_rows):
    ht_row = "".join(halftone_map_genesis.get(c, c) for c in row)
    lines_lienzo_txt.append(f"  Fila {r:02d}: {row}   |   {ht_row}")

# Filtro 2: tail_64 (8x8) Halftone y Traza Romana
lines_lienzo_txt.append("\n--- tail_64 (8x8) EN SOMBREADO HALFTONE (Romano='█', Cero='0', Letra='.') ---")
mat8_t64 = [tail_64[i * 8 : (i + 1) * 8] for i in range(8)]
for r, row in enumerate(mat8_t64):
    ht_row = "".join("█" if c in romans_u else ("0" if c == "A" else ".") for c in row)
    lines_lienzo_txt.append(f"  Fila {r:02d}: {' '.join(row)}   |   {' '.join(ht_row)}")

# Filtro 3: Inversión Horizontal [::-1] de las 8 filas de tail_64
lines_lienzo_txt.append("\n--- tail_64 (8x8) INVERTIDO DE ATRÁS HACIA DELANTE [::-1] ---")
mat8_t64_rev = [tail_64[::-1][i * 8 : (i + 1) * 8] for i in range(8)]
for r, row in enumerate(mat8_t64_rev):
    ht_row = "".join("█" if c in romans_u else ("0" if c == "A" else ".") for c in row)
    lines_lienzo_txt.append(f"  Fila {r:02d}: {' '.join(row)}   |   {' '.join(ht_row)}")

# Filtro 4: Reordenamiento Vertical de Filas según Permutación Canónica sigma in S_8
sigma = [3, 4, 6, 0, 7, 1, 2, 5]
lines_lienzo_txt.append("\n--- tail_64 REORDENADO VERTICALMENTE POR PERMUTACIÓN sigma = [3, 4, 6, 0, 7, 1, 2, 5] ---")
for idx, r in enumerate(sigma):
    orig_row = mat8_t64[r]
    ht_row = "".join("█" if c in romans_u else ("0" if c == "A" else ".") for c in orig_row)
    lines_lienzo_txt.append(f"  Pos {idx:02d} (Orig {r:02d}): {' '.join(orig_row)}   |   {' '.join(ht_row)}")

# Guardar en archivo lienzo_visual_gsmg_completo.txt
lienzo_file_path = BASE_DIR / "lienzo_visual_gsmg_completo.txt"
with open(lienzo_file_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines_lienzo_txt))

print(f"  [LIENZO CREADO] Archivo completo guardado en: {lienzo_file_path} ({len(lines_lienzo_txt)} líneas)")

# Emitir fragmentos clave en consola
print("\n--- MUESTRA DEL LIENZO 3: TABLERO GÉNESIS 14x14 EN SOMBREADO HALFTONE ---")
for r, row in enumerate(genesis_rows[:7]):
    ht_row = "".join(halftone_map_genesis.get(c, c) for c in row)
    print(f"  Fila {r:02d}: {row}   |   {ht_row}")
print("  ... (filas 07..13 completas guardadas en el lienzo)")

print("\n--- MUESTRA DEL LIENZO 3: tail_64 (8x8) REORDENADO POR sigma ---")
for idx, r in enumerate(sigma):
    orig_row = mat8_t64[r]
    ht_row = "".join("█" if c in romans_u else ("0" if c == "A" else ".") for c in orig_row)
    print(f"  Pos {idx:02d} (Orig {r:02d}): {' '.join(orig_row)}   |   {' '.join(ht_row)}")

# =============================================================================
# 3. GENERACIÓN DE CANDIDATOS QUIRÚRGICOS DIRECTOS ([600, 1500])
# =============================================================================
candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c = c.encode("utf-8")
    if len(c) in (32, 64) or (16 <= len(c) <= 96):
        candidatos_raw.add(bytes(c))

def agregar_par_sha(c):
    if isinstance(c, str):
        cb = c.encode("utf-8")
    else:
        cb = bytes(c)
    agregar_cand(cb)
    h_hex = hashlib.sha256(cb).hexdigest().encode("ascii")
    agregar_cand(h_hex)
    h_dig = hashlib.sha256(cb).digest()
    agregar_cand(h_dig)

print("\n" + "=" * 85)
print("3. GENERACIÓN DE CANDIDATOS DIRECTOS (FAMILIAS 1, 2, 3)")
print("=" * 85)

# -----------------------------------------------------------------------------
# FAMILIA 1: Lecturas Verticales de Columnas del Gran Lienzo Ancho 14
# -----------------------------------------------------------------------------
count_f1_start = len(candidatos_raw)

blocks_14 = [
    ('dbbi', dbbi_str, 91),
    ('s0', s0, 91),
    ('payload', payload_91, 91),
    ('grid1', dbbi_str + agda_str + cfob_str[:14] + cfob_str[15:29], 182),
    ('faed', faed_str[:560], 560),
    ('abba1', abba1_str[:98], 98),
    ('genesis', genesis_196, 196)
]

for name, blk, length in blocks_14:
    nrows = length // 14
    cols = [''.join(blk[r * 14 + c] for r in range(nrows)) for c in range(14)]
    cols_concat = ''.join(cols)
    agregar_par_sha(cols_concat[:32])
    agregar_par_sha(cols_concat[:64])
    agregar_par_sha(cols_concat[-32:])
    agregar_par_sha(cols_concat[-64:])
    cols_rev = ''.join(cols[::-1])
    agregar_par_sha(cols_rev[:32])
    agregar_par_sha(cols_rev[:64])
    for c in cols:
        if len(c) >= 32:
            agregar_par_sha(c[:32])
        else:
            agregar_par_sha((c * (32 // len(c) + 1))[:32])

# Diagonales de Génesis 14x14
diag_gen = ''.join(genesis_rows[i][i] for i in range(14))
antidiag_gen = ''.join(genesis_rows[i][13 - i] for i in range(14))
agregar_par_sha((diag_gen * 3)[:32])
agregar_par_sha((antidiag_gen * 3)[:32])
agregar_par_sha((diag_gen + antidiag_gen) * 2)

print(f"  [FAMILIA 1] Lecturas de Columnas y Diagonales Ancho 14 -> {len(candidatos_raw) - count_f1_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Mover e Intercambiar Filas (Idea de jahm1997)
# -----------------------------------------------------------------------------
count_f2_start = len(candidatos_raw)

sigma_inv = [3, 5, 6, 0, 1, 7, 2, 4]
sigma_rev = list(reversed(sigma))

for p, pname in [(sigma, 'sigma'), (sigma_inv, 'sigma_inv'), (sigma_rev, 'sigma_rev')]:
    reord = ''.join(mat8_t64[r] for r in p)
    agregar_par_sha(reord)
    agregar_par_sha(reord.lower())
    agregar_par_sha(reord[::-1])
    agregar_par_sha(reord[:32])
    agregar_par_sha(reord[32:64])
    agregar_par_sha(reord[:32].lower())
    agregar_par_sha(reord[32:64].lower())
    cols_reord = [''.join(mat8_t64[r][c] for r in p) for c in range(8)]
    cols_reord_s = ''.join(cols_reord)
    agregar_par_sha(cols_reord_s)
    agregar_par_sha(cols_reord_s.lower())
    agregar_par_sha(cols_reord_s[:32])
    agregar_par_sha(cols_reord_s[32:64])

# Serpentina Boustrophedon en ancho 14 (filas pares normal, impares reversas):
for name, blk, length in blocks_14[:4]:
    nrows = length // 14
    boustro = ''.join(blk[r * 14 : (r + 1) * 14][::-1] if r % 2 == 1 else blk[r * 14 : (r + 1) * 14] for r in range(nrows))
    agregar_par_sha(boustro[:32])
    agregar_par_sha(boustro[:64])
    agregar_par_sha(boustro[-32:])
    agregar_par_sha(boustro[-64:])

# Intercambios 2 a 2 de filas adyacentes de tail_64 (0<->1, 2<->3, 4<->5, 6<->7):
t64_swap_pairs = ''.join(mat8_t64[r ^ 1] for r in range(8))
agregar_par_sha(t64_swap_pairs)
agregar_par_sha(t64_swap_pairs.lower())
agregar_par_sha(t64_swap_pairs[:32])
agregar_par_sha(t64_swap_pairs[32:64])

# Intercambio de mitades (filas 0..3 <-> 4..7):
t64_swap_halves = ''.join(mat8_t64[4:] + mat8_t64[:4])
agregar_par_sha(t64_swap_halves)
agregar_par_sha(t64_swap_halves.lower())
agregar_par_sha(t64_swap_halves[:32])
agregar_par_sha(t64_swap_halves[32:64])

print(f"  [FAMILIA 2] Mover e Intercambiar Filas (sigma, Boustrophedon, Swaps) -> {len(candidatos_raw) - count_f2_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Filtros de Densidad Halftone y Modulaciones VIC 14
# -----------------------------------------------------------------------------
count_f3_start = len(candidatos_raw)

vic_14 = "FUBCDORA.LETHI"
vic_14_bytes = vic_14.encode("ascii")

# Modulación XOR con vic_14 sobre bloques de ancho 14
for name, blk, length in [('dbbi', dbbi_str, 91), ('payload', payload_91, 91), ('s0', s0, 91)]:
    nrows = length // 14
    xor_vic = bytes(ord(blk[i]) ^ vic_14_bytes[i % 14] for i in range(nrows * 14))
    agregar_par_sha(xor_vic[:32])
    agregar_par_sha(xor_vic[:64])
    agregar_par_sha(xor_vic[-32:])
    agregar_par_sha(xor_vic[-64:])
    agregar_par_sha(xor_vic.hex()[:32])
    agregar_par_sha(xor_vic.hex()[:64])

ht_mask_t64 = bytes(1 if c in romans_u else 0 for c in tail_64)
sel_ht_1 = ''.join(tail_64[i] for i in range(64) if ht_mask_t64[i] == 1)
sel_ht_0 = ''.join(tail_64[i] for i in range(64) if ht_mask_t64[i] == 0)
agregar_par_sha(sel_ht_1 * 2)
agregar_par_sha(sel_ht_0)
agregar_par_sha(sel_ht_0.lower())

# Primos de dbbi y no-primos:
primes_91 = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}
dbbi_primes = ''.join(dbbi_str[i - 1] for i in sorted(primes_91))
agregar_par_sha(dbbi_primes + 'DESK' + 'DESK')
agregar_par_sha(dbbi_primes.upper() + 'DESK' + 'DESK')
dbbi_nonprimes = ''.join(dbbi_str[i - 1] for i in range(1, 92) if i not in primes_91)
agregar_par_sha(dbbi_nonprimes[:32])
agregar_par_sha(dbbi_nonprimes[:64])
agregar_par_sha(dbbi_nonprimes[-32:])
agregar_par_sha(dbbi_nonprimes[-64:])

# Cadenas transversales del Gran Stack
grand_stack = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    M91_str,
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    tail_64,
    dbbi_str,
    agda_str,
    cfob_str,
    "ourfirsthintisyourlastcommand",
    "shabefanstoo"
]
for item in grand_stack:
    if len(item) >= 32:
        agregar_par_sha(item[:32])
        agregar_par_sha(item[:64])
        agregar_par_sha(item[-32:])
        agregar_par_sha(item[-64:])
        agregar_par_sha(item[:32].lower())
        agregar_par_sha(item[:64].lower())

print(f"  [FAMILIA 3] Filtros Halftone, Primos y Cadenas del Gran Stack -> {len(candidatos_raw) - count_f3_start} candidatos")

total_cands = len(candidatos_raw)
print(f"\nTOTAL CANDIDATOS GENERADOS: {total_cands}")
assert 600 <= total_cands <= 1500, f"Error: Total candidatos {total_cands} fuera de rango [600, 1500]"
print(f"  [COMPLIANCE] Total candidatos en rango válido: {total_cands} in [600, 1500]")

# =============================================================================
# 4. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y SECP256K1
# =============================================================================
print("\n" + "=" * 85)
print("4. EVALUACIÓN CONTRA CANDADOS AUTÉNTICOS (OpenSSL EVP AES-256-CBC) Y SECP256K1")
print("=" * 85)

candados_eval = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

metodos_md = ["sha256", "sha1", "md5", "ripemd160"]

stats_eval = {
    "total_candidatos": total_cands,
    "total_openssl_ops": 0,
    "total_secp256k1_checks": 0,
    "hits_openssl": [],
    "hits_secp256k1": [],
    "max_racha_global": 0,
    "top_rachas": []
}

cands_sorted = sorted(list(candidatos_raw), key=lambda x: (len(x), x))

for c_bytes in cands_sorted:
    # 4.1 Evaluación OpenSSL EVP AES-256-CBC
    for c_name, ct_bytes in candados_eval.items():
        for md_name in metodos_md:
            stats_eval["total_openssl_ops"] += 1
            res = evaluar_candidato_aes(ct_bytes, c_bytes, md=md_name)
            if res is not None:
                if res["racha"] > stats_eval["max_racha_global"]:
                    stats_eval["max_racha_global"] = res["racha"]
                if res["racha"] >= 16 or res["valid_pad"]:
                    hit_info = {
                        "candado": c_name,
                        "md": md_name,
                        "cand_len": len(c_bytes),
                        "cand_hex": c_bytes.hex() if len(c_bytes) <= 32 else c_bytes[:32].hex() + "...",
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"]
                    }
                    stats_eval["hits_openssl"].append(hit_info)
                    print(f"  [HIT OPENSSL] {c_name} | {md_name} | racha={res['racha']} | pad={res['valid_pad']}")

    # 4.2 Evaluación SECP256K1 Oracle (fragmentos de 32 bytes)
    if len(c_bytes) >= 32:
        for offset in range(0, len(c_bytes) - 31, 32):
            k32 = c_bytes[offset : offset + 32]
            stats_eval["total_secp256k1_checks"] += 1
            h160_c, h160_u = check_secp256k1_privkey(k32)
            if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
                hit_secp = {
                    "cand_hex": c_bytes.hex(),
                    "k32_hex": k32.hex(),
                    "match_half": (h160_c == HASH160_HALF or h160_u == HASH160_HALF),
                    "match_lucy": (h160_c == HASH160_LUCY or h160_u == HASH160_LUCY),
                    "h160_c": h160_c.hex() if h160_c else None,
                    "h160_u": h160_u.hex() if h160_u else None
                }
                stats_eval["hits_secp256k1"].append(hit_secp)
                print(f"  [HIT SECP256K1] PRIVKEY MATCH! k32={k32.hex()}")

t_eval = time.time() - t0
speed_ops = stats_eval["total_openssl_ops"] / t_eval if t_eval > 0 else 0

print(f"\nResumen de evaluación criptográfica:")
print(f"  - Candidatos únicos: {stats_eval['total_candidatos']}")
print(f"  - Operaciones OpenSSL EVP: {stats_eval['total_openssl_ops']}")
print(f"  - Chequeos SECP256K1: {stats_eval['total_secp256k1_checks']}")
print(f"  - Tiempo total: {t_eval:.2f} s ({speed_ops:.1f} ops/s)")
print(f"  - Max racha ASCII observada: {stats_eval['max_racha_global']}")
print(f"  - Hits OpenSSL: {len(stats_eval['hits_openssl'])}")
print(f"  - Hits SECP256K1: {len(stats_eval['hits_secp256k1'])}")

# =============================================================================
# 5. GUARDAR RESULTADOS EN JSON
# =============================================================================
out_json_path = BASE_DIR / "paso_5_08_results.json"
results_data = {
    "paso": "5.08",
    "demostracion": 124,
    "titulo": "El Gran Lienzo Visual ASCII 2D ('TODO ES TODO @MAPA_GSMG.html') y la Evaluación Criptográfica de Patrones Visuales",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(t_eval, 3),
    "compliance": {
        "control_1_p2_causality": True,
        "control_2_p32_jacquefresco": True,
        "control_3_genesis_14x14_msl": True,
        "control_4_sopa_1075_componentes": True,
        "control_5_reconstruccion_payload91_tail64_s0": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": stats_eval["total_candidatos"]
    },
    "archivos_visuales": {
        "lienzo_completo_txt": str(lienzo_file_path),
        "total_lineas_lienzo": len(lines_lienzo_txt),
        "total_componentes_catalogados": len(componentes_catalogo)
    },
    "estadisticas": stats_eval
}

with open(out_json_path, "w", encoding="utf-8") as f:
    json.dump(results_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {out_json_path}")
print("=" * 85)
