#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 498 — Paso 3: Mesa Maestra de Cadenas Emergentes de los ~1,000 Experimentos.
Evalua:
A) Si combinaciones de estas cadenas actuan como CLAVE (Vigenere/Beaufort/Autokey)
   sobre s0_59, faed o tail24 (midiendo IC y palabras inglesas reales).
B) Si combinaciones sintacticas estilo Fase 3 / 3.2 (aBa/aa, connected enf/not enf)
   abren salph, p32_trailing o cosmic en gsmg_oracle.py.
"""

import base64
import hashlib
import itertools
import json
import os
from collections import Counter
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    BLOQUES = json.load(f)
DBBI = BLOQUES["dbbi"]
FAED = BLOQUES["faed"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))
S0_59 = "".join(S0.split("x")[1:])
TAIL24_FAED = FAED[-24:]
RES24_FAED = "".join(chr(((ord(FAED[546 + i]) - ord(DBBI[i % 91])) % 26) + 97) for i in range(24))

# Cadenas emergentes verificadas en los ~1,000 experimentos
WORDS_S0_NATIVE = ["voz", "vic", "youwon", "desk"]
WORDS_S0_MOD9 = ["youwon", "guyto", "quit", "fead", "word", "desk", "seeds", "quick", "seedsquick"]
WORDS_S0_LATTICE = ["rib", "pen", "fee", "hat", "joy", "hurt"]
WORDS_FAED_GEN = ["btc", "estonia", "doha", "lord", "ttr", "rab", "jqzxw", "uicho", "ich", "chou", "yourselfself"]
WORDS_COLOR_PRIMES = [
    "bhgfceebabbbbgaebhhffcci", "bbbbbgaehgbhhfffccecebia",
    "gebcgc", "bbiehf", "geegfb", "behbci",
    "gmgitheilnd", "seedispla",
]
TOKENS_CANON = ["matrixsumlist", "enter", "lastwordsbeforearchichoice", "thispassword", "theseedisplanted", "causality"]

ENGLISH_MARKERS = [
    "the", "and", "that", "have", "with", "this", "from", "they", "would", "there",
    "their", "what", "about", "which", "when", "make", "like", "time", "just", "know",
    "take", "people", "into", "year", "your", "good", "some", "could", "them", "other",
    "than", "then", "now", "look", "only", "come", "over", "think", "also", "back",
    "after", "work", "first", "well", "even", "want", "because", "these", "give", "most",
    "bitcoin", "private", "key", "seed", "matrix", "rabbit", "white", "half", "better",
    "password", "answer", "command", "oracle", "queen", "king", "chess", "board",
]

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def vigenere_dec(ct: str, key: str) -> str:
    return "".join(chr(((ord(ct[i]) - ord(key[i % len(key)])) % 26) + 97) for i in range(len(ct)))

def beaufort_dec(ct: str, key: str) -> str:
    return "".join(chr(((ord(key[i % len(key)]) - ord(ct[i])) % 26) + 97) for i in range(len(ct)))

def autokey_dec(ct: str, key: str) -> str:
    out = []
    kstream = list(key)
    for i, ch in enumerate(ct):
        p = chr(((ord(ch) - ord(kstream[i])) % 26) + 97)
        out.append(p)
        kstream.append(p)
    return "".join(out)

def count_markers(s: str):
    hits = [w for w in ENGLISH_MARKERS if len(w) >= 4 and w in s]
    return hits

def main():
    print("=== EXP 498: PASO 3 — COMBINATORIA DE CADENAS EMERGENTES ===")

    # Parte A: Probar cadenas emergentes y sus concatenaciones como CLAVES sobre S0_59 y FAED
    keys_A = list(dict.fromkeys(
        WORDS_S0_NATIVE + WORDS_S0_MOD9 + WORDS_FAED_GEN + WORDS_COLOR_PRIMES + [
            "vicyouwondesk", "vozvicyouwondesk", "youwondesk", "youwonguyto",
            "youwonguytoquitfeaddeskseedsquick", "youwonguytoquitworddeskseedsquick",
            "feaddesk", "seedsquick", "quitfeaddesk", "btcrab", "rabbtc",
            "estoniabtc", "lordttr", "uichochou", "fubcdoraclethingkymvps",
            "theseedisplanted", "matrixsumlist", "thispassword",
        ]
    ))

    print(f"\n--- Parte A: {len(keys_A)} claves x 3 cifrados (Vig/Beau/Autokey) sobre S0_59, FAED y RES24_FAED ---")
    best_signals = []
    for target_name, target_txt in [("S0_59", S0_59), ("FAED", FAED), ("RES24_FAED", RES24_FAED)]:
        for key in keys_A:
            if not key.isalpha():
                continue
            for mode_name, fn in [("Vig", vigenere_dec), ("Beau", beaufort_dec), ("Auto", autokey_dec)]:
                dec = fn(target_txt, key)
                val_ic = ic(dec)
                mk = count_markers(dec)
                if val_ic >= 0.056 or len(mk) >= 2:
                    best_signals.append((val_ic, len(mk), target_name, mode_name, key, mk, dec[:60]))

    best_signals.sort(reverse=True)
    print(f"Senales encontradas en Parte A (IC>=0.056 o >=2 palabras>=4): {len(best_signals)}")
    for item in best_signals[:15]:
        print(f"  IC={item[0]:.5f} | mk={item[5]} | {item[2]} [{item[3]}] key={item[4]} -> {item[6]}")

    # Parte B: Combinaciones sintacticas estilo Fase 3 / 3.2 (aBa/aa, connected enf/not enf)
    print("\n--- Parte B: Generacion de combinaciones sintacticas (connected enf / not enf, aa / aBa) ---")
    cands_B = []

    # 1. Cadenas de s0 nativo + mod9 en orden de aparicion y pares/trios
    seq_native = ["voz", "vic", "youwon", "desk"]
    seq_mod9 = ["youwon", "guyto", "quit", "fead", "desk", "seeds", "quick"]
    seq_mod9_alt = ["you", "won", "guy", "to", "quit", "fead", "desk", "seeds", "quick"]

    for seq in [seq_native, seq_mod9, seq_mod9_alt]:
        cands_B.append("".join(seq))
        cands_B.append(" ".join(seq))
        cands_B.append("".join(w.capitalize() for w in seq))
        cands_B.append("".join(seq).upper())

    # 2. Pares y trios de cadenas emergentes importantes
    core_tokens = [
        "vic", "youwon", "desk", "quit", "fead", "seedsquick", "seeds", "quick",
        "btc", "estonia", "rab", ".rab", "jqzxw", "..jqzxw", "lord", "ttr",
        "uicho", "yourselfself", "seedispla", "gmgitheilnd",
        "fahtadawazzduhvafzdhezbb", "ibibbibdcbahaidhfahiihic",
        "bhgfceebabbbbgaebhhffcci", "gebcgc", "bbiehf",
    ]
    for a, b in itertools.permutations(core_tokens, 2):
        cands_B.append(a + b)
        cands_B.append(a + " " + b)
        cands_B.append(a + "enter" + b)

    # 3. Combinaciones con las ranuras de SalPhaseIon (thispassword + enter + [cands])
    # y de Cosmic (yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang)
    salph_bases = [
        "youwondesk", "vicyouwondesk", "youwonguytoquitfeaddeskseedsquick",
        "btc", "estonia", "rab", "lord", "seedsquick", "fead", "jqzxw",
        "bhgfceebabbbbgaebhhffcci", "gmgitheilnd", "yourselfself",
    ]
    for s in salph_bases:
        cands_B.append("thispassword" + "enter" + s)
        cands_B.append("thispassword" + s)
        cands_B.append(s + "enter" + "thispassword")
        # Con sha256 antes (shabef)
        h_tp = hashlib.sha256(b"thispassword").hexdigest()
        h_s = hashlib.sha256(s.encode()).hexdigest()
        cands_B.append(h_tp + "enter" + s)
        cands_B.append(h_tp + "enter" + h_s)

    # 4. Combinaciones con las señales de Parte A si hubo alguna
    for item in best_signals[:10]:
        cands_B.append(item[6])

    cands_B = list(dict.fromkeys(cands_B))
    print(f"Total candidatos unicos en Parte B: {len(cands_B)}")

    blob_files = {
        "salph": "ct_salphaseion.txt",
        "p32": "ct_p32_trailing.txt",
        "cosmic": "ct_cosmic.txt",
    }
    blobs = {}
    for bname, fname in blob_files.items():
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0
    for cand in cands_B:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", hashlib.sha256(cand.encode()).hexdigest().encode())]:
            for bname, bdata in blobs.items():
                for md in ("sha256", "md5"):
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(bdata, pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:50]} | {res['tipo']}")
    print(f"Evaluacion oracular Parte B completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
