import hashlib
import binascii
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# Oraculo salph_inner
import base64
with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt', 'rb') as f:
    b64_data = f.read().strip()
salph_raw = base64.b64decode(b64_data)
salt_salph = salph_raw[8:16]
ct_salph = salph_raw[16:]

def test_key(passphrase, desc=""):
    for kdf in ['md5', 'sha256']:
        # Generar key e iv segun openssl
        if kdf == 'md5':
            d = b''
            d_i = b''
            while len(d) < 48:
                d_i = hashlib.md5(d_i + passphrase.encode('utf-8', errors='ignore') + salt_salph).digest()
                d += d_i
            key = d[:32]
            iv = d[32:48]
        else:
            d = b''
            d_i = b''
            while len(d) < 48:
                d_i = hashlib.sha256(d_i + passphrase.encode('utf-8', errors='ignore') + salt_salph).digest()
                d += d_i
            key = d[:32]
            iv = d[32:48]
        
        cipher = AES.new(key, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct_salph)
            # Ver si el padding es valido
            pt_unpadded = unpad(pt, AES.block_size)
            # Si llego aqui, el padding es matematicamente valido!
            # Evaluar calidad ASCII
            printable = sum(1 for b in pt_unpadded if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_unpadded)
            print(f"[PAD MATCH!] KDF={kdf} | Ratio={ratio:.2f} | Key='{passphrase}' | Desc={desc}")
            print(f"  Plaintext hex: {pt_unpadded.hex()}")
            print(f"  Plaintext repr: {repr(pt_unpadded)}")
            if ratio > 0.70:
                print(f"  *** ENCONTRADO TEXTO LEGIBLE! ***")
                return True
        except Exception:
            pass
    return False

# Matriz 14x14 del puzzle original
# 0: white, 1: black, 2: blue, 3: yellow
grid_colors = [
    [0, 1, 0, 0, 2, 0, 1, 0, 1, 0, 0, 0, 1, 3],
    [1, 1, 2, 1, 0, 1, 1, 1, 1, 2, 0, 1, 0, 0],
    [1, 1, 0, 1, 0, 0, 2, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 2, 0, 0, 1, 0, 1, 1, 0, 1, 0],
    [0, 2, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 3, 0, 1, 3, 0, 1, 1, 0],
    [1, 0, 0, 2, 0, 0, 0, 1, 0, 0, 3, 0, 1, 1],
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0],
    [0, 0, 2, 0, 0, 2, 0, 1, 1, 0, 0, 0, 1, 2],
    [1, 2, 0, 0, 0, 0, 3, 0, 0, 1, 0, 0, 0, 1],
    [0, 1, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 1],
    [0, 0, 0, 0, 0, 1, 0, 0, 2, 0, 0, 0, 0, 0],
    [0, 2, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0],
    [0, 1, 2, 1, 0, 0, 0, 1, 1, 2, 1, 0, 0, 0],
]

print("Iniciando prueba de las puertas alternativas sobre salph_inner...")

candidates = []

# Puerta 1 original fue:
# bit = 1 if color in (1, 2) else 0 (Black/Blue = 1, White/Yellow = 0)
# Espiral antihoraria hacia adentro -> 'gsmg.io/theseedisplanted'

# Puerta 2A: Inversion Ying-Yang de la espiral original
# bit = 1 if color in (0, 3) else 0 (White/Yellow = 1, Black/Blue = 0)
# Vamos a extraer los bits en todas las direcciones y ordenes posibles:

def spiral_coords(clockwise=False, start_corner='TL'):
    # Genera la lista de coordenadas (r, c)
    top, bottom, left, right = 0, 13, 0, 13
    coords = []
    # Dependiendo de la direccion
    # La original fue: Down (left col), Right (bottom row), Up (right col), Left (top row) -> Antihorario desde TL
    while top <= bottom and left <= right:
        if not clockwise: # Antihorario
            # Down along left
            for r in range(top, bottom + 1): coords.append((r, left))
            left += 1
            # Right along bottom
            for c in range(left, right + 1): coords.append((bottom, c))
            bottom -= 1
            # Up along right
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, right))
                right -= 1
            # Left along top
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((top, c))
                top += 1
        else: # Horario
            # Right along top
            for c in range(left, right + 1): coords.append((top, c))
            top += 1
            # Down along right
            for r in range(top, bottom + 1): coords.append((r, right))
            right -= 1
            # Left along bottom
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((bottom, c))
                bottom -= 1
            # Up along left
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, left))
                left += 1
    return coords

def row_major_coords():
    return [(r, c) for r in range(14) for c in range(14)]

def col_major_coords():
    return [(c, r) for r in range(14) for c in range(14)]

traversals = {
    'spiral_ccw': spiral_coords(clockwise=False),
    'spiral_cw': spiral_coords(clockwise=True),
    'row_major': row_major_coords(),
    'col_major': col_major_coords(),
}

bit_rules = {
    'orig': lambda col: 1 if col in (1, 2) else 0,
    'inverted_yinyang': lambda col: 1 if col in (0, 3) else 0,
    'only_colors_blue1': lambda col: 1 if col == 2 else (0 if col == 3 else None), # solo azules y amarillos
    'pure_bw_black1': lambda col: 1 if col == 1 else (0 if col == 0 else 0),
    'pure_bw_white1': lambda col: 1 if col == 0 else 0,
}

for tname, tcoords in traversals.items():
    for rname, rule in bit_rules.items():
        bits = []
        for r, c in tcoords:
            b = rule(grid_colors[r][c])
            if b is not None:
                bits.append(b)
        
        # Agrupar en bytes de 8 bits
        bytes_val = []
        for i in range(0, len(bits) - 7, 8):
            byte_bits = bits[i:i+8]
            val = 0
            for bit in byte_bits:
                val = (val << 1) | bit
            bytes_val.append(val)
        
        try:
            ascii_str = bytes(bytes_val).decode('latin-1')
            candidates.append((ascii_str, f"{tname}_{rname}_latin1"))
            # probar strip de caracteres nulos
            clean = "".join(c for c in ascii_str if 32 <= ord(c) <= 126)
            if len(clean) > 3:
                candidates.append((clean, f"{tname}_{rname}_clean"))
        except:
            pass
        
        # Probar hex string de los bytes
        hex_str = bytes(bytes_val).hex()
        candidates.append((hex_str, f"{tname}_{rname}_hex"))
        
        # Probar sha256 de los bytes
        sha = hashlib.sha256(bytes(bytes_val)).hexdigest()
        candidates.append((sha, f"{tname}_{rname}_sha256"))

# Anadir pistas clave del creador sobre las puertas y el conejo:
creator_door_hints = [
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "rabbitsnest",
    "seconddoor",
    "theseconddoor",
    "anotherdoor",
    "theotherdoor",
    "twodoors",
    "doorone",
    "doortwo",
    "firstdoor",
    "firstdooryinyang",
    "yinyangdoor",
    "oppositesattract",
    "theseedisplantedwhenoppositesattract",
    "whenoppositesattract",
    "thewarning",
    "warninglogic",
    "canyoudigit",
    "canyoudigit?",
    "canyoudigit",
    "whichflowerwouldyoube",
    "whichflowerwouldyoube?",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theflowerblossoms",
    "concretesurface",
    "followthewhiterabbit",
    "followthewhiterabbit.",
    "theseedisplanted",
    "theseedisplanted.",
    "HASHTHETEXT",
    "hashthetext",
]

for h in creator_door_hints:
    candidates.append((h, f"hint_{h}"))
    candidates.append((hashlib.sha256(h.encode()).hexdigest(), f"sha256_{h}"))
    candidates.append((hashlib.md5(h.encode()).hexdigest(), f"md5_{h}"))

print(f"Total candidatos generados: {len(candidates)}")
hits = 0
for cand, desc in candidates:
    if test_key(cand, desc):
        hits += 1

print(f"Prueba completada. Total aciertos: {hits}")
