#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 478 — Auditoria de salph_inner, p32_trailing y cosmic con literales faltantes de Fase 0/1/3.2
y soporte OpenSSL -pbkdf2 (HMAC-SHA256, 10000 iteraciones) ademas de EVP_BytesToKey (sha256/md5).

En EXP 468 faltaron literales clave del puzzle:
- GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe (texto de Fase 0 que fue HASHTHETEXT)
- thispassword, lastwordsbeforearchichoice, matrixsumlist, enter, ourfirsthintisyourlastcommand, anstoo
- 36026487402470099740341006948 (cfob decimal), 174161018595377387932283725836301293648834223172419022725145445 (agda decimal)
- Comandos reales (echo -n ... | sha256sum, openssl ...) y frases previas a la eleccion del Arquitecto.
"""

import base64
import hashlib
import os
import time
from Crypto.Cipher import AES
from gsmg_oracle import evaluar_candidato_aes, racha_imprimible, check_secp256k1_privkey

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")
CT_COSMIC = load_ct("ct_cosmic.txt")


def eval_pbkdf2(ct_raw: bytes, pwd: bytes, iters: int = 10000) -> dict | None:
    if not ct_raw.startswith(b"Salted__"):
        return None
    salt = ct_raw[8:16]
    body = ct_raw[16:]
    dk = hashlib.pbkdf2_hmac("sha256", pwd, salt, iters, dklen=48)
    key, iv = dk[:32], dk[32:48]
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(body)
    pad = pt[-1]
    if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
        unp = pt[:-pad]
        racha = racha_imprimible(unp)
        secp = check_secp256k1_privkey(unp)
        if racha >= 16 or secp:
            return {"tipo": "PBKDF2_HIT", "pt": unp, "racha": racha, "secp": secp}
    return None


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    t0 = time.time()

    P0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    H_SALPH = sha256_hex(P0_TEXT)  # 89727c59...6a32
    H_F1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    F1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2_ANS = "causality"
    F32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    CFOB_DEC = "36026487402470099740341006948"
    AGDA_DEC = "174161018595377387932283725836301293648834223172419022725145445"
    MAT_DEC = "6108766549978798108108736759668"

    singles = [
        P0_TEXT,
        P0_TEXT.lower(),
        "thispassword",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "enter",
        "ourfirsthintisyourlastcommand",
        "anstoo",
        "shabef",
        "shabefourfirsthintisyourlastcommand",
        "shabefanstoo",
        CFOB_DEC,
        AGDA_DEC,
        MAT_DEC,
        "followthewhiterabbit",
        "Follow the white rabbit",
        "NicetoseeyouaroundGoodlucklittlebunnyhunter",
        "Good luck little bunny hunter",
        "there are two doors",
        "therearetwodoors",
        "the door to your right",
        "the door to your left",
        "pleaseifyoufindawaytocompletethelastpartofthepuzzletaketheprivatekeyyouveearnedit",
        "thefunctionoftheyouisnowtoreturntothesourcecodes",
        "ireallyhopeyouretheone",
        "ireallyhopeyouretheoneciaobellao",
        "theone",
        "salvation",
        "yingyang",
        "ying yang",
        "yinyang",
        "yin yang",
        "cosmicduality",
        "cosmic duality",
        "echo -n GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe | sha256sum",
        "sha256sum",
        "HASHTHETEXT",
        "hashthetext",
    ]

    cands: set[bytes] = set()
    for s in singles:
        cands.add(s.encode("utf-8"))
        cands.add(sha256_hex(s).encode("ascii"))
        cands.add(hashlib.sha256(s.encode("utf-8")).digest())

    # Pares clave con P0_TEXT, H_SALPH, H_F1, F1_ANS, F32_ANS, enter, anstoo
    lhs = [P0_TEXT, H_SALPH, H_F1, F1_ANS, "theseedisplanted", "HASHTHETEXT", "thispassword"]
    rhs = [P0_TEXT, H_SALPH, H_F1, F1_ANS, F32_ANS, "enter", "anstoo", "ciaobellao", "salvation", "theone"]
    for a in lhs:
        for b in rhs:
            for sep in ("", "\n", " "):
                combo = f"{a}{sep}{b}"
                cands.add(combo.encode("utf-8"))
                cands.add(sha256_hex(combo).encode("ascii"))
                if len(a) != 64:
                    cands.add(f"{sha256_hex(a)}{sep}{b}".encode("utf-8"))
                if len(b) != 64:
                    cands.add(f"{a}{sep}{sha256_hex(b)}".encode("utf-8"))

    print(f"[EXP 478] Candidatos unicos: {len(cands)} | Evaluando EVP (sha256+md5) en 3 blobs + PBKDF2 en salph/p32...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, f"evp-{md}", cand[:80], res))
                    print(f"  [HIT!] {bname} evp-{md} cand={cand[:80]} -> {res['tipo']} | {res['pt'][:80]}")

    # PBKDF2 solo sobre los 38 singles (+ sus sha256 hex) para no tardar
    pbk_cands = []
    for s in singles:
        pbk_cands.append(s.encode("utf-8"))
        pbk_cands.append(sha256_hex(s).encode("ascii"))
    for cand in pbk_cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32)):
            res = eval_pbkdf2(ct, cand)
            if res is not None:
                hits.append((bname, "pbkdf2", cand[:80], res))
                print(f"  [HIT PBKDF2!] {bname} cand={cand[:80]} -> {res['pt'][:80]}")

    print(f"[RESUMEN EXP 478] Tiempo: {time.time() - t0:.2f}s | EVP cands: {len(cands)} | PBKDF2 cands: {len(pbk_cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
