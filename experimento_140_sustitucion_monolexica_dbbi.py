#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 140: Análisis Criptoanalítico de Sustitución Monoalfabética sobre los 84 Tokens de dbbi
Probando la hipótesis de que Token '2' (20 veces, 23.8%) o Token '5' (18 veces, 21.4%) sea el delimitador de espacio ' '.
"""
import string
from collections import Counter
import hashlib, base64
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

tokens = ['42', '2', '9', '2', '6', '2', '8', '3', '3', '2', '5', '2', '7', '9', '8', '12', '5', '2', '5', '9', '8', '2', '5', '7', '7', '5', '7', '5', '2', '5', '2', '2', '7', '5', '8', '8', '5', '2', '8', '8', '6', '2', '12', '6', '48', '2', '5', '6', '6', '3', '42', '2', '6', '3', '3', '3', '7', '2', '6', '2', '5', '5', '7', '7', '5', '3', '2', '5', '43', '9', '2', '6', '2', '6', '6', '7', '9', '7', '2', '5', '5', '5', '12', '5']

# Mapear los 11 tokens a letras mayúsculas compactas A..K para análisis criptoanalítico estándar
unique_tokens = ['2', '5', '6', '7', '8', '3', '9', '12', '42', '48', '43']
compact_map = {t: chr(ord('A') + i) for i, t in enumerate(unique_tokens)}
ciphertext_compact = "".join(compact_map[t] for t in tokens)

print(f"Texto cifrado compacto (84 simbolos, 11 letras A..K):\n{ciphertext_compact}\n")

# Si A ('2') es el espacio:
words_if_A_space = ciphertext_compact.split('A')
print(f"Total palabras si '2' es espacio: {len(words_if_A_space)}")
print("Palabras (patrones):", words_if_A_space)

# Analizar las palabras:
# Palabra con 33 (F F): E F F
# Palabras de 1 letra: I ('42'), G ('9'), C ('6'), B ('5')
print("\nLetras de 1 simbolo (candidatas a 'I' o 'A'):")
one_char_tokens = [w for w in words_if_A_space if len(w) == 1]
print("Tokens de 1 simbolo:", one_char_tokens)

# Palabras de 3 letras con doble letra al final (E F F):
# E = '8', F = '3'
double_end_words = ["SEE", "ALL", "TOO", "OFF", "ILL", "ADD", "BEE", "ODD", "EGG"]

# Evaluemos asignaciones donde:
# A = ' ' (espacio)
# F = 'L' y E = 'A' (ALL) o F = 'E' y E = 'S' (SEE) o F = 'O' y E = 'T' (TOO)
candidates = set()

# Asignaciones hipotéticas lógicas:
test_configs = [
    # Config 1: A=' ', B='E', C='O', D='T', E='A', F='L', G='I', H='N', I='S', J='H', K='R'
    {'A': ' ', 'B': 'E', 'C': 'O', 'D': 'T', 'E': 'A', 'F': 'L', 'G': 'I', 'H': 'N', 'I': 'S', 'J': 'H', 'K': 'R'},
    # Config 2: A=' ', B='T', C='A', D='O', E='S', F='E', G='I', H='N', I='H', J='R', K='D'
    {'A': ' ', 'B': 'T', 'C': 'A', 'D': 'O', 'E': 'S', 'F': 'E', 'G': 'I', 'H': 'N', 'I': 'H', 'J': 'R', 'K': 'D'},
    # Config 3: A=' ', B='I', C='A', D='E', E='T', F='O', G='U', H='R', I='H', J='F', K='W'
    {'A': ' ', 'B': 'I', 'C': 'A', 'D': 'E', 'E': 'T', 'F': 'O', 'G': 'U', 'H': 'R', 'I': 'H', 'J': 'F', 'K': 'W'},
    # Config 4: A='E', B=' ' (B es el espacio)
    {'B': ' ', 'A': 'E', 'C': 'T', 'D': 'A', 'E': 'O', 'F': 'N', 'G': 'I', 'H': 'S', 'I': 'R', 'J': 'H', 'K': 'L'},
]

for idx, cfg in enumerate(test_configs):
    dec = "".join(cfg.get(ch, '?') for ch in ciphertext_compact)
    candidates.add(dec)
    candidates.add(dec.strip())
    candidates.add(dec.replace(" ", ""))
    candidates.add(hashlib.sha256(dec.encode()).hexdigest())
    candidates.add(hashlib.sha256(dec.strip().encode()).hexdigest())
    candidates.add(hashlib.sha256(dec.replace(" ", "").encode()).hexdigest())
    print(f"Config {idx+1} decodificado: {dec}")

print(f"\nTotal candidatos generados en Exp 140: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT VERIFICADO EN {tname} ({md}) ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext: {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 140 finalizado. Total hits: {hits}")

