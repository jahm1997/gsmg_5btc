# -*- coding: utf-8 -*-
"""
Experimento 15: Ataque de Alta Precisión contra Cosmic Duality
Basado en el descubrimiento estructural:
- Las 24 celdas coloreadas en Phase 0 están exactamente en los múltiplos de 8 (8*1..8*24).
- Posiciones primas k in {2,3,5,7,11,13,17,19,23} (7 azules, 2 amarillas).
- Máscara binaria de 24 colores: 0xF73D92 / '111101110011110110010010'
- Primos concatenados: 23571113171923293137414347535961677173798389 / 23571113171923

Probamos todas las combinaciones directas de los 4 ingredientes con los valores reales.
"""
import base64
import hashlib
import itertools
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
raw_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
cosmic_salt, cosmic_ct = raw_cosmic[8:16], raw_cosmic[16:]

def evp_sha256(password_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(password_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + password_bytes + salt).digest()
    return d1, d2[:16]

def evp_md5(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested = set()
hits = 0

def test_cosmic_key(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    
    # En Cosmic Duality la clave se pasa habitualmente como sha256hex o raw
    # Probamos ambos modos con ambos KDFs
    cand_passwords = [
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest()),
        ("raw_utf8", b_utf8),
    ]
    
    for mode_name, pwb in cand_passwords:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            key, iv = kdf_fn(pwb, cosmic_salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(cosmic_ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                # Un WIF de Bitcoin empieza por 5, K o L
                if pr >= 0.70 or body.startswith(b"5") or body.startswith(b"K") or body.startswith(b"L"):
                    print(f"\n[🏆 BINGO / HIT COSMIC !!!] {label} ({mode_name}, {kdf_name}):\n  PW: '{s[:80]}'\n  DECRYPT: {body}\n")
                    hits += 1

# 1. Candidatos YellowBluePrimes
YBP_LIST = [
    "23571113171923293137414347535961677173798389",  # 24 primos <= 91
    "23571113171923",                                  # 9 primos de posiciones k in 1..24
    "111101110011110110010010",                        # máscara binaria de 24 colores (azul=1/amarillo=0)
    "000010001100001001101101",                        # invertida (azul=0/amarillo=1)
    "f73d92",                                          # hex minúscula
    "F73D92",                                          # hex mayúscula
    "0xF73D92",
    "72",                                              # 7 azules y 2 amarillas en primos
    "7_2",
    "7and2",
    "yellowblueprimes",
]

# 2. Candidatos MatrixSumList (Valores reales del tablero)
MSL_LIST = [
    "6108766549978798108108736759668",  # row_sums + col_sums
    "8108108736759668610876654997879",  # col_sums + row_sums
    "610876654997879",                  # solo rows
    "8108108736759668",                 # solo cols
    "matrixsumlist",                    # literal
]

# 3. Candidatos LastWordsBeforeArchiChoice
LWBAC_LIST = [
    "theone",                          # token del discurso del arquitecto
    "TheOne",
    "lastwordsbeforearchichoice",      # decodificado de agda
    "ciaobellao",                      # últimas palabras antes de salir
    "ciaobella",
    "ireallyhopeyouretheone",
]

# 4. Candidatos YinYang
YY_LIST = [
    "5876564378776778597535657667",     # sumas negras (rows + cols)
    "7859753565766758765643787767",     # sumas negras (cols + rows)
    "58765643787767",                   # rows negras (suma 86)
    "78597535657667",                   # cols negras (suma 86)
    "7467768954666564646797774775",     # sumas blancas (rows + cols)
    "8686",                             # 86 negras, 86 blancas
    "86",
    "yinyang",                          # literal
    "yingyang",
    "halfandbetterhalf",
]

print(f"Probando {len(YBP_LIST)} YBP x {len(MSL_LIST)} MSL x {len(LWBAC_LIST)} LWBAC x {len(YY_LIST)} YY...")

count = 0
for ybp, msl, lwbac, yy in itertools.product(YBP_LIST, MSL_LIST, LWBAC_LIST, YY_LIST):
    # Separadores: sin separador, espacio, punto, guión
    for sep in ["", " ", ".", "-"]:
        cand = f"{ybp}{sep}{msl}{sep}{lwbac}{sep}{yy}"
        test_cosmic_key(cand, "cosmic_real_recipe")
        count += 1

print(f"Total combinaciones evaluadas: {count} | Contraseñas únicas testeadas: {len(tested)} | Hits: {hits}")

