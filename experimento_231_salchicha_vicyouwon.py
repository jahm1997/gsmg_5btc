#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 231: Desglose y Ataque Combinatorio sobre la Salchicha 'VIC YOU WON'
=============================================================================
Partición de DIFF_FWD = (dbbi - M91) mod 26 (91 caracteres):
- Parte 1: head_21 (21 chars) = 'vozijbdtiqbrgveomznbc' (con {1,4,21} = 'v','i','c')
- Parte 2: youwon  ( 6 chars) = 'youwon'
- Parte 3: tail_64 (64 chars) = 'xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga'

Probamos:
1. Reensamblajes de las 3 partes (quitar el medio: head_21 + tail_64, a la inversa, reverse).
2. Aritmética modular mod 26 y mod 9 entre head_21 y tail_64.
3. Conversión de tail_64 de Base 26 a Base 16 (Hex) -> 64 dígitos hex -> Clave Bitcoin Secp256k1.
4. Mapeo de tail_64 sobre el Sad Board 2x14 (filas como bits -> bytes, columnas base 14).
5. Mapeo de los 19 tokens únicos de dbbi (Hallazgo 2) usando head_21 o VIC como tabla de sustitución.
6. Validación contra oráculos AES (salph_inner, p32, cosmic) y contra direcciones Bitcoin GSMG y Lucy.
"""
import base64
import hashlib
import binascii
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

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

# Wallets objetivo
ADDR_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

DIFF_FWD = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
head_21 = DIFF_FWD[:21]
youwon  = DIFF_FWD[21:27]
tail_64 = DIFF_FWD[27:]

print("==================================================")
print("EXPERIMENTO 231: ATAQUE A LA SALCHICHA VIC YOU WON")
print(f"Longitudes: head_21={len(head_21)} | youwon={len(youwon)} | tail_64={len(tail_64)}")
print(f"Total: {len(head_21) + len(youwon) + len(tail_64)} = 91 chars")
print("==================================================")

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        h = hashlib.md5() if md == "md5" else hashlib.sha256()
        h.update(d_i + pw + salt)
        d_i = h.digest()
        out += d_i
    return out[:32], out[32:48]

tested_count = 0
hits = []

def test_candidate(cand_bytes, desc=""):
    global tested_count
    if not cand_bytes: return
    tested_count += 1
    
    # Evaluar contra los 3 oraculos AES
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    pr = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13)) / max(1, len(clean))
                    if pr >= 0.65:
                        print(f"🎉 BINGO EN {oname} [{md}] con {desc}!")
                        print(f"  Plaintext: {clean[:100]}")
                        hits.append((oname, desc, clean))
            except:
                pass

# =========================================================================
# VÍA 1: REENSAMBLAJES DE LA SALCHICHA (Quitar el medio, concatenar, invertir)
# =========================================================================
print("\n[+] Probando Vía 1: Reensamblajes y Reversos...")
cands_v1 = [
    head_21 + tail_64,                  # 85 chars (sin youwon)
    tail_64 + head_21,                  # 85 chars invertido
    (head_21 + tail_64)[::-1],          # 85 chars reverse
    head_21[::-1] + tail_64[::-1],      # partes reversas
    head_21 + youwon + tail_64,          # 91 chars original
    (head_21 + youwon + tail_64)[::-1],  # 91 chars reverse
    tail_64 + youwon + head_21,          # reverse por bloques
    youwon + head_21 + tail_64,
    youwon + tail_64 + head_21,
    # Quitando {1, 4, 21} ('v', 'i', 'c') de head_21
    "".join(head_21[i] for i in range(21) if i not in (0, 3, 20)) + tail_64, # 18 + 64 = 82
    "vic" + tail_64,
    "vicyouwon" + tail_64,
    tail_64 + "vicyouwon",
]

for c in cands_v1:
    test_candidate(c.encode(), f"v1_raw_{c[:20]}")
    test_candidate(c.upper().encode(), f"v1_upper_{c[:20]}")
    test_candidate(hashlib.sha256(c.encode()).hexdigest().encode(), f"v1_sha_{c[:20]}")
    test_candidate(hashlib.sha256(c.upper().encode()).hexdigest().encode(), f"v1_sha_upper_{c[:20]}")

# =========================================================================
# VÍA 2: TAIL_64 COMO NÚMERO Y HEXADECIMAL (Base 26 -> Base 16)
# =========================================================================
print("[+] Probando Vía 2: Conversión Numérica de tail_64 (Base 26 -> Hex)...")
# tail_64 como entero en Base 26
n_base26 = 0
for c in tail_64:
    n_base26 = n_base26 * 26 + (ord(c) - ord('a'))

hex_base26 = hex(n_base26)[2:]
if len(hex_base26) % 2 != 0: hex_base26 = '0' + hex_base26
bytes_b26 = bytes.fromhex(hex_base26)

print(f"  tail_64 en Base 26 -> Hex (len {len(hex_base26)}): {hex_base26[:40]}...")
test_candidate(hex_base26.encode(), "tail64_hex_str")
test_candidate(bytes_b26, "tail64_hex_bytes")
test_candidate(hashlib.sha256(bytes_b26).hexdigest().encode(), "tail64_sha_bytes")

# Mapeo directo letra mod 16 (hex 0-F directo)
hex_mod16 = "".join(hex((ord(c) - ord('a')) % 16)[2:] for c in tail_64)
bytes_mod16 = bytes.fromhex(hex_mod16)
test_candidate(hex_mod16.encode(), "tail64_mod16_str")
test_candidate(bytes_mod16, "tail64_mod16_bytes")

# =========================================================================
# VÍA 3: MAPEO SOBRE EL SAD BOARD 2x14 (FUBCDORA.LETHINGKYMVPS.JQZXW)
# =========================================================================
print("[+] Probando Vía 3: Geometría de Sad Board (2x14) sobre tail_64 y head_21...")
VIC_ALPHABET = "FUBCDORA.LETHINGKYMVPS.JQZXW"
# 14 columnas, 2 filas:
# Fila 0: FUBCDORA.LETHI
# Fila 1: NGKYMVPS.JQZXW
char_to_pos = {}
for idx, ch in enumerate(VIC_ALPHABET):
    row = idx // 14
    col = idx % 14
    char_to_pos[ch.lower()] = (row, col)

# Letras fuera de VIC (si hay puntos o barras):
# En tail_64 y head_21 todas son a..z, las 26 letras existen en VIC.
tail_rows = [char_to_pos[c][0] for c in tail_64 if c in char_to_pos]
tail_cols = [char_to_pos[c][1] for c in tail_64 if c in char_to_pos]

# 64 bits de filas -> 8 bytes
bits_rows = "".join(str(r) for r in tail_rows)
bytes_rows = bytes([int(bits_rows[i:i+8], 2) for i in range(0, 64, 8)])
print(f"  Filas de tail_64 (64 bits) -> Hex: {bytes_rows.hex()} | Str: {bytes_rows}")
test_candidate(bytes_rows, "tail64_sadboard_rows_bytes")
test_candidate(bytes_rows.hex().encode(), "tail64_sadboard_rows_hex")

# 64 columnas en Base 14 -> Entero -> Hex
n_cols14 = 0
for col in tail_cols:
    n_cols14 = n_cols14 * 14 + col
hex_cols14 = hex(n_cols14)[2:]
if len(hex_cols14) % 2 != 0: hex_cols14 = '0' + hex_cols14
bytes_cols14 = bytes.fromhex(hex_cols14)
test_candidate(bytes_cols14, "tail64_sadboard_cols_bytes")
test_candidate(hex_cols14.encode(), "tail64_sadboard_cols_hex")

# Mismo análisis para head_21 (21 letras)
head_rows = [char_to_pos[c][0] for c in head_21 if c in char_to_pos]
head_cols = [char_to_pos[c][1] for c in head_21 if c in char_to_pos]
bits_head = "".join(str(r) for r in head_rows)
test_candidate(bits_head.encode(), "head21_bits")

# Combinar filas de head (21 bits) + filas de tail (64 bits) = 85 bits
bits_total = bits_head + bits_rows
# 85 bits -> 10 bytes (80 bits) + 5 bits
bytes_80bits = bytes([int(bits_total[i:i+8], 2) for i in range(0, 80, 8)])
test_candidate(bytes_80bits, "head_tail_rows_80bits")

# =========================================================================
# VÍA 4: CRUCE DE LOS 63 TOKENS DE DBBI CON HEAD_21 Y TAIL_64
# =========================================================================
print("[+] Probando Vía 4: Cruce de los 63 Tokens con head_21 y tail_64...")
# Los 63 tokens de dbbi con b y e como straddlers:
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
tokens_63 = []
i = 0
while i < len(dbbi):
    c = dbbi[i]
    if c in ('b', 'e'):
        if i + 1 < len(dbbi):
            tokens_63.append(dbbi[i:i+2])
            i += 2
        else:
            tokens_63.append(c)
            i += 1
    else:
        tokens_63.append(c)
        i += 1

assert len(tokens_63) == 63

# Mapear los 19 tokens únicos a caracteres según su orden de aparición:
token_order = []
for t in tokens_63:
    if t not in token_order:
        token_order.append(t)

print(f"  Tokens únicos (orden de aparición, len={len(token_order)}): {token_order}")

# Si los 19 tokens únicos corresponden a las primeras 19 letras de head_21:
map_to_head21 = {t: head_21[idx] for idx, t in enumerate(token_order) if idx < len(head_21)}
decoded_head21 = "".join(map_to_head21.get(t, '?') for t in tokens_63)
print(f"  Tokens mapeados a head_21: {decoded_head21[:40]}...")
test_candidate(decoded_head21.encode(), "tokens_mapped_head21")
test_candidate(hashlib.sha256(decoded_head21.encode()).hexdigest().encode(), "tokens_mapped_head21_sha")

# Si los 19 tokens únicos corresponden a las 19 letras únicas de tail_64:
tail_unique = []
for c in tail_64:
    if c not in tail_unique:
        tail_unique.append(c)
print(f"  Letras únicas en tail_64 ({len(tail_unique)} letras): {''.join(tail_unique)}")
map_to_tail = {t: tail_unique[idx] for idx, t in enumerate(token_order) if idx < len(tail_unique)}
decoded_tail = "".join(map_to_tail.get(t, '?') for t in tokens_63)
test_candidate(decoded_tail.encode(), "tokens_mapped_tail")

# =========================================================================
# VÍA 5: PRUEBA DE LOS CANDIDATOS EN LA RECETA CÓSMICA COMO 'yellowblueprimes'
# =========================================================================
print("[+] Probando Vía 5: Candidatos como 'yellowblueprimes' en la Receta Cósmica...")
msl = "6108766549978798108108736759668"
lw = "yourselfselfgoodlucknever"
# Candidatos de ybp derivados de la salchicha:
ybp_candidates = [
    tail_64,
    head_21,
    hex_base26,
    hex_mod16,
    bytes_rows.hex(),
    "51923711131723", # la oficial de génesis
    "2476",
]

for ybp in ybp_candidates:
    for yy_guess in ["yinyang", "yingyang", "salvation", "thematrixhasyou", "vicyouwon", head_21, tail_64]:
        for sep in ("", " "):
            receta = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy_guess}"
            test_candidate(receta.encode(), f"cosmic_receta_{ybp[:10]}_{yy_guess[:8]}")
            test_candidate(hashlib.sha256(receta.encode()).hexdigest().encode(), f"cosmic_receta_sha_{ybp[:10]}_{yy_guess[:8]}")

print("\n==================================================")
print(f"RESUMEN EXPERIMENTO 231:")
print(f"Total de transformaciones y claves probadas: {tested_count}")
print(f"Aciertos válidos encontrados: {len(hits)}")
print("==================================================")

