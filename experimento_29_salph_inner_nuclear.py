"""
Experimento 29: Ataque Integral Exhaustivo a salph_inner (80 bytes)
Basado en:
1. El marco del blob: 'shabef our first hint is your last command' ... 'shabef anstoo'
   - shabef = sha256.
   - 'our first hint is your last command' = El poema de las rosas del 2020-01-14:
     'Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.'
2. Los pares de numeros (Yellow / Blue) derivados del tablero 14x14:
   - Yellow = 9 celdas, Blue = 15 celdas. Total = 24.
   - Suma de posiciones de Yellow vs Blue en la espiral de Phase 0 y en Ulam.
   - Coordenadas de celdas amarillas y azules.
3. El ancla #FEFEFE: celda 64 por columnas, celda 104 por filas.
4. Las combinaciones de 'thispassword', 'enter', 'anstoo'.
"""
import base64
import hashlib
import itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

# Cargar salph_inner
b64 = "".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split())
raw = base64.b64decode(b64)
SALT = raw[8:16]
CT   = raw[16:]
print(f"salph_inner: salt={SALT.hex()}, ct_len={len(CT)} bytes ({len(CT)//16} bloques AES)")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_decrypt(pw: bytes):
    # Probar evp_sha256, evp_md5, raw 32-byte sha256 (IV=0, IV=salt)
    results = []
    # 1. OpenSSL EVP con sha256
    k, iv = evp_sha256(pw, SALT)
    results.append(("evp_sha256", k, iv))
    # 2. OpenSSL EVP con md5
    k, iv = evp_md5(pw, SALT)
    results.append(("evp_md5", k, iv))
    # 3. Raw sha256
    h = hashlib.sha256(pw).digest()
    results.append(("raw_iv0", h, bytes(16)))
    results.append(("raw_ivsalt", h, SALT + bytes(8)))
    
    for tag, key, iv in results:
        dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
        last = dec.update(CT[-32:]) + dec.finalize()
        pad = last[-1]
        if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
            full = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = (full.update(CT) + full.finalize())[:-pad]
            pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
            if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"salvat", b"ying", b"yang", b"key", b"bitcoin", b"half"]):
                return tag, pt
    return None

# Construccion masiva de candidatos
candidates = set()

# A. Versiones exactas del poema de las rosas
POEM_LINES = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
]

# Variaciones de mayusculas/minusculas, con y sin puntos, con y sin espacios
full_poem = " ".join([
    "Roses are White but often Red.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "Hush hush."
])

def add_cand(s: str):
    if not s: return
    candidates.add(s)
    candidates.add(s.lower())
    candidates.add(s.upper())
    # Tambien version hash hex
    h = hashlib.sha256(s.encode()).hexdigest()
    candidates.add(h)
    candidates.add(h.lower())

# Lineas individuales del poema y combinaciones
for line in POEM_LINES:
    add_cand(line)
for i in range(len(POEM_LINES)):
    for j in range(i+1, len(POEM_LINES)+1):
        add_cand("".join(POEM_LINES[i:j]))

# Poema completo
add_cand("".join(POEM_LINES))
add_cand(full_poem)
add_cand("".join(c for c in full_poem if c.isalnum()))
add_cand("".join(c for c in full_poem if c.isalnum()).lower())

# B. El juego de 'Yellow has a number and so does Blue'
# Que numeros tienen Yellow y Blue?
# En Phase 0 (1-based en espiral de 1..196):
# Yellow indices: [40, 72, 80, 120, 144, 152, 168, 176, 192] (multiplos de 8)
# Blue indices:   [8, 16, 24, 32, 48, 56, 64, 88, 96, 104, 112, 128, 136, 160, 184]
y_idx = [40, 72, 80, 120, 144, 152, 168, 176, 192]
b_idx = [8, 16, 24, 32, 48, 56, 64, 88, 96, 104, 112, 128, 136, 160, 184]

y_k = [x // 8 for x in y_idx]  # [5, 9, 10, 15, 18, 19, 21, 22, 24]
b_k = [x // 8 for x in b_idx]  # [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]

# Primos en k:
y_primes = [5, 19]
b_primes = [2, 3, 7, 11, 13, 17, 23]

# Sumas:
add_cand(f"{sum(y_idx)}")        # 1144
add_cand(f"{sum(b_idx)}")        # 1216
add_cand(f"{sum(y_idx)}{sum(b_idx)}") # 11441216
add_cand(f"{sum(b_idx)}{sum(y_idx)}") # 12161144
add_cand(f"{sum(y_k)}")          # 143
add_cand(f"{sum(b_k)}")          # 152
add_cand(f"{sum(y_k)}{sum(b_k)}") # 143152
add_cand(f"{sum(b_k)}{sum(y_k)}") # 152143
add_cand(f"{sum(y_primes)}{sum(b_primes)}") # 2476
add_cand(f"{sum(b_primes)}{sum(y_primes)}") # 7624
add_cand(f"51923711131723")
add_cand(f"23711131723519")

# En la espiral de Ulam (primos 8k+7):
# 4 amarillos: 23, 31, 47, 127
# 7 azules: 7, 71, 79, 103, 151, 167, 191
add_cand("233147127")
add_cand("77179103151167191")
add_cand("23314712777179103151167191")
add_cand("77179103151167191233147127")
add_cand("BYYYBBBYBBB")
add_cand("byyybbbybbb")
add_cand("10001110111")
add_cand("01110001000")
add_cand("1143") # 0x477 en decimal
add_cand("0x477")
add_cand("477")

# C. Combinaciones con los tokens inmediatos de la sopa:
# 'enter', 'thispassword', 'anstoo', 'fourfirsthintisyourlastcommand'
SOUP_WORDS = [
    "enter", "thispassword", "anstoo", "shabef", "salphaseion", "salphation", "salvation",
    "enterthispassword", "thispasswordenter", "anstooenter", "enteranstoo",
    "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand", "yourlastcommand"
]

for w1 in SOUP_WORDS:
    add_cand(w1)
    for w2 in SOUP_WORDS:
        if w1 != w2:
            add_cand(f"{w1}{w2}")

# D. Cruce de los numeros con las palabras de la sopa:
NUM_CANDS = [
    "1144", "1216", "11441216", "12161144", "143", "152", "143152", "152143",
    "233147127", "77179103151167191", "104", "64", "127", "86", "172",
    "477", "1143", "byyybbbybbb", "2476", "7624", "101010"
]

for w in ["enter", "thispassword", "anstoo", "salvation", "rosesarewhitebutoftenred", "yellowhasanumberandsodoesblue"]:
    for n in NUM_CANDS:
        add_cand(f"{w}{n}")
        add_cand(f"{n}{w}")
        add_cand(f"{w}_{n}")
        add_cand(f"{w} {n}")

print(f"Total candidatos directos generados: {len(candidates)}")

tested = 0
hits = []
for cand in candidates:
    pw = cand.encode()
    tested += 1
    res = check_decrypt(pw)
    if res:
        hits.append((cand, res))
        print(f"\n[¡¡¡BOOM HIT ENCONTRADO EN salph_inner!!!]")
        print(f"Password: {cand}")
        print(f"Metodo: {res[0]}")
        print(f"Plaintext: {res[1]}")
        break

print(f"Pruebas finalizadas. Evaluados {tested} candidatos. Hits: {len(hits)}")

