#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 118:
1. Movimientos y posiciones de Ajedrez ("A fubcd-king & oracle-queen on a sad board as wide as the first one seen")
2. Decodificación de faed (570 caracteres) en base-9 / base-10
3. Evaluación contra salph_inner, p32_trailing y Cosmic Duality
"""

import os, hashlib, base64, json, binascii
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    with open(p, 'r', encoding='utf-8') as f:
        return base64.b64decode(f.read().strip())

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_ct = load_oracle("ct_cosmic.txt")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

hits = []

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["md5", "sha256"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        msg = f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉\n" \
                              f"Passphrase: {passphrase_bytes}\n" \
                              f"Texto plano ({len(valid_pt)} bytes): {valid_pt}\n"
                        print(msg)
                        hits.append(msg)
                        return True
        except Exception:
            pass
    return False

cands = set()

# ==============================================================================
# SECTOR 1: AJEDREZ EN TABLERO DE 14 COLUMNAS (Archivos a..n)
# ==============================================================================
# Archivos de 14 columnas: a, b, c, d, e, f, g, h, i, j, k, l, m, n
# En un tablero 14x14, las filas son 1..14
# Casillas del Rey y Reina:
# Clásicas: King en e1, Queen en d1 (o invertidos)
# Centro en 14 cols: columnas 7 y 8 (g1 y h1)
chess_cands = [
    # Notación algebraica estándar y de 14 cols
    "Ke1", "Qd1", "Kd1", "Qe1", "Kg1", "Qh1", "Kh1", "Qg1",
    "Ke1Qd1", "Qd1Ke1", "Kg1Qh1", "Qh1Kg1", "Kh1Qg1", "Qg1Kh1",
    "e1d1", "d1e1", "g1h1", "h1g1",
    # En fila 7 (donde está el conejo / #FEFEFE)
    "Ke7", "Qd7", "e7d7", "d7e7", "g7h7", "h7g7",
    "e7", "d7", "g7", "h7", "e8", "d8",
    # Casilla (7,4) = e7 o e8? (0-idx 7,4 -> fila 8, col 5 = e8)
    "e8", "m8", "e7m7", "m7e7",
    # Enroques
    "O-O", "O-O-O", "0-0", "0-0-0", "o-o", "o-o-o",
    "castling", "kingside", "queenside",
    # Mates famosos
    "Qf7#", "Qf7+", "Qh5", "Bc4", "Qxf7#", "e4e5", "e2e4",
    "scholarsmate", "foolsmate", "checkmate", "stalemate",
    # Palabras de la frase en notación de ajedrez
    "fubcdking", "oraclequeen", "fubcd-king", "oracle-queen",
    "thingkymvps", "thingky-mvps",
    "sadboard", "sad-board", "aswideasthefirstoneseen",
    "a fubcd-king & oracle-queen",
    "fubcdkingoraclequeen",
]

for c in chess_cands:
    cands.add(c)
    cands.add(c.lower())
    cands.add(c.upper())
    cands.add(hashlib.sha256(c.encode('utf-8')).hexdigest())

# ==============================================================================
# SECTOR 2: FAED (570 CARACTERES) EN BASE 9 / BASE 10
# ==============================================================================
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), 'r', encoding='utf-8') as f:
    d = json.load(f)
faed = d['faed']

print(f"Longitud de faed: {len(faed)} caracteres.")

# Mapeos de faed:
# Mapeo 1: a=1..i=9 (igual que agda y cfo pero sin o=0)
t1 = faed.translate(str.maketrans('abcdefghi', '123456789'))

# Mapeo 2: a=0..i=8 (base 9 estricta 0-indexed)
t2 = faed.translate(str.maketrans('abcdefghi', '012345678'))

# Mapeo 3: frecuencia orden (g=1, i=2, e=3, ...)
counts = sorted(set(faed), key=lambda x: -faed.count(x))
freq_map = {ch: str(idx+1) for idx, ch in enumerate(counts)}
t3 = ''.join(freq_map[ch] for ch in faed)

# Probar convertir fragmentos de 64, 32, 16 letras a hex -> ASCII
for name, t_str in [("1a9", t1), ("0a8", t2), ("freq", t3)]:
    # Probar como número grande entero -> bytes
    try:
        # Base 10 int -> hex -> bytes
        val_int = int(t_str)
        h = hex(val_int)[2:]
        if len(h) % 2 != 0: h = '0' + h
        raw_b = bytes.fromhex(h)
        cands.add(raw_b.hex())
        # Probar primeros 64 bytes
        if len(raw_b) >= 32:
            cands.add(raw_b[:32].hex())
            cands.add(raw_b[:64].hex())
    except Exception:
        pass

    # Base 9 int -> hex -> bytes (para t2 que usa 0..8)
    if name == "0a8":
        try:
            val_b9 = int(t_str, 9)
            h9 = hex(val_b9)[2:]
            if len(h9) % 2 != 0: h9 = '0' + h9
            raw_b9 = bytes.fromhex(h9)
            cands.add(raw_b9.hex())
            if len(raw_b9) >= 32:
                cands.add(raw_b9[:32].hex())
                cands.add(raw_b9[:64].hex())
        except Exception:
            pass

    # Chunks de longitud fija (e.g. 29 chars como cfobfdh)
    chunk_len = 29
    for i in range(0, min(150, len(t_str) - chunk_len), 10):
        chunk = t_str[i:i+chunk_len]
        try:
            val = int(chunk)
            h = hex(val)[2:]
            if len(h) % 2 != 0: h = '0' + h
            b = bytes.fromhex(h)
            try:
                asc = b.decode('ascii')
                printable = sum(1 for ch in asc if 32 <= ord(ch) <= 126)
                if printable / len(asc) > 0.60:
                    print(f"Chunk legible encontrado en faed [{i}:{i+chunk_len}]: {asc}")
                    cands.add(asc)
            except Exception:
                pass
            cands.add(b.hex())
        except Exception:
            pass

print(f"Total candidatos compilados para Exp 118: {len(cands)}")

# ==============================================================================
# EJECUCIÓN DE PRUEBAS
# ==============================================================================
tested = 0
found = False

for c in sorted(cands, key=lambda x: len(x)):
    if isinstance(c, str):
        cb = c.encode('utf-8')
    else:
        cb = c
    tested += 1

    # Probar salph_inner
    if try_decrypt(salph_ct, cb, f"salph: {str(c)[:30]}"):
        found = True; break
    
    # Probar p32_trailing
    if try_decrypt(p32_ct, cb, f"p32: {str(c)[:30]}"):
        found = True; break

    # Si es hex de 32 o 64 chars, probar raw bytes
    if isinstance(c, str) and len(c) in (32, 64) and all(ch in "0123456789abcdefABCDEF" for ch in c):
        raw = bytes.fromhex(c)
        if try_decrypt(salph_ct, raw, f"salph rawhex: {c[:20]}"):
            found = True; break
        if try_decrypt(p32_ct, raw, f"p32 rawhex: {c[:20]}"):
            found = True; break

print(f"\nPruebas completadas: {tested} candidatos evaluados.")
print(f"Resultado: Encontrado = {found}")

