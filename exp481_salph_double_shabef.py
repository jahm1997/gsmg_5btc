#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 481 — Auditoria de la combinacion faltante en EXP 468 para salph_inner:
  shabef (ourfirsthintisyourlastcommand) + [enter] + shabef (anstoo)
donde AMBOS lados estan hasheados con sha256:
  sha256(fh) + sep + sha256(ans)
  sha256(fh + sep + lc) + sep + sha256(ans)
  y sha256() del resultado completo.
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


def h256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    t0 = time.time()
    P0 = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2 = "causality"
    F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

    fhs = [
        P0,
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "https://gsmg.io/theseedisplanted",
        F1,
        F2,
        F32,
        "HASHTHETEXT",
        "hashthetext",
        "followthewhiterabbit",
        "Follow the white rabbit",
        "6108766549978798108108736759668",
        "ourfirsthintisyourlastcommand",
    ]
    lcs = [
        "",
        P0,
        "HASHTHETEXT",
        "hashthetext",
        F32,
        "enter",
        "sha256",
        "openssl",
        "ciaobellao",
    ]
    anss = [
        P0,
        F1,
        F2,
        F32,
        "ciaobellao",
        "salvation",
        "yinyang",
        "yingyang",
        "theone",
        "neo",
        "thispassword",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "enter",
        "6108766549978798108108736759668",
        "36026487402470099740341006948",
        "174161018595377387932283725836301293648834223172419022725145445",
        "anstoo",
    ]

    seps = ["", "\n", " ", "enter"]
    cands: set[bytes] = set()

    for fh in fhs:
        for lc in lcs:
            base = fh if not lc else f"{fh}{lc}"
            hb = h256(base)
            for ans in anss:
                ha = h256(ans)
                for sep in seps:
                    s1 = f"{hb}{sep}{ha}"
                    cands.add(s1.encode("ascii"))
                    cands.add(h256(s1).encode("ascii"))
                    if lc:
                        s2 = f"{h256(fh + sep + lc)}{sep}{ha}"
                        cands.add(s2.encode("ascii"))
                        cands.add(h256(s2).encode("ascii"))

    print(f"[EXP 481] Evaluando {len(cands)} candidatos unicos sobre salph y p32 (sha256 + md5)...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:80], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:80]} -> {res['tipo']} | {res['pt'][:80]}")

    print(f"[RESUMEN EXP 481] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
