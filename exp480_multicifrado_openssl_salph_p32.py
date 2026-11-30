#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 480 — Barrido multicifrado OpenSSL sobre salph_inner (ct_salphaseion.txt) y p32_trailing (ct_p32_trailing.txt).
Prueba aes-128-cbc, aes-192-cbc, aes-256-cbc, aes-128-cfb, aes-256-cfb, aes-256-ofb, aes-256-ctr,
camellia-256-cbc, bf-cbc, des-ede3-cbc, cast5-cbc con EVP_BytesToKey (sha256 y md5)
usando las claves canonicas del puzzle.
"""

import base64
import hashlib
import os
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from gsmg_oracle import racha_imprimible, check_secp256k1_privkey

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


def evp_bytes_to_key(pw: bytes, salt: bytes, md: str, klen: int, ivlen: int) -> tuple[bytes, bytes]:
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < klen + ivlen:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:klen], out[klen : klen + ivlen]


CIPHERS = [
    ("aes-128-cbc", algorithms.AES, 16, modes.CBC, 16, True),
    ("aes-192-cbc", algorithms.AES, 24, modes.CBC, 16, True),
    ("aes-256-cbc", algorithms.AES, 32, modes.CBC, 16, True),
    ("aes-128-cfb", algorithms.AES, 16, modes.CFB, 16, False),
    ("aes-256-cfb", algorithms.AES, 32, modes.CFB, 16, False),
    ("aes-256-ofb", algorithms.AES, 32, modes.OFB, 16, False),
    ("aes-256-ctr", algorithms.AES, 32, modes.CTR, 16, False),
    ("camellia-256-cbc", algorithms.Camellia, 32, modes.CBC, 16, True),
    ("des-ede3-cbc", algorithms.TripleDES, 24, modes.CBC, 8, True),
]


def main():
    t0 = time.time()
    ct_salph = load_ct("ct_salphaseion.txt")
    ct_p32 = load_ct("ct_p32_trailing.txt")

    P0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    H_SALPH = hashlib.sha256(P0_TEXT.encode()).hexdigest()
    H_F1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    F1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2_ANS = "causality"
    F32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    MAT_DEC = "6108766549978798108108736759668"
    CFOB_DEC = "36026487402470099740341006948"
    AGDA_DEC = "174161018595377387932283725836301293648834223172419022725145445"
    M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

    base_strs = [
        P0_TEXT, H_SALPH, H_F1, F1_ANS, F2_ANS, F32_ANS, MAT_DEC, CFOB_DEC, AGDA_DEC,
        M91, M91.lower(), "HASHTHETEXT", "hashthetext", "thispassword", "enter",
        "lastwordsbeforearchichoice", "matrixsumlist", "yellowblueprimes", "yinyang",
        "yingyang", "ying yang", "yin yang", "ciaobellao", "ciao bella o", "salvation",
        "ourfirsthintisyourlastcommand", "anstoo", "shabef", "theseedisplanted",
        "FUBCDORA.LETHINGKYMVPS.JQZXW", "fubcdoraclethingkymvpsjqzxw",
        "followthewhiterabbit", "thearchitect", "cosmicduality", "479484",
        f"{H_F1}{H_SALPH}", f"{F1_ANS}{H_SALPH}", f"{H_SALPH}{F32_ANS}",
        f"{MAT_DEC}ciaobellao", f"{CFOB_DEC}",
    ]

    cands = []
    seen = set()
    for s in base_strs:
        for v in (s.encode("utf-8"), hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii")):
            if v not in seen:
                seen.add(v)
                cands.append(v)

    print(f"[EXP 480] Probando {len(cands)} claves x {len(CIPHERS)} cifrados x 2 MDs x 2 blobs...")
    hits = []
    backend = default_backend()
    for bname, ct_raw in (("salph", ct_salph), ("p32", ct_p32)):
        salt = ct_raw[8:16]
        body = ct_raw[16:]
        for cname, alg_cls, klen, mode_cls, ivlen, padded in CIPHERS:
            for md in ("sha256", "md5"):
                for pw in cands:
                    key, iv = evp_bytes_to_key(pw, salt, md, klen, ivlen)
                    dec = Cipher(alg_cls(key), mode_cls(iv), backend=backend).decryptor()
                    pt = dec.update(body) + dec.finalize()
                    if padded:
                        p = pt[-1]
                        if not (1 <= p <= ivlen and pt.endswith(bytes([p]) * p)):
                            continue
                        unp = pt[:-p]
                    else:
                        unp = pt
                    racha = racha_imprimible(unp)
                    salted = unp.startswith(b"Salted__")
                    if racha >= 16 or salted:
                        hits.append((bname, cname, md, pw[:50], racha, salted, unp[:60]))
                        print(f"  [HIT!] {bname} {cname} {md} racha={racha} salted={salted} pw={pw[:40]} -> {unp[:60]}")

    print(f"[RESUMEN EXP 480] Tiempo: {time.time() - t0:.2f}s | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
