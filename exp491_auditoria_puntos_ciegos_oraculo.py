#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 491 — Auditoria de puntos ciegos del ejecutor/oraculo sobre salph_inner y p32_trailing:
1. Verifica TODOS los descifrados con padding PKCS#7 valido sin exigir racha_imprimible >= 16,
   buscando zlib/gzip, H8 (bit+byte reverse -> ASCII), o texto corto.
2. Prueba digests adicionales (sha1, sha512) y passphrases con '\n' final (stdin) sobre
   las claves canonicas del puzzle.
"""

import base64
import hashlib
import os
import time
import zlib
from Crypto.Cipher import AES
from gsmg_oracle import racha_imprimible

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = b"".join(f.read().split())
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")


def evp(pw: bytes, salt: bytes, md: str) -> tuple[bytes, bytes]:
    dg = getattr(hashlib, md)
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]


def h8(data: bytes) -> bytes:
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data)[::-1]


def main():
    t0 = time.time()
    P0 = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    H_SALPH = hashlib.sha256(P0.encode()).hexdigest()
    H_F1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2 = "causality"
    F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

    bases = [
        P0, H_SALPH, H_F1, F1, F2, F32, "HASHTHETEXT", "hashthetext",
        "thispassword", "enter", "lastwordsbeforearchichoice", "matrixsumlist",
        "yellowblueprimes", "yinyang", "yingyang", "ciaobellao", "salvation",
        "6108766549978798108108736759668", "36026487402470099740341006948",
        "174161018595377387932283725836301293648834223172419022725145445",
        "ourfirsthintisyourlastcommand", "anstoo", "theseedisplanted",
        f"{H_F1}{H_SALPH}", f"{H_F1}\n{H_SALPH}", f"{H_SALPH}\n{F2}",
        f"{H_SALPH}{F2}", f"{H_SALPH}{F32}", f"{F1}{H_SALPH}",
    ]

    cands: set[bytes] = set()
    for b in bases:
        for s in (b, hashlib.sha256(b.encode()).hexdigest()):
            cands.add(s.encode("utf-8"))
            cands.add((s + "\n").encode("utf-8"))

    print(f"[EXP 491] Auditando {len(cands)} claves x 3 MDs (sha256, sha1, sha512) sin filtro de racha...")
    pad_ok = 0
    real_hits = 0
    for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32)):
        salt, body = ct[8:16], ct[16:]
        for md in ("sha256", "sha1", "sha512"):
            for pw in cands:
                k, iv = evp(pw, salt, md)
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(body)
                p = pt[-1]
                if 1 <= p <= 16 and pt.endswith(bytes([p]) * p):
                    pad_ok += 1
                    unp = pt[:-p]
                    r_raw = racha_imprimible(unp)
                    r_h8 = racha_imprimible(h8(unp))
                    is_zlib = False
                    try:
                        zlib.decompress(unp)
                        is_zlib = True
                    except Exception:
                        pass
                    if r_raw >= 12 or r_h8 >= 12 or is_zlib or unp.startswith(b"Salted__"):
                        real_hits += 1
                        print(f"  [REAL HIT!] {bname} {md} r_raw={r_raw} r_h8={r_h8} zlib={is_zlib} pw={pw[:50]} -> {unp[:60]}")

    print(f"[RESUMEN EXP 491] Tiempo: {time.time() - t0:.2f}s | PKCS#7 validos: {pad_ok} | Hits reales: {real_hits}")


if __name__ == "__main__":
    main()
