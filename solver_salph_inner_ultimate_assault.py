import base64
import hashlib
import itertools
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar ct_salphaseion.txt
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt', 'rb') as f:
    d = f.read().strip()
raw = base64.b64decode(d) if not d.startswith(b'Salted__') else d
salt = raw[8:16]
ct = raw[16:]
assert len(ct) == 80, f"Error: ciphertext len={len(ct)}"

print("==================================================================")
print(f"ASALTO DEFINITIVO A SALPH_INNER (80B CT | Salt={salt.hex()})")
print("==================================================================")

# 2. EVP KDF functions
def evp_md5(pwd, salt, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(pwd, salt, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def h8_rev(b: bytes) -> bytes:
    return bytes(int(f'{byte:08b}'[::-1], 2) for byte in b)[::-1]

def try_decrypt(pwd_bytes, kname, kfunc):
    key, iv = kfunc(pwd_bytes, salt)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(clean)
            if ratio >= 0.70 or len(clean) == 64:
                return clean, ratio
    except Exception:
        pass
    return None, 0

# 3. Construcción del universo de contraseñas nucleares
VOCAB_FEELING = [
    # Sentimiento del nombre de la fase (SalPhaseIon ≈ Salvation)
    "salvation", "salphaseion", "salphation", "salvationfeeling",
    "feeling of salvation", "the feeling of salvation", "the feeling of the phase name",
    "the feeling of the phases name", "hope", "peace", "grace", "faith", "love", "light",
    "deliverance", "redemption", "freedom", "liberty", "resurrection", "eternal",
    "glory", "bliss", "serenity", "purity", "nirvana", "satori", "samadhi", "moksha",
    "enlightenment", "awakening", "psilocybe", "psilocybe azurescens", "5-meo-dmt",
    "dmt", "lsd", "altered perception", "breakingsalphation", "breaking salphation"
]

VOCAB_FIRST_HINT = [
    "theseedisplanted", "gsmg.io/theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "roses are white but often red", "yellow has a number and so does blue",
    "go back to the first puzzle piece without further ado",
    "it might have shown you only one door beware that the rabbits nest may contain a whole lot more",
    "beware that the rabbits nest may contain a whole lot more", "the rabbits nest may contain a whole lot more",
    "rabbits nest", "rabbit nest", "hush hush", "hushhush",
    "theseedisplafted", "gsmg.io/theseedisplafted", "theseedispla~ted"
]

VOCAB_LAST_COMMAND = [
    "point to yin", "pointtoyin", "point to the yin", "bit here reverse", "bitherereverse",
    "know hint", "knowhint", "for here even soviet", "forhereevensoviet",
    "hashthetext", "hash the text", "enter", "choose wisely",
    "return to the source codes", "reinserting the prime basics",
    "four first hint is your last command", "our first hint is your last command"
]

VOCAB_POINTERS_NUMBERS = [
    "82", "45", "127", "37", "765", "198", "963", "95", "32", "196", "24", "11",
    "254", "163", "164", "86", "86 86", "5", "5btc", "45 82", "82 45",
    "g", "i", "ia", "ae", "bbb", "gbhhfffccec"
]

BASE_WORDS = set()
for group in [VOCAB_FEELING, VOCAB_FIRST_HINT, VOCAB_LAST_COMMAND, VOCAB_POINTERS_NUMBERS]:
    for w in group:
        BASE_WORDS.add(w)
        BASE_WORDS.add(w.lower())
        BASE_WORDS.add(w.upper())
        BASE_WORDS.add(w.capitalize())
        w_nospace = w.replace(" ", "")
        BASE_WORDS.add(w_nospace)
        BASE_WORDS.add(w_nospace.lower())
        BASE_WORDS.add(w_nospace.upper())

print(f"Palabras base únicas: {len(BASE_WORDS)}")

# Generación de candidatos con wrappers
ALL_CANDIDATES = set()

# A) Formatos directos y SHA-256
for w in BASE_WORDS:
    b_w = w.encode('utf-8')
    ALL_CANDIDATES.add(b_w)
    # sha256 (shabef)
    h_hex = hashlib.sha256(b_w).hexdigest().encode('utf-8')
    h_raw = hashlib.sha256(b_w).digest()
    ALL_CANDIDATES.add(h_hex)
    ALL_CANDIDATES.add(h_raw)
    
    # H8
    try:
        ALL_CANDIDATES.add(h8_rev(b_w))
        ALL_CANDIDATES.add(h8_rev(h_raw))
    except Exception:
        pass

# B) Wrappers canónicos con 'thispassword' y 'enter' (\n)
# Recordemos: cfob = thispassword, abba2 = enter (\n)
WRAPPERS_PREFIX = [b"thispassword\n", b"thispassword ", b"thispassword", b""]
WRAPPERS_SUFFIX = [b"\nenter", b"\n", b" enter", b""]

for w in list(BASE_WORDS)[:500]: # Top 500 palabras
    b_w = w.encode('utf-8')
    h_hex = hashlib.sha256(b_w).hexdigest().encode('utf-8')
    h_raw = hashlib.sha256(b_w).digest()
    
    for pref in WRAPPERS_PREFIX:
        for suff in WRAPPERS_SUFFIX:
            if pref or suff:
                ALL_CANDIDATES.add(pref + b_w + suff)
                ALL_CANDIDATES.add(pref + h_hex + suff)
                ALL_CANDIDATES.add(pref + h_raw + suff)

# C) Combinaciones Cruzadas: First Hint x Last Command
for fh in VOCAB_FIRST_HINT[:10]:
    for lc in VOCAB_LAST_COMMAND[:10]:
        fh_b = fh.encode('utf-8')
        lc_b = lc.encode('utf-8')
        h_fh = hashlib.sha256(fh_b).hexdigest().encode('utf-8')
        h_lc = hashlib.sha256(lc_b).hexdigest().encode('utf-8')
        
        # shabef first_hint [enter] lc
        ALL_CANDIDATES.add(h_fh + b"\n" + lc_b)
        ALL_CANDIDATES.add(h_fh + b" " + lc_b)
        ALL_CANDIDATES.add(h_fh + lc_b)
        ALL_CANDIDATES.add(b"thispassword\n" + h_fh + b"\n" + lc_b)
        ALL_CANDIDATES.add(b"thispassword\n" + h_fh)
        ALL_CANDIDATES.add(b"thispassword\n" + h_lc)
        ALL_CANDIDATES.add(hashlib.sha256(fh_b + b"\n" + lc_b).hexdigest().encode('utf-8'))
        ALL_CANDIDATES.add(hashlib.sha256(fh_b + b" " + lc_b).hexdigest().encode('utf-8'))

print(f"Total contraseñas candidatas generadas: {len(ALL_CANDIDATES)}")

# 4. Ejecución del asalto
hits = []
total_ops = 0

for pwd in ALL_CANDIDATES:
    for kname, kfunc in [("md5", evp_md5), ("sha256", evp_sha256)]:
        total_ops += 1
        pt, r = try_decrypt(pwd, kname, kfunc)
        if pt:
            hits.append((pwd, kname, r, pt))
            print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT HISTÓRICO EN SALPH_INNER!!! 🔥🔥🔥")
            print(f"  Clave: {pwd[:50]}...")
            print(f"  KDF: {kname} | Ratio imprimible: {r:.2f} | Longitud: {len(pt)}B")
            print(f"  Plaintext:\n{pt.decode('latin1', errors='replace')}\n")

print(f"Operaciones AES evaluadas: {total_ops}")
if not hits:
    print("0 hits legibles con ratio >= 0.70 o len == 64.")
else:
    print(f"¡TOTAL HITS EN SALPH_INNER: {len(hits)}!")

