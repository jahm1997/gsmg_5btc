#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 489 — Patron linguistico real del autor (como 4How so mate -> HSM y /(aBa, connected enf)):
Prueba acronimos/iniciales, mayusculas exactas (case-sensitive) y separadores reales ('', '\n', ' ')
de las piezas de Fase 0, Fase 1, Fase 2, Fase 3, Fase 3.2 y SalPhaseIon sobre salph, p32 y cosmic.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")
CT_COSMIC = load_ct("ct_cosmic.txt")


def initials(phrase: str) -> str:
    return "".join(w[0] for w in phrase.split() if w)


def main():
    t0 = time.time()

    phrases = [
        "Nice to see you around! Good luck little bunny hunter ;)",
        "Nice to see you around Good luck little bunny hunter",
        "WARNING LOGIC CAN YOU DIG IT",
        "Follow the white rabbit",
        "the flower blossoms through what seems to be a concrete surface",
        "Choice is an illusion created between those with power and those without",
        "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
        "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
        "RETURN TO THE SOURCE CODES",
        "REINSERTING THE PRIME BASICS",
        "BRUTE FORCING MIGHT BE REQUIRED",
        "CIAO BELLA O",
        "our first hint is your last command",
        "yellow blue primes matrix sum list last words before archi choice yin yang",
        "we wont give away the password",
        "its in front of your eyes but youre not seeing it",
        "very last step is a true giveaway promised",
        "Roses are White but often Red Yellow has a number and so does Blue Go back to the first puzzle piece without further ado",
    ]

    singles = [
        "WLCYDI", "wlcyid", "ofhiylc", "OFHIYLC", "RTSC", "RPB", "CBO",
        "TheWarning", "TheWarningInnerMix", "LogicTheWarning", "Logic",
        "TheMatrixReloaded", "TheArchitect", "SalPhaseIon", "CosmicDuality",
        "FollowTheWhiteRabbit", "WhiteRabbit", "LittleBunnyHunter",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "HASHTHETEXT", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
    ]

    cands: set[bytes] = set()
    for p in phrases:
        for v in (p, p.replace(" ", ""), initials(p), initials(p).lower(), initials(p).upper()):
            cands.add(v.encode("utf-8"))
            cands.add(hashlib.sha256(v.encode("utf-8")).hexdigest().encode("ascii"))

    for s in singles:
        cands.add(s.encode("utf-8"))
        cands.add(hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii"))

    # Cruces exactos con newline (\n = enter) entre los 2 shabef
    left = [
        hashlib.sha256(b"GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe").hexdigest(),
        hashlib.sha256(b"theflowerblossomsthroughwhatseemstobeaconcretesurface").hexdigest(),
        hashlib.sha256(b"HASHTHETEXT").hexdigest(),
        hashlib.sha256(b"WARNING LOGIC CAN YOU DIG IT").hexdigest(),
        hashlib.sha256(b"Follow the white rabbit").hexdigest(),
    ]
    right = [
        hashlib.sha256(b"causality").hexdigest(),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest(),
        hashlib.sha256(b"ciaobellao").hexdigest(),
        hashlib.sha256(b"thispassword").hexdigest(),
        hashlib.sha256(b"6108766549978798108108736759668").hexdigest(),
    ]
    for l in left:
        for r in right:
            for sep in ("", "\n", "\r\n", " "):
                combo = f"{l}{sep}{r}"
                cands.add(combo.encode("utf-8"))
                cands.add(hashlib.sha256(combo.encode("utf-8")).hexdigest().encode("ascii"))

    print(f"[EXP 489] Evaluando {len(cands)} candidatos de acronimos y mayusculas exactas sobre salph, p32 y cosmic...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 489] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
