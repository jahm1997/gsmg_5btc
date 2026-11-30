#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 476 — Prueba de la cita EXACTA de Fase 3.2 ("as wide as the first one seen")
y el tablero 2x14 (28 = 2*14) de FUBCDORA.LETHINGKYMVPS.JQZXW sobre ct_p32_trailing.txt
(corrigiendo el error de revalidar_ruta4_p32.py que decia "as wide as the universe").
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BLOBS = {}
for name, fname in [
    ("p32", "ct_p32_trailing.txt"),
    ("salph", "ct_salphaseion.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    with open(os.path.join(BASE_DIR, fname), "rb") as f:
        raw = f.read().strip()
        if not raw.startswith(b"Salted__"):
            raw = base64.b64decode(raw)
        BLOBS[name] = raw

VIC_DIGITS = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
ALPHA28_DOT = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ALPHA28_SLASH = "FUBCDORA.LETHINGKYMVPS/JQZXW"
ALPHA26 = "FUBCDORALETHINGKYMVPSJQZXW"


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_transform(data: bytes) -> bytes:
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def main():
    t0 = time.time()
    cands: set[bytes] = set()

    def add_str(s: str):
        for v in (
            s,
            s.lower(),
            s.upper(),
            s.replace(" ", ""),
            s.replace(" ", "").lower(),
            "".join(ch for ch in s.lower() if ch.isalnum()),
        ):
            b = v.encode("utf-8")
            cands.add(b)
            cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            cands.add(hashlib.sha256(b).digest())
            if len(b) <= 160:
                hb = h8_transform(b)
                cands.add(hb)
                cands.add(hashlib.sha256(hb).hexdigest().encode("ascii"))

    # 1. Cita exacta de Fase 3.2 (corrigiendo "universe" -> "first one seen")
    q1 = "Raising the stakes without extra chances of winning."
    q2 = "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
    q_full = f"{q1} {q2}"
    for q in (q1, q2, q_full, q2[:-1], q_full[:-1]):
        add_str(q)

    # 2. Tablero 2x14 de ALPHA28 (lectura por columnas, snake, inverso)
    for alpha in (ALPHA28_DOT, ALPHA28_SLASH):
        r0, r1 = alpha[:14], alpha[14:]
        cols_2x14 = "".join(r0[c] + r1[c] for c in range(14))
        cols_rev = "".join(r1[c] + r0[c] for c in range(14))
        snake_2x14 = r0 + r1[::-1]
        for s in (alpha, cols_2x14, cols_rev, snake_2x14, r0, r1):
            add_str(s)

    # 3. Combinaciones con VIC_DIGITS, M91, ciaobellao, 14, 14x14, 196, 104
    for base in (VIC_DIGITS, M91, M91.lower(), "ciaobellao", "14", "14x14", "196", "104", "140"):
        add_str(base)
        for alpha in (ALPHA28_DOT, ALPHA26, q2, q_full):
            add_str(f"{alpha}{base}")
            add_str(f"{base}{alpha}")

    # 4. Pares de M91 + frase de Fase 3.2 + Fase 3.2 password
    f32_pw = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    add_str(f"{f32_pw}{M91}")
    add_str(f"{M91}{f32_pw}")
    add_str(f"{M91.lower()}ciaobellao")
    add_str(f"ciaobellao{M91.lower()}")
    add_str(f"{VIC_DIGITS}{M91}")

    print(f"[EXP 476] Evaluando {len(cands)} candidatos sobre 3 blobs x 2 MDs...")
    hits = []
    for cand in cands:
        for bname, braw in BLOBS.items():
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(braw, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:80], res))
                    print(f"  [HIT!] blob={bname} md={md} cand={cand[:80]} -> {res['tipo']}")

    print(f"[RESUMEN EXP 476] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
