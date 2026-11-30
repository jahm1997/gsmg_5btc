#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 192: EL ROL DE 'ENTER' - SALTOS DE LINEA, PIPES, PROMPTS
Y COMBINACIONES CON THISPASSWORD Y MATRIXSUMLIST.
"""
import hashlib, base64
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

print("Oraculos cargados correctamente.")

candidates_raw_bytes = set()

# Componentes fundamentales
p_this = "thispassword"
p_last = "lastwordsbeforearchichoice"
p_matrix = "matrixsumlist"
p_hint = "ourfirsthintisyourlastcommand"
p_hint_spaces = "our first hint is your last command"
p_first_hint_val = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
p_first_hint_hash = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"

# 1. 'enter' como acción / texto literal en inglés
action_phrases = [
    "enter", "ENTER",
    "enter thispassword", "enter this password", "enter this_password",
    "enter password", "enter aes-256-cbc decryption password:",
    "enter decryption password:", "enter password:",
    "enterlastwordsbeforearchichoice", "enter lastwordsbeforearchichoice",
    "enter last words before archi choice",
    "enter matrixsumlist", "entermatrixsumlist",
    "enter matrix sum list",
    "matrixsumlist enter", "matrixsumlistenter",
    "matrixsumlist enter lastwordsbeforearchichoice",
    "matrixsumlist enter thispassword",
    "matrixsumlist enter lastwordsbeforearchichoice thispassword",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "enter thispassword matrixsumlist",
    "enter our first hint is your last command",
    "enter anstoo", "enter ans too"
]

for ap in action_phrases:
    candidates_raw_bytes.add(ap.encode())
    candidates_raw_bytes.add(hashlib.sha256(ap.encode()).hexdigest().encode())
    candidates_raw_bytes.add(hashlib.sha256(ap.encode()).digest())

# 2. 'enter' como pulsación de tecla Enter / Return (\n y \r\n)
words_to_combine = [
    p_this, p_last, p_matrix, p_hint,
    p_first_hint_val, p_first_hint_hash,
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
]

# Probar palabras individuales con newline al final (como cuando se hace echo con enter)
for w in words_to_combine:
    candidates_raw_bytes.add(f"{w}\n".encode())
    candidates_raw_bytes.add(f"{w}\r\n".encode())
    # sha256 con el newline incluido (error clásico de echo en bash)
    candidates_raw_bytes.add(hashlib.sha256(f"{w}\n".encode()).hexdigest().encode())
    candidates_raw_bytes.add(hashlib.sha256(f"{w}\r\n".encode()).hexdigest().encode())

# Combinaciones de 2 y 3 palabras unidas por \n o \r\n
for sep in ["\n", "\r\n", " "]:
    # matrixsumlist + lastwords + thispassword
    combo1 = f"{p_matrix}{sep}{p_last}{sep}{p_this}"
    combo2 = f"{p_last}{sep}{p_this}"
    combo3 = f"{p_matrix}{sep}{p_this}"
    combo4 = f"{p_hint}{sep}{p_this}"
    combo5 = f"{p_this}{sep}{p_last}"
    
    for c in [combo1, combo2, combo3, combo4, combo5]:
        candidates_raw_bytes.add(c.encode())
        candidates_raw_bytes.add(f"{c}{sep}".encode())
        candidates_raw_bytes.add(hashlib.sha256(c.encode()).hexdigest().encode())
        candidates_raw_bytes.add(hashlib.sha256(f"{c}{sep}".encode()).hexdigest().encode())

# 3. matrixsumlist con los números reales ingresados con ENTER
# Filas y columnas de la matriz
row_sums = "610876654997879"
col_sums = "8108108736759668"
matrix_num_variants = [
    row_sums, col_sums,
    f"{row_sums}{col_sums}",
    f"{row_sums} {col_sums}",
    f"{row_sums}\n{col_sums}",
    f"{row_sums}\r\n{col_sums}",
    "6,10,8,7,6,6,5,4,9,9,7,8,7,9",
    "8,10,8,10,8,7,3,6,7,5,9,6,6,8"
]

for mv in matrix_num_variants:
    candidates_raw_bytes.add(mv.encode())
    candidates_raw_bytes.add(f"{mv}\n".encode())
    candidates_raw_bytes.add(hashlib.sha256(mv.encode()).hexdigest().encode())
    # Combinado con thispassword
    candidates_raw_bytes.add(f"{mv}\n{p_this}".encode())
    candidates_raw_bytes.add(f"{mv} {p_this}".encode())
    candidates_raw_bytes.add(f"{p_this}\n{mv}".encode())

# 4. 'anstoo' y respuestas
answers = [
    "ans", "anstoo", "ans too", "answer", "answertoo", "answer too",
    "yinyang", "yingyang", "yin yang", "salvation", "42", "choice", "trinity"
]
for ans in answers:
    candidates_raw_bytes.add(ans.encode())
    candidates_raw_bytes.add(hashlib.sha256(ans.encode()).hexdigest().encode())
    candidates_raw_bytes.add(f"{ans}\n".encode())
    # shabef anstoo = sha256(ans)
    ans_hash = hashlib.sha256(ans.encode()).hexdigest()
    candidates_raw_bytes.add(f"{p_this}{ans_hash}".encode())
    candidates_raw_bytes.add(f"{p_this}\n{ans_hash}".encode())

print(f"Total candidatos de 'enter' / newline generados: {len(candidates_raw_bytes)}")

hits = 0
for pw_bytes in candidates_raw_bytes:
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                key, iv = evp_bytes(pw_bytes, salt, md)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_bytes)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable_ratio = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable_ratio >= 0.70:
                        print(f"\n[★★★ HIT VERIFICADO ★★★]")
                        print(f"Oraculo: {oname} | KDF: {md} | Password (repr): {repr(pw_bytes[:60])}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 192. Hits verificados: {hits}")

