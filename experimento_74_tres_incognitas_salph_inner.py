# -*- coding: utf-8 -*-
"""
Experimento 74: Relacion entre las 3 incognitas conocidas
(yellowblueprimes, matrixsumlist, lastwordsbeforearchichoice)
y los tokens de la sopa (thispassword, enter, ourfirsthintisyourlastcommand, anstoo)
para abrir ct_salphaseion.txt (salph_inner), incluyendo simple y doble SHA-256
("shabef ... shabef ans too").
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

tested = set()
hits = 0

def test_candidate(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b = s.encode("utf-8")
    h1_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    h2_raw_hex = hashlib.sha256(h1_raw).hexdigest().encode("ascii")
    h2_raw = hashlib.sha256(h1_raw).digest()

    for mode, pwb in [
        ("ascii", b),
        ("sha256_hex", h1_hex),
        ("sha256_raw", h1_raw),
        ("sha256x2_hex_hex", h2_hex),
        ("sha256x2_raw_hex", h2_raw_hex),
        ("sha256x2_raw_raw", h2_raw),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                    if pr >= 0.70:
                        print(f"[!!! HIT !!!] {bname} | {kdf_name} | {mode} | {label}: {s[:80]} -> {body[:80]}")
                        hits += 1

# 1. Candidatos de las 3 incognitas conocidas
YBP = [
    "yellowblueprimes",
    "BBBYBBBYBBY",
    "bbbybbbybby",
    "11101110110",
    "00010001001",
    "0x776", "776", "1910", "137",
    "72331477179103127151167191",
    "71791511671917233147103127",
    "51923711131723",
    "23711131723519",
    "915", "159", "2357",
]

MSL = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "5876564378776778597535657667",
    "7467768954666564646797774775",
]

LW = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "ireallyhopeyouretheoneciaobellao",
    "reinsertingtheprimebasics",
    "returntothesourcecodes",
]

SOUP_TOKENS = [
    "",
    "thispassword",
    "enter",
    "thispasswordenter",
    "enterthispassword",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
    "shabefanstoo",
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]

# A. Combinaciones de las 3 incognitas solas (para ver si abren salph_inner)
for y, m, l in product(YBP, MSL, LW):
    for sep in ("", " "):
        base3 = sep.join([y, m, l])
        test_candidate(base3, "3_known")
        for st in SOUP_TOKENS:
            if st:
                test_candidate(base3 + sep + st, "3_known+soup")
                test_candidate(st + sep + base3, "soup+3_known")

# B. Orden exacto de los tokens decodificados en la sopa de SalPhaseIon
decoded_soup_orders = [
    ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand", "enter", "anstoo"],
    ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "fourfirsthintisyourlastcommand", "enter", "anstoo"],
    ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter"],
    ["lastwordsbeforearchichoice", "thispassword", "enter"],
    ["thispassword", "ourfirsthintisyourlastcommand", "enter", "anstoo"],
    ["thispassword", "fourfirsthintisyourlastcommand", "enter", "anstoo"],
]
for seq in decoded_soup_orders:
    for sep in ("", " "):
        test_candidate(sep.join(seq), "soup_seq")
    # XOR / concat de sus sha256
    h_concat = "".join(hashlib.sha256(x.encode()).hexdigest() for x in seq)
    test_candidate(h_concat, "soup_seq_sha_concat")

# C. Letras restantes de la cancion de Fase 1 ("The Warning" by Logic - Inner Mix)
song_lines = [
    "theseedisplantedwhenoppositesattract",
    "whenoppositesattract",
    "oppositesattract",
    "canyoudigit",
    "ittakesthephysicaltocreatethephysical",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "iegreedracisminsanityphysicalandsocialhandicaps",
    "thesearethethingsthatmobtheflower",
    "redroseorblackrosenoinbetween",
    "redroseorblackrose",
    "thejudgement",
    "ifitweretofalluponyoutodaywhichflowerwouldyoube",
    "theredroseortheblack",
    "thisisthewarning",
]
for line in song_lines:
    test_candidate(line, "phase1_song")
    for st in ["", "thispassword", "enter", "anstoo"]:
        if st:
            test_candidate(line + st, "phase1_song+st")
            test_candidate(st + line, "st+phase1_song")

print(f"Total candidatos unicos en Experimento 74: {len(tested)} ({len(tested)*48} desencripciones AES) | Hits: {hits}")

