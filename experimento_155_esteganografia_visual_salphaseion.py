#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 155: Auditoría Forense de SalPhaselonCosmicDuality.png y Acrósticos 'STEG'
Extracción de LSB en canales RGB, análisis de títulos/encabezados y acrósticos del Master Hint (161 chars)
contra salph_inner y ct_cosmic.
"""

import base64
import hashlib
import numpy as np
from PIL import Image
from Crypto.Cipher import AES

# 1. Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = f.read().strip()
        if not raw.startswith(b'Salted__'):
            raw = base64.b64decode(raw)
        targets[name] = (raw[8:16], raw[16:])

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def check_pkcs7(pt):
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt.endswith(bytes([pad]) * pad):
            return True, pt[:-pad]
    return False, pt

def is_meaningful(b):
    if not b: return False
    printable = sum(1 for x in b if 32 <= x <= 126 or x in (10, 13, 9))
    ratio = printable / len(b)
    if ratio >= 0.70:
        return True
    low = b.lower()
    for kw in [b'salted__', b'u2fsdgvk', b'bitcoin', b'private', b'gsmg', b'half', b'better', b'yinyang', b'yin', b'yang']:
        if kw in low:
            return True
    return False

# 2. Extraer LSB de la imagen oficial
img_path = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\SalPhaselonCosmicDuality.png'
im = Image.open(img_path).convert('RGB')
arr = np.array(im)
H, W, C = arr.shape
print(f"Imagen cargada: {W}x{H}x{C}")

cands = set()

# Acrósticos y semántica del Master Hint (161 caracteres)
steg_cands = [
    # Acróstico de fin de palabra (yellowblueprimeS, matrixsumlisT, lastwordsbeforearchichoicE, yinyanG)
    "steg", "STEG", "Steg",
    "stegdtyd", "STEGDTYD", "steg dty d",
    "ymlywivp", "YMLYWIVP", "ymly wivp",
    "stegano", "steganography", "Steganography",
    # Títulos exactos de la imagen
    "SalPhaseIon", "salphaseion", "SALPHASEION", "Sal Phase Ion", "sal phase ion",
    "Cosmic Duality", "cosmic duality", "CosmicDuality", "cosmicduality", "COSMIC DUALITY",
    "SalPhaseIon Cosmic Duality", "SalPhaseIonCosmicDuality", "salphaseion cosmic duality", "salphaseioncosmicduality",
    "SalPhaseIon\nCosmic Duality", "salphaseion\ncosmic duality",
    # Taunts y frases del creador
    "wewontgiveawaythepassword", "we wont give away the password",
    "itsinfrontofyoureyesbutyourenotseeingit", "its in front of your eyes but youre not seeing it",
    "it's in front of your eyes but you're not seeing it",
    "in front of your eyes", "infrontofyoureyes", "IN FRONT OF YOUR EYES",
    "verylaststepisatruegiveaway", "very last step is a true give away",
    "a true give away", "atruegiveaway", "truegiveaway", "giveaway",
    "promised", "PROMISED", "Promised",
    # Pistas históricas de la imagen
    "N82BIV", "n82biv",
]
for sc in steg_cands:
    cands.add(sc)
    cands.add(hashlib.sha256(sc.encode('utf-8')).hexdigest())

# Extracción LSB de los canales R, G, B y orden RGB
for channel_idx, ch_name in enumerate(['R', 'G', 'B']):
    plane = arr[:, :, channel_idx]
    lsb_bits = plane & 1
    # Empacar bits a bytes (primeros 500 bytes)
    bits_flat = lsb_bits.flatten()
    bytes_arr = np.packbits(bits_flat[:4000])
    raw_b = bytes_arr.tobytes()
    # Agregar hashes y fragmentos
    cands.add(raw_b[:32])
    cands.add(raw_b[:64])
    cands.add(hashlib.sha256(raw_b).hexdigest())
    cands.add(hashlib.sha256(raw_b[:256]).hexdigest())

# Extracción de strings ASCII de los primeros 1000 bytes de LSB
for channel_idx in range(3):
    bits_flat = (arr[:, :, channel_idx] & 1).flatten()
    bytes_arr = np.packbits(bits_flat[:8000]).tobytes()
    # Buscar secuencias ASCII legibles de longitud >= 4
    import re
    for match in re.findall(rb'[\x20-\x7e]{4,}', bytes_arr):
        try:
            s = match.decode('ascii')
            cands.add(s)
            cands.add(hashlib.sha256(s.encode('utf-8')).hexdigest())
        except:
            pass

print(f"Total passphrases únicas generadas en Exp 155: {len(cands)}")

hits = []
kdfs = [('sha256', 32, 16), ('md5', 32, 16)]
total_ops = 0

for target_name, (salt, ct) in targets.items():
    print(f"Evaluando oráculo: {target_name} ({len(ct)} bytes CT)...")
    for pw in cands:
        pw_bytes = pw if isinstance(pw, bytes) else str(pw).encode('utf-8', errors='ignore')
        for md_name, klen, ivlen in kdfs:
            total_ops += 1
            key, iv = evp_openssl(pw_bytes, salt, md=md_name, key_len=klen, iv_len=ivlen)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            valid_pad, clean = check_pkcs7(pt)
            if valid_pad and is_meaningful(clean):
                hits.append((target_name, md_name, pw, clean))
                print(f"🎉 HIT EN {target_name}! KDF={md_name} | PW={pw} | Text={clean[:60]}")

print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 155:")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE: {h}")
else:
    print("0 hits legibles encontrados.")

