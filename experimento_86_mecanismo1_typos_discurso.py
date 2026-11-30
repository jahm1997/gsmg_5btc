# -*- coding: utf-8 -*-
"""
Experimento 86: Mecanismo 1 - El 'Error' Deliberado y los Typos del Discurso del Arquitecto
Evaluacion profunda de:
1. Letras intrusas exactas: 'u' (fourty), 'i' (waisting), 'c' (prices), 'h' (throphies), 'o' (ciaobellao)
2. Permutaciones: uicho, ichu, uich, chou, etc.
3. Valores numericos: u=21, i=9, c=3, h=8, o=0/15 -> 21938, 219380
4. Palabras con typos combinadas: waistingpricesthrophies, fourtywaistingpricesthrophies
5. Anomalías de repeticion: youyou, yourselfself, theyou
Probado contra salph_inner, p32_trailing, urlblob y cosmic.
"""
import base64
import hashlib
from itertools import permutations, product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_str = set()
hits = 0

def check_decrypt(pwb: bytes, label: str):
    global hits
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡BINGO ENCONTRADO!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto Descifrado ({len(body)} B): {body[:150]}")
                    hits += 1

def try_candidate(s: str, label: str):
    if not s or s in tested_str: return
    tested_str.add(s)
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")

# 1. Permutaciones de las letras intrusas: u, i, c, h, o
typo_chars = ['u', 'i', 'c', 'h', 'o']
for r in range(2, 6):
    for p in permutations(typo_chars, r):
        s_p = "".join(p)
        try_candidate(s_p, f"typos_r{r}")
        try_candidate(s_p.upper(), f"typos_r{r}_up")

# 2. Las palabras que contienen los typos
typo_words = [
    "waisting", "prices", "throphies", "fourty", "ciaobellao",
    "waistingpricesthrophies",
    "waisting prices throphies",
    "waisting prices and throphies",
    "fourtywaistingpricesthrophies",
    "fourty waisting prices throphies",
    "fourty waisting prices and throphies",
    "waistingpricesthrophieslikethis",
    "worthlesspricesandthrophieslikethis",
    "worthlesspricesandthrophies",
    "hundredfourty",
    "hundred fourty",
    "worthhundredfourty",
    "worthhundredfourtyoftheinvestment",
    "worth hundred fourty of the investment",
]
for tw in typo_words:
    try_candidate(tw, "typo_words")
    try_candidate(tw.upper(), "typo_words_up")
    try_candidate(tw.title(), "typo_words_title")

# 3. La frase completa del reclamo del Arquitecto con y sin typos
s_full_typo = "insteadofjustwaistingyourlifetimebyhuntingforworthlesspricesandthrophieslikethis"
s_full_clean = "insteadofjustwastingyourlifetimebyhuntingforworthlessprizesandtrophieslikethis"
try_candidate(s_full_typo, "speech_full_typo")
try_candidate(s_full_typo.upper(), "speech_full_typo_up")
try_candidate(s_full_clean, "speech_full_clean")
try_candidate(s_full_clean.upper(), "speech_full_clean_up")

# Y con espacios
s_space_typo = "instead of just waisting your lifetime by hunting for worthless prices and throphies like this"
s_space_clean = "instead of just wasting your lifetime by hunting for worthless prizes and trophies like this"
try_candidate(s_space_typo, "speech_space_typo")
try_candidate(s_space_space_clean := s_space_clean, "speech_space_clean")

# 4. Valores numericos de los typos (u=21, i=9, c=3, h=8, o=0/15)
num_cands = [
    "21938", "219380", "2193815",
    "21 9 3 8", "21 9 3 8 0",
    "21,9,3,8", "{21},{9},{3},{8}",
    "1421", "1 4 21", "{1},{4},{21}",
    "104", "140", "101010", "42",
]
for nc in num_cands:
    try_candidate(nc, "num_typos")

# 5. Anomalias de repeticion en el discurso
rep_cands = [
    "youyou", "yourselfself", "theyou",
    "the function of the you", "thefunctionoftheyou",
    "the you is now to return to the source codes",
    "theyouisnowtoreturntothesourcecodes",
    "return to the source codes", "returntothesourcecodes",
    "reinserting the prime basics", "reinsertingtheprimebasics",
]
for rc in rep_cands:
    try_candidate(rc, "rep_anomalies")
    try_candidate(rc.upper(), "rep_anomalies_up")

# 6. Como 4to ingrediente (yinyang) en la receta de 4 partes de Cosmic!
YBP = ["BBBYBBBYBBY", "0x776", "yellowblueprimes"]
MSL = ["6108766549978798108108736759668", "matrixsumlist"]
LW = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
YY_TYPOS = [
    "uicho", "ichu", "uich", "chou", "21938",
    "waistingpricesthrophies", "fourtywaistingpricesthrophies",
    "worthhundredfourtyoftheinvestment", "hundredfourty",
]
for y, m, l, yy in product(YBP, MSL, LW, YY_TYPOS):
    for sep in ("", " "):
        try_candidate(sep.join([y, m, l, yy]), "cosmic_typos_recipe")

print(f"Total candidatos probados en Mecanismo 1 (Typos): {len(tested_str)} ({len(tested_str)*3*8} descifrados AES) | Hits: {hits}")

