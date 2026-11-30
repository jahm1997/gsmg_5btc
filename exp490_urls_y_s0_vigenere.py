#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 490 — Dos angulos nuevos sin probar:
1. URLs completas de todas las fases (https://gsmg.io/... y gsmg.io/...) + sus SHA-256
   cruzados con shabef/enter/anstoo sobre salph, p32 y cosmic.
2. Vigenere y Beaufort sobre s0 = (dbbi - M91) mod 26 usando las claves del puzzle,
   mas lectura por columnas (13x7 y 7x13) buscando palabras inglesas de 4+ letras.
"""

import base64
import hashlib
import json
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr((ord(d) - 97 - (ord(m) - 97)) % 26 + 97) for d, m in zip(DBBI, M91))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")
CT_COSMIC = load_ct("ct_cosmic.txt")


def h256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    t0 = time.time()

    urls = [
        "https://gsmg.io/puzzle",
        "gsmg.io/puzzle",
        "https://gsmg.io/theseedisplanted",
        "gsmg.io/theseedisplanted",
        "https://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
        "gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
        "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
        "https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "/phase1verification",
    ]

    cands: set[bytes] = set()
    for u in urls:
        cands.add(u.encode("utf-8"))
        cands.add(h256(u).encode("ascii"))
    for u1 in urls:
        for u2 in urls:
            for sep in ("", "\n", " "):
                combo = f"{u1}{sep}{u2}"
                cands.add(combo.encode("utf-8"))
                cands.add(h256(combo).encode("ascii"))
                hc = f"{h256(u1)}{sep}{h256(u2)}"
                cands.add(hc.encode("ascii"))
                cands.add(h256(hc).encode("ascii"))

    print(f"[EXP 490] Evaluando {len(cands)} candidatos de URLs completas sobre salph, p32 y cosmic...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    # 2. Vigenere / Beaufort sobre s0 + lectura por columnas
    keys = [
        "thematrixhasyou", "causality", "salvation", "yinyang", "yingyang",
        "matrixsumlist", "thispassword", "enter", "ciaobellao", "whiterabbit",
        "thearchitect", "cosmicduality", "fubcdoralethingkymvpsjqzxw",
        "theseedisplanted", "hashthetext", "salphaseion",
    ]
    words = {"youwon", "desk", "the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from", "they", "say", "her", "she", "will", "one", "all", "would", "there", "their", "what", "out", "about", "who", "get", "which", "when", "make", "can", "like", "time", "just", "know", "take", "into", "year", "your", "good", "some", "could", "them", "see", "other", "than", "then", "now", "look", "only", "come", "its", "over", "think", "also", "back", "after", "use", "two", "how", "our", "work", "first", "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most", "yin", "yang", "prime", "zero", "seed", "door", "key", "pass", "word", "code", "lock", "open"}
    long_words = {w for w in words if len(w) >= 4}

    print("\n[2. VIGENERE / BEAUFORT SOBRE s0 + COLUMNAS 13x7 / 7x13]")
    variants = [("s0_raw", S0)]
    variants.append(("s0_col_13x7", "".join(S0[r * 7 + c] for c in range(7) for r in range(13))))
    variants.append(("s0_col_7x13", "".join(S0[r * 13 + c] for c in range(13) for r in range(7))))
    for vname, txt in variants:
        wh = [w for w in long_words if w in txt]
        if wh:
            print(f"  {vname}: hits={wh}")
        for k in keys:
            vig = "".join(chr((ord(txt[i]) - 97 - (ord(k[i % len(k)]) - 97)) % 26 + 97) for i in range(91))
            bea = "".join(chr((ord(k[i % len(k)]) - 97 - (ord(txt[i]) - 97)) % 26 + 97) for i in range(91))
            for mode, res_s in (("vig", vig), ("bea", bea)):
                wh2 = [w for w in long_words if w in res_s]
                if len(wh2) >= 2:
                    print(f"  {vname} {mode} k={k}: hits={wh2} -> {res_s}")

    print(f"\n[RESUMEN EXP 490] Tiempo: {time.time() - t0:.2f}s | AES hits: {len(hits)}")


if __name__ == "__main__":
    main()
