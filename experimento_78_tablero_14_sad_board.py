# -*- coding: utf-8 -*-
"""
Experimento 78: El Tablero de 14 columnas ('sad board as wide as the first one seen')
- 14 columnas x 2 filas = 28 (Alfabeto VIC: FUBCDORA.LETHINGKYMVPS.JQZXW)
- 14 columnas x 3 filas = 42 ('sad' = 3 letras -> 42 = Teoria del Todo)
- Rey (K) y Reina (Q) en el tablero de 14x2 o 14x3
- Probamos contra p32_trailing (salt b45a5e3d827593ca) y salph_inner.
"""
import base64
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("salph_inner", "ct_salphaseion.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

VIC_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ROW1_14 = VIC_28[:14]   # FUBCDORA.LETHI
ROW2_14 = VIC_28[14:]   # NGKYMVPS.JQZXW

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

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested: return
    tested.add(s)
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()

    for mode, pwb in [("raw", b), ("sha256_hex", h_hex), ("sha256_raw", h_raw)]:
        for bname, (salt, ct) in BLOBS.items():
            for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                    if pr >= 0.70:
                        print(f"[¡¡¡BINGO!!!] {bname} | {kdf_name} | {label} -> {body[:100]}")
                        hits += 1

# Candidatos del tablero 14x2 y 14x3
board_cands = [
    # Palabras del acertijo
    "Afubcdkingandoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
    "afubcdkingoraclequeenthingkymvpsonsadboardaswideasthefirstoneseen",
    "fubcdkingoraclequeenthingkymvps",
    "fubcdking", "oraclequeen", "thingkymvps", "sadboard",
    "sadboardbutaswideasthefirstoneseen",
    # Tablero 14 columnas
    ROW1_14, ROW2_14,
    ROW1_14 + ROW2_14, ROW2_14 + ROW1_14,
    # Columnas verticales del tablero 14x2 (14 pares de 2 letras)
    "".join(ROW1_14[c] + ROW2_14[c] for c in range(14)),
    "".join(ROW2_14[c] + ROW1_14[c] for c in range(14)),
    # Variantes 42 (14x3)
    "42", "fortytwo", "theoryofeverything", "thetheoryofeverything",
    "101010", "104", "fefefe",
    # Posiciones de Rey (K) y Reina (Q) en el tablero de 14x2:
    # En ROW1: no hay K ni Q
    # En ROW2: K esta en col 2 (0-based), Q esta en col 9 (0-based)
    # Coordenadas: K(1,2), Q(1,9)
    "K12Q19", "K2Q9", "K3Q10", "K14Q14",
    # M91 completo y sus partes
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf", "HALFBETTERHALF", "halfbetterhalf",
    "fundstolive", "FUNDSTOLIVE",
]

for c in board_cands:
    test_pw(c, "board_cands")
    test_pw(c.lower(), "board_cands_low")
    test_pw(c.upper(), "board_cands_up")

print(f"Total probados en Experimento 78: {len(tested)} ({len(tested)*24} AES) | Hits: {hits}")

