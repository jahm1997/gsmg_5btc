import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar salph_inner y p32_trailing
def load_ct(path):
    with open(path, 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d) if not d.startswith(b'Salted__') else d

salph = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
p32 = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')

ORACLES = {'salph_inner': salph, 'p32_trailing': p32}

def evp_kdf(pwd, salt, hash_name='sha256', key_len=32, iv_len=16):
    h = hashlib.sha256 if hash_name == 'sha256' else hashlib.md5
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = h(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def try_decrypt(raw_ct, pwd_bytes, hname):
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
    key, iv = evp_kdf(pwd_bytes, salt, hname)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(clean)
            if ratio >= 0.70:
                return clean, ratio
    except Exception:
        pass
    return None, 0

def h8_rev(b: bytes) -> bytes:
    return bytes(int(f'{byte:08b}'[::-1], 2) for byte in b)[::-1]

# 2. Las variantes de la semilla con el bit invertido en step 163 (FEFEFE)
seeds = [
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "theseedisplafted",
    "gsmg.io/theseedisplafted",
    "theseedispla~ted",
    "gsmg.io/theseedispla~ted"
]

CANDIDATES = set()

for s in seeds:
    b_s = s.encode('utf-8')
    CANDIDATES.add(b_s)
    CANDIDATES.add(h8_rev(b_s))
    
    # Hash sha256 (shabef)
    h_hex = hashlib.sha256(b_s).hexdigest().encode('utf-8')
    h_raw = hashlib.sha256(b_s).digest()
    CANDIDATES.add(h_hex)
    CANDIDATES.add(h_raw)
    CANDIDATES.add(h8_rev(h_raw))
    
    # Wrapper con thispassword y enter
    for prefix in [b"thispassword\n", b"thispassword ", b"thispassword", b""]:
        for suffix in [b"\nenter", b"\n", b""]:
            CANDIDATES.add(prefix + b_s + suffix)
            CANDIDATES.add(prefix + h_hex + suffix)
            CANDIDATES.add(prefix + h_raw + suffix)

# Añadir también los 24 bytes exactos recuperados de la espiral de Génesis
from PIL import Image
img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
visited = [[False]*14 for _ in range(14)]
r, c = 0, 0
dr, dc = 1, 0
spiral = []
for step in range(196):
    spiral.append((step, r, c, img.getpixel((c * 75 + 37, r * 75 + 37))))
    visited[r][c] = True
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
        if dr == 1 and dc == 0: dr, dc = 0, 1
        elif dr == 0 and dc == 1: dr, dc = -1, 0
        elif dr == -1 and dc == 0: dr, dc = 0, -1
        elif dr == 0 and dc == -1: dr, dc = 1, 0
        nr, nc = r + dr, c + dc
    r, c = nr, nc

# Extraer los 24 bytes crudos de la espiral
raw_bytes_spiral = []
for char_idx in range(24):
    chunk = spiral[char_idx*8 : (char_idx+1)*8]
    bits = []
    for step, sr, sc, srgb in chunk:
        if srgb == (0, 0, 0): b = '1'
        elif srgb == (255, 255, 255): b = '0'
        elif srgb == (254, 254, 254): b = '0' # FEFEFE
        elif srgb == (63, 72, 204): b = '1' # Azul
        elif srgb == (255, 242, 0): b = '0' # Amarillo
        else: b = '0'
        bits.append(b)
    byte_val = int(''.join(bits), 2)
    raw_bytes_spiral.append(byte_val)

b_spiral = bytes(raw_bytes_spiral)
CANDIDATES.add(b_spiral)
CANDIDATES.add(h8_rev(b_spiral))
CANDIDATES.add(hashlib.sha256(b_spiral).hexdigest().encode())
CANDIDATES.add(hashlib.sha256(b_spiral).digest())

# Con FEFEFE como bit 1 en lugar de 0
raw_bytes_spiral_flip = list(raw_bytes_spiral)
raw_bytes_spiral_flip[20] ^= (1 << 4) # bit 3 flipped
b_spiral_flip = bytes(raw_bytes_spiral_flip)
CANDIDATES.add(b_spiral_flip)
CANDIDATES.add(h8_rev(b_spiral_flip))
CANDIDATES.add(hashlib.sha256(b_spiral_flip).hexdigest().encode())
CANDIDATES.add(hashlib.sha256(b_spiral_flip).digest())

print(f"Total candidatos de 'Bit Here Reverse' y Semilla: {len(CANDIDATES)}")

hits = []
for oname, oct_data in ORACLES.items():
    for cand in CANDIDATES:
        for hname in ['md5', 'sha256']:
            pt, r = try_decrypt(oct_data, cand, hname)
            if pt:
                hits.append((oname, cand, hname, r, pt))
                print(f"\n🔥🔥🔥 ¡HIT EN {oname}! 🔥🔥🔥")
                print(f"  Clave: {cand[:40]}... | Hash: {hname} | Ratio: {r:.2f}")
                print(f"  Longitud: {len(pt)} bytes")
                print(f"  Texto:\n{pt.decode('latin1', errors='replace')}\n")

if not hits:
    print("0 hits en este barrido de Bit Here Reverse sobre los oráculos gemelos de 80B.")
else:
    print(f"¡Total hits: {len(hits)}!")

