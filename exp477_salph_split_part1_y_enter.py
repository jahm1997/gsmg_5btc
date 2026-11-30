#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 477 — Nuevo angulo sobre salph_inner (O2: posicion de empalme de 'enter'):
1. Probar la primera mitad de salph_inner (48 bytes: Salted__ + salt + 32B CT) POR SEPARADO
   por si 'enter' separa dos blobs o termina el primero.
2. Probar la segunda mitad (48 bytes) con el mismo header Salted__ + salt.
3. Probar PBKDF2-HMAC-SHA256 (10,000 iters, OpenSSL 1.1.1+) sobre las claves canonicas de SalPhaseIon.
"""

import base64
import hashlib
import os
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from gsmg_oracle import evaluar_candidato_aes, unpad_pkcs7, racha_imprimible, check_secp256k1_privkey

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

B64_PART1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
B64_PART2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

CT_FULL = base64.b64decode(B64_PART1 + B64_PART2)
CT_P1 = base64.b64decode(B64_PART1)  # 48 bytes exactos!
CT_P2_SALTED = CT_P1[:16] + base64.b64decode(B64_PART2)  # 16 + 48 = 64 bytes


def pbkdf2_eval(ct_raw: bytes, pw: bytes, iters: int = 10000):
    salt = ct_raw[8:16]
    dk = hashlib.pbkdf2_hmac("sha256", pw, salt, iters, dklen=48)
    key, iv = dk[:32], dk[32:48]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    pt_nopad = dec.update(ct_raw[16:])
    pt_unpad = unpad_pkcs7(pt_nopad)
    if pt_unpad and racha_imprimible(pt_unpad) >= 20:
        return ("PBKDF2_ASCII", pt_unpad)
    if racha_imprimible(pt_nopad) >= 24:
        return ("PBKDF2_NOPAD", pt_nopad)
    if pt_unpad and len(pt_unpad) >= 32:
        for off in range(len(pt_unpad) - 31):
            ok, w = check_secp256k1_privkey(pt_unpad[off : off + 32])
            if ok:
                return (f"PBKDF2_SECP_{w}", pt_unpad)
    return None


def main():
    t0 = time.time()
    H_F1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    H_SALPH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
    H_F32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

    base_words = [
        "thispassword", "enter", "shabef", "anstoo", "shabefanstoo",
        "ourfirsthintisyourlastcommand", "our first hint is your last command",
        "HASHTHETEXT", "hashthetext", H_F1, H_SALPH, H_F32,
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "theseedisplanted", "causality", "ciaobellao", "theone", "salvation",
        "yinyang", "yingyang", "matrixsumlist", "lastwordsbeforearchichoice",
        "yellowblueprimes", "479484", "6108766549978798108108736759668",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "48", "64", "40", "104", "163", "140",
    ]

    cands: set[bytes] = set()
    for w in base_words:
        b = w.encode("utf-8")
        cands.add(b)
        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        cands.add(hashlib.sha256(b).digest())

    # Pares clave
    for a in (H_F1, H_SALPH, "HASHTHETEXT", "thispassword", "ciaobellao", "theflowerblossomsthroughwhatseemstobeaconcretesurface"):
        for b in ("HASHTHETEXT", H_SALPH, "enter", "anstoo", "ciaobellao", "salvation", "yinyang", "yingyang"):
            for sep in ("", "\n", " "):
                s = f"{a}{sep}{b}"
                bs = s.encode("utf-8")
                cands.add(bs)
                cands.add(hashlib.sha256(bs).hexdigest().encode("ascii"))

    print(f"[EXP 477] Evaluando {len(cands)} candidatos sobre CT_P1 (48B) y CT_P2_SALTED (64B)...")
    hits = []
    for cand in cands:
        for bname, braw in (("CT_P1_48B", CT_P1), ("CT_P2_SALTED", CT_P2_SALTED)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(braw, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} md={md} cand={cand[:60]} -> {res['tipo']}")

    print(f"[EXP 477] Evaluando PBKDF2-SHA256 (10,000 iters) sobre {len(base_words)} bases en CT_FULL...")
    for w in base_words:
        for pw in (w.encode("utf-8"), hashlib.sha256(w.encode("utf-8")).hexdigest().encode("ascii")):
            res = pbkdf2_eval(CT_FULL, pw)
            if res is not None:
                hits.append(("CT_FULL_PBKDF2", "pbkdf2", w, res))
                print(f"  [HIT PBKDF2!] w={w} -> {res}")

    print(f"[RESUMEN EXP 477] Tiempo: {time.time() - t0:.2f}s | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
