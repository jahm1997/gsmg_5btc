"""
analisis_esteganografia_salphaseion.py
Análisis estricto y forense de graphic_salphaseion.png bajo Strict Compliance:
1. Extracción de LSB bit-planes (R, G, B y concatenado RGB).
2. Extracción de LSB por orden de filas y orden de columnas.
3. Búsqueda de strings ASCII/UTF-8 imprimibles en los bitstreams.
4. Generación de candidatos de passphrases y evaluación contra salph_inner y p32_trailing con gsmg_oracle.py.
"""

import sys
import numpy as np
from PIL import Image
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle
import base64

# Cargar candados
with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

img = Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\graphic_salphaseion.png")
arr = np.array(img)
H, W, C = arr.shape
print(f"Dimensiones de graphic_salphaseion.png: {W} x {H} x {C}")

# Extraer bits LSB de cada canal
def bits_to_bytes(bit_array):
    # Rellenar a múltiplo de 8
    pad_len = (8 - (len(bit_array) % 8)) % 8
    if pad_len:
        bit_array = np.pad(bit_array, (0, pad_len))
    packed = np.packbits(bit_array)
    return bytes(packed)

lsb_R = (arr[:, :, 0] & 1).flatten()
lsb_G = (arr[:, :, 1] & 1).flatten()
lsb_B = (arr[:, :, 2] & 1).flatten()

# RGB intercalado
lsb_RGB = (arr & 1).flatten()

# Por columnas (vertical)
lsb_RGB_cols = (np.transpose(arr, (1, 0, 2)) & 1).flatten()

bitstreams = {
    "lsb_R_rows": bits_to_bytes(lsb_R),
    "lsb_G_rows": bits_to_bytes(lsb_G),
    "lsb_B_rows": bits_to_bytes(lsb_B),
    "lsb_RGB_rows": bits_to_bytes(lsb_RGB),
    "lsb_RGB_cols": bits_to_bytes(lsb_RGB_cols),
}

print("\n--- Auditoría de Rachas Imprimibles en Bitstreams LSB ---")
candidatos_steg = []
for name, data in bitstreams.items():
    racha = gsmg_oracle.racha_imprimible(data)
    ent = gsmg_oracle.entropia_shannon(data)
    print(f"Bitstream '{name}': len = {len(data)} bytes, racha max = {racha}, entropia = {ent:.4f}")
    
    # Extraer cualquier racha de texto >= 8 bytes si existiera
    cur = []
    for b in data:
        if 32 <= b <= 126:
            cur.append(chr(b))
        else:
            if len(cur) >= 6:
                txt = "".join(cur)
                candidatos_steg.append((txt, f"{name}:racha_{len(txt)}"))
            cur = []
    if len(cur) >= 6:
        candidatos_steg.append(("".join(cur), f"{name}:racha_{len(cur)}"))

print(f"\nRachas de texto encontradas (longitud >= 6): {len(candidatos_steg)}")
for txt, src in candidatos_steg[:10]:
    print(f" - [{src}]: {txt}")

# Evaluación directa de cada bitstream completo (sus primeros 32 bytes o hashes) como passphrases
hits = 0
total = 0

for name, data in bitstreams.items():
    # 1. Los primeros 32 bytes del bitstream
    p32 = data[:32]
    # 2. Hash sha256 del bitstream entero
    h_full = hashlib.sha256(data).hexdigest().encode('ascii')
    # 3. Hash sha256 de los primeros 100 bytes
    h_100 = hashlib.sha256(data[:100]).hexdigest().encode('ascii')
    
    pases = [p32, h_full, h_100]
    for p in pases:
        for ct_name, ct_bytes in [("salph_inner", ct_salph), ("p32_trailing", ct_p32)]:
            total += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, p)
            if res:
                print(f"[!] HIT STEG EN {ct_name}! Fuente: {name}, Res: {res}")
                hits += 1

print(f"\nAuditoría esteganográfica de SalPhaseIon completada. Total pruebas: {total}, Hits: {hits}")

