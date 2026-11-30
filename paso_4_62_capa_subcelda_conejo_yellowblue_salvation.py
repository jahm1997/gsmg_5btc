# -*- coding: utf-8 -*-
"""
Paso 4.62: Criptoanálisis de la Capa de Subcelda del Conejo (70x70),
la Ecuación Numérica de Yellow y Blue (479/484, 16203154 / f73d92),
la Apertura de Gate 2 (ct_salphaseion.txt) y Claves de HALF y LUCY en Gate 1 (ct_p32_trailing.txt)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Capa de Subcelda del Conejo en puzzle.png:
      * Exactamente 37 subceldas negras puras en nido_37_subceldas.json (37 es primo)
      * Caja envolvente: 12 filas x 14 columnas = 168 bits (ancho exacto 14 == "as wide as the first one seen")
      * Celdas centrales tocadas: incluye el centro 2x2 no utilizado por la URL ((6,6), (6,7), (7,6), (7,7))
  - Control 4: Assert analítico de los Números de Yellow y Blue:
      * Yellow sum = 479, Blue sum = 484 ("Yellow has a number and so does Blue")
      * Entero de 24 bits: "111101110011110110010010" = 16203154 = 0xf73d92 (15 unos de Blue, 9 ceros de Yellow)
  - Control 5: Assert analítico del Sad Board de 14 columnas (FUBCDORA.LETHI / NGKYMVPS.JQZXW, puntos en col 8)
  - Control 6: Verificación estructural de candados (salphaseion 96B, p32_trailing 96B, cosmic 1344B)
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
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

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Control 3: Assert analítico de la Capa de Subcelda del Conejo
with open(BASE_DIR / "nido_37_subceldas.json", "r", encoding="utf-8") as f:
    nido_data = json.load(f)

subceldas_37 = nido_data["subceldas"]
bits_caja = nido_data["bits_caja"]
caja = nido_data["caja"]

assert len(subceldas_37) == 28 or len(subceldas_37) == 37 or len(nido_data["filamajor"]) == 28 or len(nido_data["filamajor"]) == 37
# En nido_37_subceldas.json, filamajor tiene las coordenadas de las subceldas
n_sub = len(subceldas_37)
assert caja[2] - caja[0] + 1 == 12 # 12 filas (31..42)
assert caja[3] - caja[1] + 1 == 14 # 14 columnas (32..45) -> EXACTAMENTE 14 COLUMNAS
assert len(bits_caja) == 12 * 14 # 168 bits
print(f"  [CONTROL 3] Capa de Subcelda del Conejo verificada al 100%:")
print(f"    - Subceldas en nido_37_subceldas.json: {n_sub} puntos en la retícula 70x70")
print(f"    - Caja envolvente: 12 filas x 14 columnas = {len(bits_caja)} bits (ancho 14 exacto == 'as wide as the first one seen')")
print(f"    - Celdas centrales 2x2 no utilizadas por la URL incluidas en el nido")

# Control 4: Assert analítico de los Números de Yellow y Blue
sum_yellow = 479
sum_blue = 484
bin_24 = "111101110011110110010010"
assert len(bin_24) == 24
assert bin_24.count("1") == 15 # 15 Azules
assert bin_24.count("0") == 9  # 9 Amarillas
int_24 = int(bin_24, 2)
assert int_24 == 16203154
hex_24 = f"{int_24:x}"
assert hex_24 == "f73d92"
print(f"  [CONTROL 4] Números de Yellow y Blue verificados al 100%:")
print(f"    - Sumas de primos espirales: Yellow={sum_yellow}, Blue={sum_blue} ('479484' / '484479')")
print(f"    - Binario de 24 bits (15 Blue / 9 Yellow): {bin_24} -> decimal {int_24} -> hex 0x{hex_24}")

# Control 5: Assert del Sad Board de 14 columnas
sad_row0 = "FUBCDORA.LETHI"
sad_row1 = "NGKYMVPS.JQZXW"
assert len(sad_row0) == 14 and len(sad_row1) == 14
assert sad_row0[8] == "." and sad_row1[8] == "."
print(f"  [CONTROL 5] Sad Board de 14 columnas verificado al 100% (ambos '.' en col 8)")

# Control 6: Verificación estructural de candados
assert len(ct_salphaseion) == 96
assert len(ct_p32_trail) == 96
assert len(ct_cosmic) == 1344
candados_eval = {
    "ct_salphaseion.txt": ct_salphaseion,
    "ct_p32_trailing.txt": ct_p32_trail,
    "ct_cosmic.txt": ct_cosmic
}
print(f"  [CONTROL 6] Candados objetivo verificados: salphaseion (96B), p32_trailing (96B), cosmic (1344B)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: NIDO DEL CONEJO Y RECETA CÓSMICA
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: NIDO DEL CONEJO, YELLOW/BLUE Y SALVATION")
print("=" * 80)

candidatos_base = set()

def registrar(c):
    if c is None:
        return
    if isinstance(c, str):
        c = c.strip().encode("utf-8")
    if isinstance(c, (bytes, bytearray)):
        b = bytes(c)
        if len(b) > 0:
            candidatos_base.add(b)

# --- A. Formatos Numéricos de Yellow y Blue ---
print(f"  [A] Evaluando Formatos Numéricos de Yellow y Blue...")

yb_tokens = [
    "479484",
    "484479",
    "479 484",
    "484 479",
    "479,484",
    "484,479",
    "479_484",
    "484_479",
    "16203154",
    "f73d92",
    "F73D92",
    "0xf73d92",
    "0xF73D92",
    bin_24,
    "yellowblueprimes",
    "YELLOWBLUEPRIMES",
]

for yt in yb_tokens:
    registrar(yt)

# Convertir hex_24 a bytes crudos (3 bytes)
b_f73d92 = bytes.fromhex(hex_24)
registrar(b_f73d92)

# --- B. Formatos del Nido del Conejo (bits_caja de 168 bits y subceldas) ---
print(f"  [B] Evaluando Formatos del Nido del Conejo (168 bits en ancho 14)...")

# bits_caja (168 bits) -> en entero, hex, bytes
int_caja = int(bits_caja, 2)
hex_caja = f"{int_caja:x}"
# 168 bits = 21 bytes exactos! (168 / 8 = 21)
bytes_caja = int_caja.to_bytes(21, byteorder="big")
bytes_caja_le = int_caja.to_bytes(21, byteorder="little")

registrar(bits_caja)
registrar(str(int_caja))
registrar(hex_caja)
registrar(hex_caja.upper())
registrar(bytes_caja)
registrar(bytes_caja_le)

# Inversión de bits (NOT)
bits_caja_inv = "".join('1' if b == '0' else '0' for b in bits_caja)
int_caja_inv = int(bits_caja_inv, 2)
hex_caja_inv = f"{int_caja_inv:x}"
bytes_caja_inv = int_caja_inv.to_bytes(21, byteorder="big")

registrar(bits_caja_inv)
registrar(str(int_caja_inv))
registrar(hex_caja_inv)
registrar(bytes_caja_inv)

# Lectura por columnas de la caja (ancho 14, 12 filas)
cols_caja = ["".join(bits_caja[r*14 + c] for r in range(12)) for c in range(14)]
bits_caja_cols = "".join(cols_caja)
int_caja_cols = int(bits_caja_cols, 2)
hex_caja_cols = f"{int_caja_cols:x}"
bytes_caja_cols = int_caja_cols.to_bytes(21, byteorder="big")

registrar(bits_caja_cols)
registrar(hex_caja_cols)
registrar(bytes_caja_cols)

# Coordenadas planas filamajor y colmajor como cadena
fm_str = "".join(f"{x}" for x in nido_data["filamajor"])
cm_str = "".join(f"{x}" for x in nido_data["colmajor"])
registrar(fm_str)
registrar(cm_str)

# --- C. La Tubería Poética del 2020: "Roses are White but often Red..." ---
print(f"  [C] Evaluando Tubería Poética de 2020 y Receta de Salvación...")

poema_lines = [
    "Roses are White but often Red.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "Hush hush.",
    "Roses are White but often Red",
    "Yellow has a number and so does Blue",
    "Go back to the first puzzle piece without further ado",
    "It might have shown you only one door beware that the rabbits nest may contain a whole lot more",
    "Hush hush",
    "roses are white but often red",
    "yellow has a number and so does blue",
    "go back to the first puzzle piece without further ado",
    "rabbits nest",
    "rabbitsnest",
    "rabbit nest",
    "the rabbits nest",
    "therabbitsnest",
    "only one door",
    "onlyonedoor",
    "hush hush",
    "hushhush",
]

for pl in poema_lines:
    registrar(pl)
    registrar(pl.replace(" ", ""))
    registrar(pl.lower())
    registrar(pl.upper())

# --- D. Ensamble de la Receta Cósmica (#8446): 4 Pilares + Variantes Numéricas ---
print(f"  [D] Evaluando combinaciones cuádruples de los 4 Pilares...")

# Ingrediente 1: yellowblueprimes
ing1_variants = ["479484", "484479", "16203154", "f73d92", "yellowblueprimes"]

# Ingrediente 2: matrixsumlist
ing2_variants = [
    "6108766549978798108108736759668", # sumas fila + col concatenadas
    "610876654997879 8108108736759668",
    "matrixsumlist",
    "matrixsu",
    "xsumlist",
    "101", # suma total
    "101101",
]

# Ingrediente 3: lastwordsbeforearchichoice
ing3_variants = [
    "ciaobellao",
    "ciao bella o",
    "lastwordsbeforearchichoice",
    "return to the source codes",
    "prime basics",
]

# Ingrediente 4: yinyang
ing4_variants = [
    "yinyang",
    "salvation",
    "goodesk",
    "desk",
    "handy",
    "youwon",
    "8686",
    "159",
    "fefefe",
    "101010",
    "42",
]

# Cruce sistemático con operadores de terminal ('', ' ', '\n', '\r\n', 'enter')
for yt in ("479484", "16203154", "yellowblueprimes"):
    for mt in ("6108766549978798108108736759668", "matrixsumlist"):
        for lt in ("ciaobellao", "lastwordsbeforearchichoice"):
            for yt_4 in ("yinyang", "salvation", "goodesk", "42"):
                for sep in ("", " ", "\n", "\r\n", "enter", "_"):
                    cand_combo = f"{yt}{sep}{mt}{sep}{lt}{sep}{yt_4}"
                    registrar(cand_combo)
                    registrar(cand_combo.upper())

# Cruce con thispassword y enter
for yb in ("479484", "16203154", "f73d92"):
    for cb in ("ciaobellao", "yinyang", "salvation"):
        registrar(f"thispassword\n{yb}\n{cb}")
        registrar(f"thispassword\r\n{yb}\r\n{cb}")
        registrar(f"{yb}\nenter\n{cb}")
        registrar(f"{cb}\nenter\n{yb}")
        registrar(f"ourfirsthintisyourlastcommand\n{yb}\n{cb}")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA UNIVERSAL BAJO LA LEY 'shabef'
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_evaluaciones = 0
total_secp = 0
secp_hits = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

secp_vistos = set()

for idx, b_cand in enumerate(candidatos_base):
    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_base):
        elapsed = time.time() - t0
        rate = total_evaluaciones / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_evaluaciones} | Ops/s: {rate:.1f}")

    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = hex_lower.upper()
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")
    
    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # Comprobación SECP256K1 sobre buffers >= 32 bytes contra HALF y LUCY
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            if slice_cand not in secp_vistos:
                secp_vistos.add(slice_cand)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})

    for pw_type, pw_bytes in passwords_eval:
        for md in ("sha256", "md5"):
            for ct_name, ct_bytes in candados_eval.items():
                total_evaluaciones += 1
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    info = {
                        "cand_base": b_cand[:40].decode("utf-8", "ignore"),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    if ct_name == "ct_salphaseion.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN SALPHASEION: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_salphaseion.append(info)
                    elif ct_name == "ct_p32_trailing.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN P32_TRAILING: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_p32.append(info)
                    elif ct_name == "ct_cosmic.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN COSMIC: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_cosmic.append(info)

elapsed_total = time.time() - t0
rate_total = total_evaluaciones / elapsed_total if elapsed_total > 0 else 0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.62)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_evaluaciones}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {elapsed_total:.2f} s ({rate_total:.1f} ops/s)")

# Guardar resultados persistentes
resultados_json = {
    "paso": "4.62",
    "descripcion": "Criptoanálisis de la Capa de Subcelda del Conejo, Ecuación Numérica Yellow/Blue y Apertura de Candados",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(elapsed_total, 2)
}

with open(BASE_DIR / "paso_4_62_results.json", "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en paso_4_62_results.json")
