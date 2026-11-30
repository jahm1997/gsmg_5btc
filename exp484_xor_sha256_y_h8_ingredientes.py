#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 484 — Angulos 2 y 3:
1. XOR de digests SHA-256 (32 bytes crudos y hex) entre (first_hint / last_cmd) y (anstoo)
   sobre salph_inner y p32_trailing.
2. Transformacion H8 (bit-reverse + byte-reverse) aplicada individualmente y en conjunto a
   yellowblueprimes, matrixsumlist (6108766549978798108108736759668) y lastwordsbeforearchichoice / ciaobellao
   sobre salph_inner, p32_trailing y cosmic.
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


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8(data: bytes) -> bytes:
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def main():
    t0 = time.time()
    P0 = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2 = "causality"
    F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    MAT = "6108766549978798108108736759668"
    CFOB = "36026487402470099740341006948"
    AGDA = "174161018595377387932283725836301293648834223172419022725145445"

    items = [
        P0, "theseedisplanted", "gsmg.io/theseedisplanted", F1, F2, F32,
        "HASHTHETEXT", "hashthetext", "warninglogiccanyoudigit", "WARNING LOGIC CAN YOU DIG IT",
        "followthewhiterabbit", "Follow the white rabbit", "thispassword", "enter",
        "lastwordsbeforearchichoice", "matrixsumlist", "yellowblueprimes",
        "ciaobellao", "salvation", "yinyang", "yingyang", "theone",
        MAT, CFOB, AGDA, "157143", "143157", "7624", "2476", "8686", "159",
        "ourfirsthintisyourlastcommand", "anstoo",
    ]

    cands: set[bytes] = set()
    digests = {s: hashlib.sha256(s.encode("utf-8")).digest() for s in items}

    # 1. XOR de digests SHA-256
    for a in items:
        da = digests[a]
        for b in items:
            if a == b:
                continue
            x = xor_bytes(da, digests[b])
            cands.add(x)
            cands.add(x.hex().encode("ascii"))
            cands.add(h8(x))
            cands.add(h8(x).hex().encode("ascii"))

    # 2. H8 sobre piezas individuales y combinaciones de 3 ingredientes
    yb_vals = ["157143", "143157", "7624", "2476", "smoeese.l", "yellowblueprimes", "159", "915", "24"]
    lw_vals = ["ciaobellao", "lastwordsbeforearchichoice", "ireallyhopeyouretheone", "theone"]
    for yb in yb_vals:
        for lw in lw_vals:
            for sep in ("", " ", "\n"):
                s = f"{yb}{sep}{MAT}{sep}{lw}".encode("utf-8")
                cands.add(s)
                cands.add(h8(s))
                cands.add(hashlib.sha256(h8(s)).hexdigest().encode("ascii"))
                # H8 por pieza
                p_h8 = h8(yb.encode()) + sep.encode() + h8(MAT.encode()) + sep.encode() + h8(lw.encode())
                cands.add(p_h8)
                cands.add(hashlib.sha256(p_h8).hexdigest().encode("ascii"))

    print(f"[EXP 484] Evaluando {len(cands)} candidatos unicos sobre salph, p32 y cosmic (sha256 + md5)...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 484] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
