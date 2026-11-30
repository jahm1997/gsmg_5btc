"""
Experimento 18: salph_inner - El oráculo más pequeño y directo del endgame
========================================================================
salph_inner tiene solo 80 bytes. Es el candado intermedio de SalPhaseIon.
El texto circundante dice:
'shabefourfirsthintisyourlastcommand'
'shabef' = SHA256.
El poema:
'Roses are White but often Red.'
'Yellow has a number and so does Blue.'
'Go back to the first puzzle piece without further ado.'
'It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.'
'Hush hush.'

Probamos candidatos directos y sha256 contra salph_inner.
"""
import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# salph_inner reensamblado (80 bytes ciphertext)
# U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ
CT_SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")

salt = CT_SALPH[8:16]
enc = CT_SALPH[16:]

def evp(pw: bytes, md: str):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.new(md, prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def try_salph(label: str, pw: bytes):
    for md in ("md5", "sha256"):
        key, iv = evp(pw, md)
        dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
        pt = dec.update(enc) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            body = pt[:-pad]
            pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
            if pr > 0.75:
                print(f"\n★★★★★ ¡DESCIFRADO SALPH_INNER! ★★★★★")
                print(f"Password: {label} (md={md})")
                print(f"Contenido: {body.decode('utf-8', 'replace')}")
                return True
    return False

# Base candidates
words = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "enter", "thispassword", "theone", "ciaobella", "ciaobellao",
    "hush hush", "Hush hush", "hushhush", "HushHush", "Hush hush.",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "rabbitsnest", "rabbit nest", "rabbits nest",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "theseedisplanted", "gsmg.io/theseedisplanted",
    "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice", "yinyang",
    "519", "23711131723", "143", "157", "24", "76", "100",
    "143157", "157143", "2476", "7624",
    "610876654997879", "8108108736759668",
    "610876665997879", "8108108737859668",
    "fefefe", "104", "101010", "42",
]

print("Probando salph_inner con palabras y frases clave...")
found = False
for w in words:
    # Raw
    if try_salph(f"RAW:{w}", w.encode("utf-8")):
        found = True; break
    # SHA-256
    h = hashlib.sha256(w.encode("utf-8")).digest()
    if try_salph(f"SHA256_RAW:{w}", h):
        found = True; break
    # SHA-256 hex
    h_hex = hashlib.sha256(w.encode("utf-8")).hexdigest()
    if try_salph(f"SHA256_HEX:{w}", h_hex.encode("utf-8")):
        found = True; break

if not found:
    print("No abrió con candidatos inmediatos. Probando combinaciones de poema...")
    poem_phrases = [
        "Roses are White but often Red.",
        "Yellow has a number and so does Blue.",
        "Go back to the first puzzle piece without further ado.",
        "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
        "Roses are White but often Red. Yellow has a number and so does Blue.",
        "Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    ]
    for p in poem_phrases:
        for norm in (p, p.lower(), p.replace(" ", ""), p.lower().replace(" ", "").replace(".", "").replace(",", "")):
            if try_salph(f"POEM:{norm}", norm.encode("utf-8")):
                found = True; break
            h = hashlib.sha256(norm.encode("utf-8")).hexdigest()
            if try_salph(f"POEM_HEX:{norm}", h.encode("utf-8")):
                found = True; break
        if found: break

if not found:
    print("Salph_inner sigue cerrado. Todo documentado limpiamente.")

