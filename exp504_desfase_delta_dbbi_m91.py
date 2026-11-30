#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 504 — Paso 9:
Verifica la fisica del desfase Delta entre dbbi y M91:
  D(Delta)[k] = (dbbi[k] - M91[k + Delta]) mod 26
para Delta in [-13 .. +13] a lo largo de los tramos 0..20, 27..70 y 75..90,
asi como ventanas deslizantes y borrados/zero-out en posiciones primas o por letra.
"""

import json
import os
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
assert len(DBBI) == 91 and len(M91) == 91

# Diccionario compacto de palabras inglesas de >=4 letras para detectar senal real
COMMON_WORDS_4 = {
    "that", "with", "this", "from", "they", "have", "were", "been", "their", "what",
    "when", "your", "more", "will", "there", "about", "which", "would", "make", "like",
    "time", "just", "know", "take", "into", "year", "good", "some", "could", "them",
    "other", "than", "then", "look", "only", "come", "over", "think", "also", "back",
    "after", "work", "first", "well", "even", "want", "because", "these", "give", "most",
    "youwon", "desk", "quit", "fead", "faed", "seeds", "quick", "seed", "keys", "key",
    "half", "better", "funds", "live", "priv", "private", "crack", "manage", "case",
    "matrix", "rabbit", "white", "yellow", "blue", "prime", "primes", "zero", "zeroed",
    "enter", "word", "words", "last", "first", "hint", "command", "pass", "password",
    "answer", "choice", "archi", "yin", "yang", "yinyang", "hope", "ciao", "bella",
    "find", "code", "codes", "source", "return", "true", "step", "very", "name",
    "open", "lock", "door", "left", "right", "save", "zion", "salvation", "here",
    "look", "eyes", "front", "wait", "time", "next", "phase", "done", "hard", "easy",
    "help", "need", "mine", "ours", "real", "only", "game", "play", "over", "head",
    "mind", "note", "read", "line", "page", "text", "hash", "salt", "four", "five",
}

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def find_words(s: str):
    hits = []
    for w in COMMON_WORDS_4:
        pos = s.find(w)
        if pos != -1:
            hits.append((pos, w))
    return sorted(hits)

def main():
    print("=== EXP 504: PASO 9 — MATRIZ DE DESFASES D(Delta) = (dbbi[k] - M91[k+Delta]) mod 26 ===")
    print("Tramos clave en Delta=0: 0..20 (antes youwon), 21..26 (youwon), 27..70 (entre youwon y desk), 71..74 (desk), 75..90 (cola)\n")

    print("--- 1. Barrido Delta in [-13 .. +13] (tramo completo y tramo central 27..70) ---")
    for delta in range(-13, 14):
        chars = []
        for k in range(91):
            mk = k + delta
            if 0 <= mk < 91:
                chars.append(chr(((ord(DBBI[k]) - ord(M91[mk])) % 26) + 97))
            else:
                chars.append(".")
        full = "".join(chars)
        mid = full[27:71]
        head = full[0:21]
        tail = full[75:91]
        w_full = find_words(full)
        ic_mid = ic(mid.replace(".", ""))
        ic_full = ic(full.replace(".", ""))
        marker = " <<<" if (w_full or ic_mid >= 0.055 or delta == 0) else ""
        print(f"D={delta:+3d} | IC_full={ic_full:.4f} IC_mid={ic_mid:.4f} | mid[27:71]={mid} | words={w_full}{marker}")

    print("\n--- 2. Barrido inverso (M91[k+Delta] - dbbi[k]) mod 26 para Delta in [-13 .. +13] ---")
    for delta in range(-13, 14):
        chars = []
        for k in range(91):
            mk = k + delta
            if 0 <= mk < 91:
                chars.append(chr(((ord(M91[mk]) - ord(DBBI[k])) % 26) + 97))
            else:
                chars.append(".")
        full = "".join(chars)
        mid = full[27:71]
        w_full = find_words(full)
        ic_mid = ic(mid.replace(".", ""))
        if w_full or ic_mid >= 0.055 or delta in (-2, -1, 0, 1, 2):
            print(f"INV D={delta:+3d} | IC_mid={ic_mid:.4f} | mid[27:71]={mid} | words={w_full}")

    print("\n--- 3. Alineamiento si dbbi tuvo 'zero-out' (0) o borrado en indices primos / por letra ---")
    def is_prime(n):
        return n >= 2 and all(n % d != 0 for d in range(2, int(n**0.5) + 1))

    # Si en dbbi se insertaron o quitaron caracteres respecto a M91, probar:
    # A) M91 sin posiciones primas vs dbbi
    m91_noprime = "".join(M91[i] for i in range(91) if not is_prime(i))
    dbbi_noprime = "".join(DBBI[i] for i in range(91) if not is_prime(i))
    # B) dbbi sin 'c' (83) vs M91[:83] y M91[-83:]
    dbbi_noc = DBBI.replace("c", "")
    # C) dbbi sin 'b' (66) vs M91[:66] y M91[-66:]
    dbbi_nob = DBBI.replace("b", "")

    for label, a, b in [
        ("dbbi_noc vs M91[:83]", dbbi_noc, M91[:83]),
        ("dbbi_noc vs M91[-83:]", dbbi_noc, M91[-83:]),
        ("dbbi_nob vs M91[:66]", dbbi_nob, M91[:66]),
        ("dbbi_nob vs M91[-66:]", dbbi_nob, M91[-66:]),
        ("dbbi[:67] vs m91_noprime", DBBI[:67], m91_noprime),
        ("dbbi_noprime vs M91[:67]", dbbi_noprime, M91[:67]),
    ]:
        diff = "".join(chr(((ord(a[i]) - ord(b[i])) % 26) + 97) for i in range(len(a)))
        print(f"  {label}: IC={ic(diff):.5f} words={find_words(diff)} -> {diff}")

if __name__ == "__main__":
    main()
