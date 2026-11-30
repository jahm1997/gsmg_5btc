import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load oracles
ORACLES = {}
def load_oracle(name, path):
    if os.path.exists(path):
        with open(path, 'rb') as f:
            data = f.read().strip()
            if data.startswith(b'Salted__'):
                ORACLES[name] = data
            else:
                try:
                    b = base64.b64decode(data)
                    if b.startswith(b'Salted__'):
                        ORACLES[name] = b
                except Exception:
                    pass

load_oracle('salph_inner', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
load_oracle('cosmic', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt')
load_oracle('p32_trailing', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')
load_oracle('urlblob', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_urlblob.txt')

def evp_md5(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

POEM_LINES = [
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "roses are white but often red",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "Yellow has a number and so does Blue",
    "yellow has a number and so does blue",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "itmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmore",
    "rabbits nest may contain a whole lot more",
    "therabbitsnestmaycontainawholelotmore",
    "rabbits nest",
    "therabbitsnest",
    "rabbitsnest",
    "Hush hush.",
    "Hush hush",
    "hush hush",
    "hushhush",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command.",
    "four first hint is your last command."
]

NUMBERS_CLUES = [
    "4582", "8245", "45 82", "82 45", "45,82", "82,45", "45, 82", "82, 45",
    "yellow45blue82", "blue82yellow45", "yellow 45 blue 82", "blue 82 yellow 45",
    "yellow:45,blue:82", "blue:82,yellow:45", "45 yellow 82 blue", "82 blue 45 yellow",
    "127", "del", "delete", "enter", "del127", "127del", "enterdel", "delenter",
    "32", "space", "32 95", "95 32", "3295", "9532", "32+95=127", "95+32=127",
    "82+45=127", "45+82=127"
]

CANDIDATES = set()
for p in POEM_LINES:
    CANDIDATES.add(p)
    CANDIDATES.add(p.lower())
    CANDIDATES.add(p.upper())

for n in NUMBERS_CLUES:
    CANDIDATES.add(n)
    CANDIDATES.add(n.lower())
    CANDIDATES.add(n.upper())

# Combine poem with numbers
for p in ["yellowhasanumberandsodoesblue", "rosesarewhitebutoftenred", "ourfirsthintisyourlastcommand"]:
    for n in ["4582", "8245", "127", "82", "45"]:
        CANDIDATES.add(f"{p}{n}")
        CANDIDATES.add(f"{p}_{n}")
        CANDIDATES.add(f"{p} {n}")
        CANDIDATES.add(f"{n}{p}")

# Add sha256 and double sha256 of all
extra = set()
for c in list(CANDIDATES):
    b = c.encode('utf-8')
    h1 = hashlib.sha256(b).hexdigest()
    h2 = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()
    extra.add(h1)
    extra.add(h2)

CANDIDATES.update(extra)
print(f"Total contraseñas del poema y números generadas: {len(CANDIDATES)}")

hits = []
tests = 0
for pwd in CANDIDATES:
    pb = pwd.encode('utf-8')
    for kdf_name, kdf_func in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for oname, raw in ORACLES.items():
            tests += 1
            salt = raw[8:16]
            ct = raw[16:]
            key, iv = kdf_func(pb, salt)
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
                        hit_info = {
                            'oracle': oname,
                            'kdf': kdf_name,
                            'pwd': pwd,
                            'ratio': ratio,
                            'plaintext': clean.decode('latin1', errors='replace')
                        }
                        hits.append(hit_info)
                        print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT EN {oname.upper()}!!! 🔥🔥🔥")
                        print(f"  Password: {pwd}")
                        print(f"  KDF: {kdf_name} | Ratio: {ratio:.2f}")
                        print(f"  Plaintext: {hit_info['plaintext']}\n")
            except Exception:
                pass

print(f"Pruebas ejecutadas: {tests} descifrados.")
if not hits:
    print("0 hits en esta ronda de poema y números.")
else:
    print(f"¡{len(hits)} hits encontrados!")

