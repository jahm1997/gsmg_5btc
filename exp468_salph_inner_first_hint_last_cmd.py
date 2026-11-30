#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 468 — Ataque 1-por-1 sobre salph_inner (ct_salphaseion.txt)
Lectura literal de la sintaxis del autor:
  cfob (thispassword) + shabef (sha256) + ourfirsthintisyourlastcommand
  + [base64 part 1] + abba2 (enter) + [base64 part 2] + shabef anstoo

Prueba sistematicamente:
1. "our first hint" x "your last command" x "ans too" (con sha256 hex, raw digest, doble sha256)
2. Separadores reales de "enter": "", "\n", "\r\n", " ", "enter"
3. Variantes de "first hint" (hash #225 5ac40783..., texto Fase 1, Fase 0, Fase 2, Fase 3, Fase 3.2)
4. Variantes de "last command" (HASHTHETEXT, 89727c59..., openssl, sha256, ciaobellao, M91, etc.)
5. Regla H8 (bit-reverse + byte-reverse) sobre candidatos.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    raw = f.read().strip()
CT_SALPH = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_transform(data: bytes) -> bytes:
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def main():
    t0 = time.time()

    H_F1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    H_F2 = "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"
    H_F3 = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
    H_F32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
    H_SALPH_URL = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

    F1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2_ANS = "causality"
    F32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

    first_hints = [
        H_F1,
        F1_ANS,
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "HASHTHETEXT",
        "hashthetext",
        H_SALPH_URL,
        F2_ANS,
        H_F2,
    ]

    last_cmds = [
        H_F1,
        H_SALPH_URL,
        "HASHTHETEXT",
        "hashthetext",
        "sha256",
        "shabef",
        "openssl",
        "enter",
        "ciaobellao",
        "ciao bella o",
        F32_ANS,
        H_F32,
        H_F3,
        M91,
        M91.lower(),
    ]

    ans_toos = [
        "",
        F1_ANS,
        F2_ANS,
        F32_ANS,
        "ciaobellao",
        "theone",
        "neo",
        "salvation",
        "yinyang",
        "yingyang",
        H_F1,
        H_SALPH_URL,
        H_F32,
        "6108766549978798108108736759668",
        "479484",
    ]

    seps = ["", "\n", "\r\n", " ", "enter"]

    cands: set[bytes] = set()

    def add_cand(s: str):
        b = s.encode("utf-8")
        cands.add(b)
        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        cands.add(hashlib.sha256(b).digest())
        if len(b) <= 130:
            hb = h8_transform(b)
            cands.add(hb)
            cands.add(hashlib.sha256(hb).hexdigest().encode("ascii"))

    # 1. Combinaciones directas: first_hint + sep + last_cmd (+ sep + ans_too)
    for fh in first_hints:
        add_cand(fh)
        for lc in last_cmds:
            for sep in seps:
                s2 = f"{fh}{sep}{lc}"
                add_cand(s2)
                # tambien sha256(fh) + sep + sha256(lc)
                if len(fh) != 64:
                    add_cand(f"{sha256_hex(fh)}{sep}{lc}")
                if len(lc) != 64:
                    add_cand(f"{fh}{sep}{sha256_hex(lc)}")
                if len(fh) != 64 and len(lc) != 64:
                    add_cand(f"{sha256_hex(fh)}{sep}{sha256_hex(lc)}")

    # 2. Con anstoo (shabef anstoo = sha256(ans) tambien!)
    for fh in (H_F1, F1_ANS, "theseedisplanted", H_SALPH_URL, "HASHTHETEXT"):
        for lc in (H_SALPH_URL, "HASHTHETEXT", "ciaobellao", F32_ANS, H_F32, ""):
            for ans in ans_toos:
                if not ans:
                    continue
                for sep in ("", "\n", " "):
                    base = f"{fh}{sep}{lc}" if lc else fh
                    add_cand(f"{base}{sep}{ans}")
                    if len(ans) != 64:
                        add_cand(f"{base}{sep}{sha256_hex(ans)}")
                    # orden inverso: ans + base
                    add_cand(f"{ans}{sep}{base}")
                    if len(ans) != 64:
                        add_cand(f"{sha256_hex(ans)}{sep}{base}")

    print(f"[EXP 468] Evaluando {len(cands)} candidatos unicos sobre ct_salphaseion.txt (sha256 + md5)...")
    hits = []
    for cand in cands:
        for md in ("sha256", "md5"):
            res = evaluar_candidato_aes(CT_SALPH, cand, md=md)
            if res is not None:
                hits.append((md, cand[:80], res))
                print(f"  [HIT!] md={md} cand={cand[:80]} -> {res['tipo']} | {res['pt'][:80]}")

    print(f"[RESUMEN EXP 468] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
