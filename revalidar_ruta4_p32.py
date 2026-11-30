#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REVALIDACIÓN RUTA #4 (MAPA_GSMG #p32 — ct_p32_trailing):
Re-evalúa con gsmg_oracle.py los candidatos de Exp 343, Exp 382, Exp 397 y Exp 166
sobre ct_p32_trailing.txt (80B, salt b45a5e3d827593ca) con SHA256 y MD5.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    raw = f.read().strip()
CT_P32 = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw

cands: set[bytes] = set()

def add_variants(s: str):
    for v in (
        s,
        s.lower(),
        s.upper(),
        s.replace(" ", ""),
        s.replace(" ", "").lower(),
        s.replace(".", "").replace(",", "").replace("'", "").replace(" ", "").lower(),
    ):
        b = v.encode("utf-8", errors="ignore")
        cands.add(b)
        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        cands.add(hashlib.sha256(b).digest())

# 1. Tokens canonicos F1 -> F3.2 (Exp 343 / Exp 382)
f1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
f2 = "causality"
f3_full = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
f3_short = "causalitySafenetLunaHSM11110"
f32_pw = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
f32_sha = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUTHINKITISANDITISNOTSOJUSTKEEPON"
m91_fixed = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUYHINKITISANDITISNOTSOJUSTKEEPON"
m91_vic = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
h897 = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

canon = [
    f1, f2, f3_full, f3_short, f32_pw, f32_sha, m91, m91_fixed, m91_vic, h897,
    f1 + f2, f1 + f2 + f3_full, f1 + f2 + f3_short,
    f1 + f2 + f3_full + f32_pw, f1 + f2 + f3_short + f32_pw,
    f1 + f2 + f3_full + f32_sha, f32_pw + m91, f32_sha + m91,
    f32_pw + h897, m91 + h897, m91_vic + h897,
    "137,-42", "-42,137", "137-42", "ciaobellao", "ciaobella", "thearchitect",
    "THEMATRIXHASYOU", "thematrixhasyou", "cp1141", "ibm1141", "1141",
    "twentythreecipherssixteenencryptionssevenintertwinedpasswordsbruteforcingmightberequired",
    "yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthispuzzle",
    "the system is worth hundred fourty of the investment",
    "worth hundred fourty of the investment",
    "hundred fourty", "hundred forty", "144, b = 12", "144, b=12", "144", "b=12",
    "One for one, four for one.", "One for one, four for one",
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "FUBCDORA.LETHINGKYMVPS.JQZXW", "FUBCDORALETHINGKYMVPSJQZXW",
    "THEMATRIXHASYOUciaobellao", "FUBCDORALETHINGKYMVPSJQZXWciaobellao",
    "144ciaobellao", "b=12ciaobellao", "Oneforonefourforoneciaobellao",
    "Why am I here?", "Wake up, you", "Wake up, Neo", "Follow the white rabbit",
    "I've designed you a beautiful strategic position. One for one, four for one.",
    "you have no control", "the problem is choice", "moment of truth",
    "lastwordsbeforearchichoice", "thispassword", "HASHTHETEXT", "matrixsumlist",
]

for t in canon:
    add_variants(t)

t0 = time.time()
ops = 0
pkcs7_rand = 0
hits = []

for cand in cands:
    for md in ("sha256", "md5"):
        ops += 1
        res = evaluar_candidato_aes(CT_P32, cand, md=md)
        if res is not None:
            if res.get("pkcs7"):
                pkcs7_rand += 1
            if res.get("valido"):
                hits.append((md, cand, res))
                print(f"[HIT!] ({md}) pw={cand[:50]!r} -> {res}")

elapsed = time.time() - t0
print(f"Revalidacion Ruta #4 (p32) completada en {elapsed:.2f}s")
print(f"Candidatos unicos: {len(cands)} | Ops AES: {ops} | PKCS7 aleatorios: {pkcs7_rand} | Hits validos (gsmg_oracle): {len(hits)}")
