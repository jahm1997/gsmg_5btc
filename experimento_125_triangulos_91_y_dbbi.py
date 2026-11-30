import json
import base64
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import numpy as np, os
from PIL import Image

# 1. Cargar oraculos
BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(os.path.join(BASE_DIR, fn), 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
        while len(d) < 48:
            h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
            h.update(d_i + b_cand + salt)
            d_i = h.digest()
            d += d_i
        k = d[:32]
        iv = d[32:48]
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct)
            pt_un = unpad(pt, AES.block_size)
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            if ratio > 0.60:
                print(f"*** HIT! [{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate}' | Desc={desc}")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# 2. Cargar tablero de puzzle.png
img = Image.open(os.path.join(BASE_DIR, 'gsmg_repo', 'puzzle.png')).convert('RGB')
arr = np.array(img)
r, g, b = arr[...,0].astype(int), arr[...,1].astype(int), arr[...,2].astype(int)
rojo = (r > 150) & (g < 90) & (b < 90)
fr = np.where(rojo.mean(axis=1) > 0.5)[0]
top_h = fr.min()
tile_h = top_h / 14

def classify(p):
    pr, pg, pb = p
    if pr > 180 and pg > 180 and pb < 100: return 'Y'
    if pb > 150 and pr < 100: return 'B'
    if pr < 80 and pg < 80 and pb < 80: return 'K'
    if pr > 180 and pg > 180 and pb > 180: return 'W'
    return '?'

grid = [[classify(arr[int((r_idx + 0.5) * tile_h), int((c_idx + 0.5) * tile_h)]) for c_idx in range(14)] for r_idx in range(14)]

# Cargar dbbi
bloques = json.load(open(os.path.join(BASE_DIR, 'bloques_salphaseion.json')))
dbbi = bloques['dbbi'] # 91 caracteres

# Coordenadas de los triangulos de 91 celdas
upper_coords = [(r, c) for r in range(14) for c in range(r + 1, 14)] # 91
lower_coords = [(r, c) for r in range(14) for c in range(0, r)]       # 91

candidates = []

# Mapeos de a-i a digitos
# En agda/cfob se uso: a=1, b=2, c=3, d=4, e=5, f=6, g=7, h=8, i=9
# Donde falta el 0 ('o'). Que pasa si el color de la celda en el triangulo indica donde va un '0'?
# Ej: si el color es White o Yellow -> 0! O si es Blue/Yellow -> 0!

for triangle_name, coords in [("upper", upper_coords), ("lower", lower_coords)]:
    colors = [grid[r][c] for r, c in coords]
    
    # 1. dbbi filtrado solo por colores
    # Filtro 1: Solo donde es Yellow o Blue (las celdas especiales)
    filtered_yb = "".join(dbbi[i] for i, col in enumerate(colors) if col in ('Y', 'B'))
    candidates.append((filtered_yb, f"{triangle_name}_only_YB"))
    
    # Filtro 2: Solo donde es White (Yin)
    filtered_w = "".join(dbbi[i] for i, col in enumerate(colors) if col == 'W')
    candidates.append((filtered_w, f"{triangle_name}_only_W"))
    
    # Filtro 3: Solo donde es Black (Yang)
    filtered_k = "".join(dbbi[i] for i, col in enumerate(colors) if col == 'K')
    candidates.append((filtered_k, f"{triangle_name}_only_K"))
    
    # 2. Insertar '0' ('o') donde el color de la celda es Blanco (o Negro)
    # y decodificar como numero en base 10 o base 9 -> hex -> ASCII
    for zero_condition, zname in [
        (lambda col: col == 'W', "zero_at_White"),
        (lambda col: col in ('W', 'Y'), "zero_at_WY"),
        (lambda col: col == 'Y', "zero_at_Yellow"),
        (lambda col: col == 'B', "zero_at_Blue"),
        (lambda col: col in ('Y', 'B'), "zero_at_YB"),
    ]:
        digits = []
        for i, char in enumerate(dbbi):
            if zero_condition(colors[i]):
                digits.append('0')
            # el caracter a-i -> 1-9
            val = ord(char) - ord('a') + 1
            digits.append(str(val))
        d_str = "".join(digits)
        # Convertir int -> hex -> ascii
        try:
            num = int(d_str)
            h = hex(num)[2:]
            if len(h) % 2 != 0: h = '0' + h
            raw_b = bytes.fromhex(h)
            ascii_s = raw_b.decode('latin-1', errors='ignore')
            clean_s = "".join(c for c in ascii_s if 32 <= ord(c) <= 126)
            if len(clean_s) > 3:
                candidates.append((clean_s, f"{triangle_name}_{zname}_ascii"))
            candidates.append((h, f"{triangle_name}_{zname}_hex"))
        except:
            pass

    # 3. Sustitucion directa de dbbi donde letras se reemplazan por el color
    # Ej: W, K, B, Y -> bits
    bits_triangle = "".join('1' if col in ('K', 'B') else '0' for col in colors)
    # Probar como bytes
    for i in range(0, len(bits_triangle)-7, 8):
        byte_chunk = bits_triangle[i:i+8]
    bytes_arr = bytes([int(bits_triangle[i:i+8], 2) for i in range(0, len(bits_triangle)-7, 8)])
    candidates.append((bytes_arr.hex(), f"{triangle_name}_bits_hex"))
    candidates.append((bytes_arr.decode('latin-1', errors='ignore'), f"{triangle_name}_bits_latin1"))

print(f"Total candidatos de triangulos 91 y dbbi generados: {len(candidates)}")

# Probar contra salph_inner y p32_trailing
hits = 0
for cand, desc in candidates:
    # Probar string directo
    if isinstance(cand, str) and len(cand) > 0:
        if test_key("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
        if test_key("p32", salt_p32, ct_p32, cand, desc): hits += 1
        # sha256
        sha_cand = hashlib.sha256(cand.encode()).hexdigest()
        if test_key("salph_inner", salt_salph, ct_salph, sha_cand, f"sha256_{desc}"): hits += 1
        if test_key("p32", salt_p32, ct_p32, sha_cand, f"sha256_{desc}"): hits += 1

print(f"Aciertos totales: {hits}")

