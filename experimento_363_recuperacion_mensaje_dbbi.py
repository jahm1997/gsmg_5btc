#!/usr/bin/env python3
"""
Experimento 363 — Decodificación Léxica de DBBI contra M91 (Posiciones 0..90).

Objetivo:
Reconstruir el mensaje completo en inglés oculto en dbbi mediante desdoblamiento mod 9:
  (dbbi[k] + {0, 9, 18} - M91[k]) mod 26
Sabemos con certeza:
- Pos 1, 4, 21: 'v', 'i', 'c'
- Pos 22..32: 'youwonguyto' ("YOU WON GUY TO")
- Pos 81..89: 'seedsquick' ("SEEDS QUICK")

Este script:
1. Carga un diccionario exhaustivo de palabras en inglés (BIP-39 + palabras del puzzle + top 10,000 en inglés).
2. Para cada posición k in [0..90], extrae las 2-3 opciones de letras.
3. Realiza búsqueda de caminos de palabras continuas (Word Segmentation DFS/Beam Search).
4. Prueba cada candidato a frase completa contra los candados AES:
   - salph_inner (ct_salphaseion.txt)
   - ct_p32_trailing.txt
   - ct_cosmic.txt
"""

import os
import sys
import math
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

assert len(M91) == 91
assert len(DBBI) == 91

# Cargar candados
def load_ct(filepath):
    import base64
    raw = open(filepath, 'rb').read().strip()
    if not raw.startswith(b'Salted__'):
        blob = base64.b64decode(raw)
    else:
        blob = raw
    return blob[8:16], blob[16:]

salt_salph, ct_salph = load_ct('puzzles/gsmg_5btc/ct_salphaseion.txt')
salt_p32, ct_p32 = load_ct('puzzles/gsmg_5btc/ct_p32_trailing.txt')
salt_cosmic, ct_cosmic = load_ct('puzzles/gsmg_5btc/ct_cosmic.txt')

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def try_aes(pw: str, salt: bytes, ct: bytes, min_streak=24):
    for enc in (pw.encode('utf-8'), hashlib.sha256(pw.encode('utf-8')).hexdigest().encode('ascii'), hashlib.sha256(pw.encode('utf-8')).digest()):
        k, iv = evp_bytes_to_key(enc, salt)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        # Check printable streak
        streak = 0
        max_streak = 0
        for b in pt:
            if 32 <= b <= 126 or b in (9, 10, 13):
                streak += 1
                if streak > max_streak:
                    max_streak = streak
            else:
                streak = 0
        if max_streak >= min_streak:
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                return True, pt[:-pad], max_streak, enc
    return False, None, 0, None

# Opciones por posición (0..90)
pos_options = []
for k in range(91):
    m = ord(M91[k]) - ord('A')
    d = ord(DBBI[k]) - ord('a')
    opts = []
    for add in (0, 9, 18):
        if d + add < 26:
            p = (d + add - m) % 26
            opts.append(chr(p + ord('a')))
    pos_options.append(sorted(list(set(opts))))

print("=" * 80)
print("EXPERIMENTO 363 — DECODIFICACIÓN LÉXICA DE DBBI (POS 0..90)")
print("=" * 80)
print("Resumen de opciones por posición:")
for start_idx in range(0, 91, 10):
    chunk_opts = ["".join(pos_options[k]) for k in range(start_idx, min(start_idx + 10, 91))]
    print(f"Pos {start_idx:02d}-{min(start_idx+9, 90):02d}: " + " ".join(f"[{o}]" for o in chunk_opts))

# Cargar palabras de BIP39 y vocabulario común
vocab = set()
if os.path.exists('bip39_english.txt'):
    for w in open('bip39_english.txt').read().split():
        if len(w) >= 2:
            vocab.add(w.lower())

puzzle_words = [
    "you", "won", "guy", "to", "find", "the", "seeds", "quick", "seed", "planted",
    "half", "better", "private", "key", "keys", "live", "funds", "need", "also",
    "cipher", "ciphers", "enter", "matrix", "sum", "list", "words", "choice", "archi",
    "door", "doors", "first", "part", "think", "keep", "crack", "belong", "source",
    "codes", "code", "prime", "basics", "select", "note", "actual", "brute", "force",
    "good", "luck", "hope", "one", "ciao", "bella", "warning", "logic", "dig", "it",
    "flower", "blossom", "concrete", "surface", "heisenberg", "uncertainty", "fresco",
    "give", "just", "second", "yellow", "blue", "primes", "yin", "yang", "zeroed",
    "out", "open", "pass", "password", "secret", "answer", "command", "hint", "last",
    "take", "make", "true", "giveaway", "promised", "front", "eyes", "seeing", "see",
    "look", "read", "reach", "next", "step", "stepis", "solve", "day", "hours", "max",
    "wallet", "address", "bitcoin", "claim", "prize", "split", "cash", "coin", "mine",
    "congrats", "congratulations", "finish", "done", "winner", "well", "done"
]
for w in puzzle_words:
    vocab.add(w.lower())

# Buscar todas las palabras válidas que se pueden formar empezando en cada posición k
words_at_pos = [[] for _ in range(91)]

for k in range(91):
    # Probar longitudes de 2 a 15
    for length in range(2, 16):
        if k + length > 91:
            break
        # Si el número de combinaciones de letras para este tramo es razonable
        combos = [""]
        for idx in range(k, k + length):
            combos = [c + opt for c in combos for opt in pos_options[idx]]
            if len(combos) > 2000:
                break
        for c in combos:
            if c in vocab:
                words_at_pos[k].append((length, c))

print("\nPalabras identificadas en posiciones clave:")
for k in range(91):
    if words_at_pos[k]:
        w_strs = [w for _, w in words_at_pos[k]]
        if any(w in puzzle_words for w in w_strs):
            print(f"Pos {k:02d}: {', '.join(w_strs[:8])}")

# Ahora realicemos una búsqueda exhaustiva de segmentación de oraciones desde k=0 a k=91
# usando programación dinámica sobre los caminos que conectan palabras consecutivas
reachable = {0: [([], 0)]} # pos -> list of (word_list, total_chars)

for k in range(91):
    if k not in reachable:
        continue
    current_paths = reachable[k]
    # Limitar caminos para evitar explosión
    if len(current_paths) > 200:
        current_paths.sort(key=lambda x: len(x[0]), reverse=True)
        current_paths = current_paths[:200]
    
    for length, word in words_at_pos[k]:
        nxt = k + length
        if nxt not in reachable:
            reachable[nxt] = []
        for p, score in current_paths:
            reachable[nxt].append((p + [word], score + len(word)))

print(f"\n¿Se alcanza la posición 91 conectando palabras completas?: {91 in reachable}")
if 91 in reachable:
    print(f"Caminos completos encontrados hasta pos 91: {len(reachable[91])}")
    for idx, (path, score) in enumerate(reachable[91][:15], 1):
        sentence = " ".join(path)
        print(f"  {idx}. {sentence}")
        # Probar contra oráculos AES
        for target_name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32_trailing", salt_p32, ct_p32), ("ct_cosmic", salt_cosmic, ct_cosmic)]:
            for variant in (sentence, sentence.replace(" ", ""), sentence.upper(), sentence.upper().replace(" ", "")):
                hit, pt, streak, enc = try_aes(variant, salt, ct)
                if hit:
                    print(f"  >>> ¡¡¡HIT AES EN {target_name}!!! Clave: '{variant}' -> PT: {pt}")

# Si no llega exactamente a 91 (por haber conectores de 1 letra como 'a', 'i', o números),
# permitimos saltos de 1 letra y evaluamos el mejor encaje
print("\nBúsqueda con comodines de 1 letra (conectores 'a', 'i', etc.):")
dp_fuzzy = {0: [([], 0)]}
for k in range(91):
    if k not in dp_fuzzy:
        continue
    paths = dp_fuzzy[k]
    if len(paths) > 100:
        paths.sort(key=lambda x: x[1], reverse=True)
        paths = paths[:100]
    # Probar palabras conocidas
    for length, word in words_at_pos[k]:
        nxt = k + length
        if nxt not in dp_fuzzy:
            dp_fuzzy[nxt] = []
        for p, score in paths:
            dp_fuzzy[nxt].append((p + [word], score + len(word) * 2))
    # Probar 1 letra individual de pos_options[k]
    for opt in pos_options[k]:
        nxt = k + 1
        if nxt not in dp_fuzzy:
            dp_fuzzy[nxt] = []
        for p, score in paths:
            # Penalizar letra suelta a menos que sea 'a' o 'i'
            bonus = 1 if opt in ('a', 'i') else -2
            dp_fuzzy[nxt].append((p + [opt], score + bonus))

if 91 in dp_fuzzy:
    print(f"Caminos fuzzy completos a pos 91: {len(dp_fuzzy[91])}")
    dp_fuzzy[91].sort(key=lambda x: x[1], reverse=True)
    for idx, (path, score) in enumerate(dp_fuzzy[91][:20], 1):
        sentence = " ".join(path)
        print(f"  {idx}. (Score {score:03d}): {sentence}")
        for target_name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32_trailing", salt_p32, ct_p32), ("ct_cosmic", salt_cosmic, ct_cosmic)]:
            for variant in (sentence, sentence.replace(" ", ""), sentence.upper(), sentence.upper().replace(" ", "")):
                hit, pt, streak, enc = try_aes(variant, salt, ct)
                if hit:
                    print(f"  >>> ¡¡¡HIT AES EN {target_name}!!! Clave: '{variant}' -> PT: {pt}")

print("\n" + "=" * 80)
print("FIN EXPERIMENTO 363")
print("=" * 80)

