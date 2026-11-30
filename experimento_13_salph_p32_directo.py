# -*- coding: utf-8 -*-
"""
Experimento 13:
Ataque enfocado y sistemático a `salph_inner` y `p32_trailing`:
1. Bloque `salph_inner` (80 bytes, salt 3ab585348552415d):
   - Estructura: "shabef four first hint is your last command [BLOB_1] enter [BLOB_2] shabef anstoo"
   - Pista creador: "Breaking salphation, should be giving the feeling of the phase's name"
   - Hipótesis:
     a) "our first hint is your last command" / "four first hint..."
        - Primer hint en Phase 0: "Follow the white rabbit" / "theseedisplanted" / "warning" / "causality" / "why" / "jacquefresco"
        - Último comando: "enter", "shabef", "exit", "return", "cd ..", "cat", "openssl", etc.
     b) La temática "Salvation" / drogas enteógenas / alteración de conciencia que mencionó Jrk:
        "salvation", "salphaseion", "psilocybe", "psilocybe azurescens", "5-meo-dmt", "dmt", "enlightenment"
     c) Combinaciones de tokens: "thispassword", "enter", "anstoo", "ourfirsthintisyourlastcommand"
2. Bloque `p32_trailing` (80 bytes, salt b45a5e3d827593ca):
   - "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen"
   - Tablero 14-wide ("as wide as the first one seen", tablero de ajedrez / VIC en 14 columnas: 28 celdas = 2x14)
   - Pruebas sistemáticas con EVP_MD5 y EVP_SHA256, sha256_hex, sha256_raw.
"""
import base64
import hashlib
import itertools
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(password_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(password_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + password_bytes + salt).digest()
    return d1, d2[:16]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    h1 = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b_utf8).digest()

    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for mode, pwb in [
            ("ascii", b_utf8),
            ("sha1_hex", h1),
            ("sha2_hex", h2),
            ("sha1_raw", h1_raw),
        ]:
            for bname, (salt, ct) in BLOBS.items():
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                    if pr >= 0.60:
                        print(f"\n[!!! AES HIT !!!] {bname} | {label} (kdf={kdf_name}, mode={mode}): '{s}' -> {body}\n")
                        hits += 1

print("=== 1. SALPH_INNER: HIPÓTESIS DE SALVATION / ENTEÓGENOS / CONCIENCIA ===")
salvation_words = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "salphation", "Salphation", "SALPHATION",
    "psilocybe", "psilocybe azurescens", "psilocybeazurescens",
    "5-meo-dmt", "5meodmt", "dmt", "DMT", "5-MeO-DMT",
    "mao inhibitors", "maoinhibitors",
    "altered consciousness", "consciousness",
    "feeling of the phases name", "the feeling of the phases name",
    "the feeling of salvation", "feeling of salvation",
]
for sw in salvation_words:
    test_pw(sw, "salvation_word")

print("=== 2. SALPH_INNER: FIRST HINT IS YOUR LAST COMMAND / ENTER / ANSTOO ===")
commands = [
    "enter", "return", "exit", "quit", "shabef", "sha256", "decrypt", "crack",
    "follow the white rabbit", "followthewhiterabbit",
    "the seed is planted", "theseedisplanted",
    "warning", "logic", "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality", "why", "thematrixhasyou", "the choice is ours", "thechoiceisours",
    "jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple",
    "roses are white but often red", "rosesarewhitebutoftenred",
]

suffixes = ["", "enter", "anstoo", "ans too", "thispassword", "shabef", "shabefanstoo"]

for cmd in commands:
    for suf in suffixes:
        test_pw(cmd + suf, "cmd_suf")
        test_pw(suf + cmd, "suf_cmd")
        test_pw(f"{cmd} {suf}".strip(), "cmd_sp_suf")

print("=== 3. P32_TRAILING: TABLERO DE 14 COLUMNAS (FUBCD-KING & ORACLE-QUEEN) ===")
# VIC alphabet: FUBCDORA.LETHINGKYMVPS.JQZXW (28 chars = 2 filas de 14 columnas)
# Fila 0 (14 chars): F U B C D O R A . L E T H I
# Fila 1 (14 chars): N G K Y M V P S . J Q Z X W
# FEN o posiciones de ajedrez sobre un tablero sad de 14 wide:
vic_alphabets = [
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORA/LETHINGKYMVPS/JQZXW",
    "fubcdora/lethingkymvpszjqwx.",
]

for va in vic_alphabets:
    r0, r1 = va[:14], va[14:]
    # Lectura vertical (columnas)
    cols = "".join(r0[i] + r1[i] for i in range(14))
    cols_rev = "".join(r1[i] + r0[i] for i in range(14))
    # Serpiente
    snake = r0 + r1[::-1]
    
    cand_p32 = [
        va, r0, r1, cols, cols_rev, snake,
        va.replace(".", "").replace("/", ""),
        cols.replace(".", "").replace("/", ""),
        snake.replace(".", "").replace("/", ""),
    ]
    for cp in cand_p32:
        test_pw(cp, "p32_board")
        test_pw(cp.lower(), "p32_board_low")

# Rey fubcd y Reina oracle:
# Rey en 'FUBCD' (posiciones 0..4), Reina en 'ORA.LE' (posiciones 5..10)?
# O casillas específicas:
chess_cands = [
    "fubcd-king", "fubcdking", "oracle-queen", "oraclequeen",
    "fubcd-king & oracle-queen", "fubcdkingandoraclequeen",
    "thingky mvps", "thingkymvps",
    "sad board", "sadboard",
    "as wide as the first one seen", "aswideasthefirstoneseen",
    "fubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "king", "queen", "fubcd", "oracle", "thingky", "mvps",
]
for cc in chess_cands:
    test_pw(cc, "p32_chess")
    test_pw(cc.lower(), "p32_chess_low")
    test_pw(cc.upper(), "p32_chess_up")

print(f"\nTotal candidatos probados en Experimento 13: {len(tested)} | Hits AES: {hits}")

