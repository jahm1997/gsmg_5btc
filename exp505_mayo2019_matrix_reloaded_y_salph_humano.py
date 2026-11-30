#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 505 — Paso 10:
Pilar 2 del analisis humano de Mayo de 2019 (sin pistas 2020-2026):
1. Frases literales de The Matrix Reloaded (escena del Arquitecto antes de la eleccion /
   'lastwordsbeforearchichoice' y citas de #3390/#8518) + frases de Fase 3.2 antes de 'select'.
2. Combinatoria humana de SalPhaseIon ('thispassword', 'ourfirsthintisyourlastcommand',
   'enter', 'anstoo', 'causality', 'theseedisplanted', 'HASHTHETEXT') incluyendo TitleCase
   tipo SafenetLunaHSM y typos conocidos ('givetit' / 'ciaobellao').
Evaluado en gsmg_oracle.py contra salph, p32 y cosmic.
"""

import base64
import hashlib
import os
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def sha_hex(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

def norm_lower(s: str) -> str:
    return "".join(ch.lower() for ch in s if ch.isalnum())

def norm_title(s: str) -> str:
    return "".join(w.capitalize() for w in s.split() if any(c.isalnum() for c in w))

def main():
    print("=== EXP 505: PASO 10 — HIPOTESIS HUMANA MAYO 2019 (MATRIX RELOADED + SALPHASEION) ===")

    raw_phrases = [
        # Guion real de The Matrix Reloaded (Archi choice)
        "the problem is choice",
        "as you adequately put the problem is choice",
        "the door to your right leads to the source and the salvation of zion the door to your left leads back to the matrix to her and to the end of your species as you adequately put the problem is choice",
        "hope it is the quintessential human delusion simultaneously the source of your greatest strength and your greatest weakness",
        "if i were you i would hope that we dont meet again",
        "we wont",
        "if i were you i would hope that we don't meet again",
        "we won't",
        "there are levels of survival we are prepared to accept",
        "denial is the most predictable of all human responses",
        # Discurso modificado Fase 3.2 (antes de select / despedida)
        "good luck nevertheless i really hope youre the one",
        "good luck nevertheless i really hope youre the one ciao bella o",
        "good luck nevertheless i really hope you're the one",
        "ciao bella o",
        "ciao bella",
        "return to the source codes",
        "reinserting the prime basics",
        "allowing a temporary dissemination of the code you hopefully carry",
        "the extinction of the entireness of yourself",
        "the extinction of the entireness of yourselfself",
        "select from over twenty three ciphers sixteen encryptions and or seven intertwined passwords",
        "that what a wise man above hinted at is worth hundred fourty of the investment",
        "hundred fourty",
        # SalPhaseIon literales 2019
        "follow the white rabbit",
        "followthewhiterabbit",
        "followthewhiterabbitentercausality",
        "theseedisplanted",
        "causality",
        "thematrixhasyou",
        "hashthetext",
        "HASHTHETEXT",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "jacquefrescogivetitjustonesecondheisenbergsuncertaintyprinciple",
    ]

    variants = []
    for p in raw_phrases:
        variants.append(p)
        variants.append(norm_lower(p))
        variants.append(norm_lower(p).upper())
        variants.append(norm_title(p))

    # Combinaciones duales SalPhaseIon: [first_hint] + enter + [anstoo] y shabef
    first_hints = [
        "followthewhiterabbit", "FollowTheWhiteRabbit",
        "theseedisplanted", "TheSeedIsPlanted",
        "hashthetext", "HASHTHETEXT",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "causality", "Causality",
        "theproblemischoice", "TheProblemIsChoice",
        "wewont", "WeWont",
        "ciaobellao", "CiaoBellaO",
    ]
    anstoo_cands = [
        "causality", "thematrixhasyou", "theproblemischoice", "wewont",
        "ciaobellao", "youwon", "youwondesk", "salvation", "zion",
        "theseedisplanted", "matrixsumlist", "lastwordsbeforearchichoice",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "hopeitisthequintessentialhumandelusionsimultaneouslythesourceofyourgreateststrengthandyourgreatestweakness",
    ]

    for fh in first_hints:
        h_fh = sha_hex(fh)
        for ans in anstoo_cands:
            h_ans = sha_hex(ans)
            for sep in ("enter", "", " ", "\n"):
                variants.extend([
                    fh + sep + ans,
                    h_fh + sep + ans,
                    fh + sep + h_ans,
                    h_fh + sep + h_ans,
                ])

    variants = list(dict.fromkeys(variants))
    print(f"Total candidatos unicos Mayo 2019: {len(variants)}")

    blobs = {}
    for bname, fname in [("salph", "ct_salphaseion.txt"), ("p32", "ct_p32_trailing.txt"), ("cosmic", "ct_cosmic.txt")]:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0
    for cand in variants:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", sha_hex(cand).encode())]:
            for bname, bdata in blobs.items():
                for md in ("sha256", "md5"):
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(bdata, pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:60]} | {res['tipo']}")
    print(f"Evaluacion oracular completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
