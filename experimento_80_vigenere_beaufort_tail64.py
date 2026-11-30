# -*- coding: utf-8 -*-
"""
Experimento 80: Cifrados clasicos (Vigenere, Beaufort, Cesar) sobre tail_64 (64 chars)
utilizando las llaves canonicas del puzzle GSMG:
- THEMATRIXHASYOU, FUBCDORA, LUCY, BETTERHALF, GSMG, WHITE RABBIT, CIAOBELLA, etc.
"""
from pathlib import Path

TAIL_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
PREFIX_21 = "vozijbdtiqbrgveomznbc"

KEYS = [
    "THEMATRIXHASYOU", "THEMATRIX", "MATRIX", "FUBCDORA", "FUBCD",
    "LUCY", "BETTERHALF", "HALF", "GSMG", "WHITERABBIT", "RABBIT",
    "CIAOBELLA", "CIAOBELLAO", "THEONE", "NEO", "TRINITY", "ALICE",
    "CAUSALITY", "ORWELL", "DOUBLETHINK", "ROOM101", "PURPLEPILL",
    "JACQUEFRESCO", "HEISENBERG", "FREEWILL", "SALPHASEION", "SALVATION",
    "VIC", "YOUWON", "ARCHITECT", "SOURCECODES", "PRIMEBASICS",
]

def vigenere_dec(ct, key):
    res = []
    k_len = len(key)
    for i, c in enumerate(ct):
        shift = ord(key[i % k_len].lower()) - ord('a')
        p = (ord(c) - ord('a') - shift) % 26
        res.append(chr(p + ord('a')))
    return "".join(res)

def beaufort_dec(ct, key):
    # Plain = (Key - Cipher) mod 26
    res = []
    k_len = len(key)
    for i, c in enumerate(ct):
        k_val = ord(key[i % k_len].lower()) - ord('a')
        c_val = ord(c) - ord('a')
        p = (k_val - c_val) % 26
        res.append(chr(p + ord('a')))
    return "".join(res)

# Cargar un diccionario basico de ingles para puntuar
common_words = {"the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from", "they", "say", "her", "she", "will", "one", "all", "would", "there", "their", "what", "out", "about", "who", "get", "which", "go", "me", "when", "make", "can", "like", "time", "no", "just", "him", "know", "take", "people", "into", "year", "your", "good", "some", "could", "them", "see", "other", "than", "then", "now", "look", "only", "come", "its", "over", "think", "also", "back", "after", "use", "two", "how", "our", "work", "first", "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most", "us", "key", "half", "lucy", "btc", "coin", "matrix", "door"}

print("=== BUSQUEDA DE INGLES EN TAIL_64 BAJO VIGENERE Y BEAUFORT ===")
candidates_found = []
for k in KEYS:
    for mode, fn in [("Vigenere", vigenere_dec), ("Beaufort", beaufort_dec)]:
        pt = fn(TAIL_64, k)
        # Contar palabras de 3+ letras
        score = sum(1 for w in common_words if w in pt)
        if score >= 3:
            print(f"[{mode} | Key={k}] Score={score}: {pt}")
            candidates_found.append((pt, k, mode))

# Y sobre Cesar 1..25
print("=== CESAR SHIFTS 1..25 ===")
for shift in range(1, 26):
    pt = "".join(chr((ord(c) - ord('a') - shift) % 26 + ord('a')) for c in TAIL_64)
    score = sum(1 for w in common_words if w in pt)
    if score >= 3:
        print(f"[Cesar shift={shift}] Score={score}: {pt}")

