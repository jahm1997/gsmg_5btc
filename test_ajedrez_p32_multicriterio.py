import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("ANALISIS GEOMETRICO DEL TABLERO DE AJEDREZ 14-WIDE Y ORACULO DE 64 BYTES")
print("=" * 80)

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. Cargar ct_p32_trailing
with open(os.path.join(base_dir, "ct_p32_trailing.txt"), "rb") as f:
    raw = f.read().strip()
blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]
print(f"ct_p32_trailing cargado: salt={salt.hex()}, ct_len={len(ct)} bytes")

# Orden SECP256K1
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Target Wallets
TARGET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
HASH160_HALF = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
HASH160_LUCY = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

# Oraculo riguroso multricriterio
def test_candidate(pwd):
    pwd_bytes = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    for hname in ['sha256', 'md5', 'sha1', 'sha512']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                
                # CRITERIO A: DOS CLAVES PRIVADAS SECP256K1 CRUDAS (64 BYTES EXACTOS)
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("CRITERIO_A_DOS_CLAVES_CRUDAS", hname, pt_clean)
                
                # CRITERIO B: TEXTO PLANO ASCII LEGIBLE (>= 80%)
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.80:
                    return ("CRITERIO_B_TEXTO_ASCII", hname, pt_clean)
                    
                # CRITERIO C: CLAVE WIF O HEXADECIMAL
                if len(pt_clean) in (64, 51, 52):
                    try:
                        s_txt = pt_clean.decode('ascii')
                        if all(c in '0123456789abcdefABCDEF' for c in s_txt) or s_txt.startswith(('5', 'K', 'L')):
                            return ("CRITERIO_C_HEX_O_WIF", hname, pt_clean)
                    except:
                        pass
        except Exception:
            pass
    return None

# Cargar Tablero Genesis 14x14
with open(os.path.join(base_dir, 'tablero_genesis_14x14.json'), 'r') as f:
    grid = json.load(f)

# Analisis del Verso de Ajedrez:
# "Raising the stakes without extra chances of winning.
#  A fubcd-king & oracle-queen, thingky mvps,
#  on a sad board but as wide as the first one seen."

# 1. Coordenadas de las piezas en el tablero de 14 columnas:
# Letras de columnas: a, b, c, d, e, f, g, h, i, j, k, l, m, n (14 columnas)
# Filas: 1..8 (ajedrez estandar en filas) o 1..14 (tablero cuadrado 14x14)
# En el verso:
# fubcd: letras f, u, b, c, d
# oracle: letras o, r, a, c, l, e
# thingky: letras t, h, i, n, g, k, y
# mvps: letras m, v, p, s

# Probar candidatos de coordenadas, notacion FEN, y combinaciones geometricas:
candidatos_ajedrez = set()

# Coordenadas individuales para King y Queen
cols_14 = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n']
rows_14 = [str(i) for i in range(1, 15)]

# Posiciones notables del rey y la reina segun el texto:
# fubcd-king -> rey en f, u, b, c, o d
# oracle-queen -> reina en o, r, a, c, l, e (dentro de a..n: a, c, e, l)
cols_king = ['f', 'b', 'c', 'd'] # u esta fuera de 14 (a..n es 0..13)
cols_queen = ['a', 'c', 'e', 'l'] # o, r estan fuera de 14

for ck in cols_king:
    for cq in cols_queen:
        for rk in ['1', '8', '14']:
            for rq in ['1', '8', '14']:
                pos_k = f"K{ck}{rk}"
                pos_q = f"Q{cq}{rq}"
                candidatos_ajedrez.add(f"{pos_k}{pos_q}")
                candidatos_ajedrez.add(f"{pos_k} {pos_q}")
                candidatos_ajedrez.add(f"{pos_k},{pos_q}")
                candidatos_ajedrez.add(f"{ck}{rk}{cq}{rq}")
                candidatos_ajedrez.add(f"{ck}{rk} {cq}{rq}")

# Posicion estrategica: "beautiful strategic position"
candidatos_ajedrez.add("strategicposition")
candidatos_ajedrez.add("beautifulstrategicposition")
candidatos_ajedrez.add("One for one, four for one")
candidatos_ajedrez.add("one for one, four for one")
candidatos_ajedrez.add("1 for 1, 4 for 1")
candidatos_ajedrez.add("1for14for1")
candidatos_ajedrez.add("oneforonefourforone")
candidatos_ajedrez.add("sadboard")
candidatos_ajedrez.add("sad board")

# Celdas especiales de Genesis:
# Conejo (7, 4) y Ojo (7, 6) en coordenadas de ajedrez (0-based o 1-based)
# (7, 4) 0-based -> col 4 = 'e', fila 7 o fila 8 (de abajo a arriba 14 - 7 = 7)
candidatos_ajedrez.add("e7")
candidatos_ajedrez.add("e8")
candidatos_ajedrez.add("g7")
candidatos_ajedrez.add("g8")
candidatos_ajedrez.add("Ke8Qg8")
candidatos_ajedrez.add("Ke7Qg7")
candidatos_ajedrez.add("Ke8 Qg8")
candidatos_ajedrez.add("e8g8")
candidatos_ajedrez.add("e7g7")

# Notaciones de FEN simplificadas para tablero de 14:
candidatos_ajedrez.add("8/8/8/8/8/8/8/8 w - - 0 1")
candidatos_ajedrez.add("14/14/14/14/14/14/14/14/14/14/14/14/14/14 w - - 0 1")

# El alfabeto VIC dispuesto en 14x2:
VIC_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
candidatos_ajedrez.add(VIC_28)
candidatos_ajedrez.add(VIC_28[:14])
candidatos_ajedrez.add(VIC_28[14:])
candidatos_ajedrez.add(VIC_28[:14] + "\n" + VIC_28[14:])
candidatos_ajedrez.add("FUBCDORA")
candidatos_ajedrez.add("LETHINGKY")
candidatos_ajedrez.add("MVPSJQZXW")

print(f"Total candidatos de ajedrez iniciales: {len(candidatos_ajedrez)}")

hits_encontrados = []
for cand in candidatos_ajedrez:
    res = test_candidate(cand)
    if res:
        criterio, hname, pt = res
        print(f"\n[!!!] ¡HIT ENCONTRADO EN ct_p32_trailing!")
        print(f"Criterio: {criterio} | KDF: {hname}")
        print(f"Candidato: {cand}")
        print(f"Plaintext (hex): {pt.hex()}")
        try:
            print(f"Plaintext (ascii): {pt.decode('ascii')}")
        except:
            pass
        hits_encontrados.append((cand, criterio, hname, pt))
        break

if not hits_encontrados:
    print(f"Evaluados {len(candidatos_ajedrez)} candidatos con los 4 KDF y oraculo de 64 bytes -> 0 hits.")


