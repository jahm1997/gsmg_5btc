"""
Experimento 38: El Secreto Visual de los Codigos Hexadecimales de MS Paint en puzzle.png
========================================================================================
Poema ("our first hint is your last command"):
  "Roses are White (#FFFFFF / #FEFEFE) but often Red (#ED1C24).
   Yellow (#FFF200) has a number and so does Blue (#3F48CC).
   Go back to the first puzzle piece without further ado."

Observacion clave (nunca antes probada en los 482 KB de attempts.js):
- En puzzle.png los colores exactos son la paleta de MS Paint:
  * White:    #FFFFFF (255, 255, 255) y #FEFEFE (254, 254, 254) -> ¡NO tienen digitos numericos en hex!
  * Red line: #ED1C24 (237, 28, 36)   -> Digitos dentro del hex: '1' y '24' ('124')
  * Yellow:   #FFF200 (255, 242, 0)   -> Digitos dentro del hex: '200' ("Yellow has a number" = 200!)
  * Blue:     #3F48CC (63, 72, 204)   -> Digitos dentro del hex: '3' y '48' ('348', "and so does Blue" = 348!)

Probamos exhaustivamente todas las combinaciones de estos codigos hex, sus digitos internos,
sus valores decimales y sus tuplas RGB contra:
1. salph_inner (80B)
2. p32_trailing (80B)
3. urlblob (96B)
4. cosmic (1328B, tanto directo como dentro de la receta de 4 ingredientes).
"""
import base64
import hashlib
import itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
P32_SALT,   P32_CT   = load_blob("ct_p32_trailing.txt")
URL_SALT,   URL_CT   = load_blob("ct_urlblob.txt")
COS_SALT,   COS_CT   = load_blob("ct_cosmic.txt")

ORACLES = [
    ("SALPH",   SALPH_SALT, SALPH_CT),
    ("P32",     P32_SALT,   P32_CT),
    ("URLBLOB", URL_SALT,   URL_CT),
    ("COSMIC",  COS_SALT,   COS_CT),
]

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_dec(key: bytes, iv: bytes, ct: bytes) -> bytes | None:
    dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    last = dec.update(ct[-32:]) + dec.finalize()
    pad = last[-1]
    if not (1 <= pad <= 16) or last[-pad:] != bytes([pad]) * pad:
        return None
    full = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    pt = (full.update(ct) + full.finalize())[:-pad]
    if not pt:
        return None
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.75 or b"Salted__" in pt:
        return pt
    return None

# Variantes de cada color
WHITE_VARS  = ["ffffff", "fefefe", "FFFFFF", "FEFEFE", "255255255", "254254254", "16777215", "16711422", "104", "101010", "0", ""]
RED_VARS    = ["ed1c24", "ED1C24", "124", "1c24", "24", "2372836", "15539236", "301", ""]
YELLOW_VARS = ["fff200", "FFF200", "200", "f200", "2", "242", "2552420", "16773632", "497"]
BLUE_VARS   = ["3f48cc", "3F48CC", "348", "3f48", "48", "3", "6372204", "4147404", "339"]

cands = set()
def add_c(s: str):
    if s:
        cands.add(s)
        cands.add(s.lower())
        cands.add(s.upper())

# 1. Pares Yellow + Blue y Blue + Yellow
for y in YELLOW_VARS:
    add_c(y)
    for b in BLUE_VARS:
        add_c(b)
        for sep in ["", "_", "-", " ", ":"]:
            add_c(f"{y}{sep}{b}")
            add_c(f"{b}{sep}{y}")
            # Con Red y White (orden del poema: White, Red, Yellow, Blue)
            for r in RED_VARS:
                if r:
                    add_c(f"{r}{sep}{y}{sep}{b}")
                    add_c(f"{y}{sep}{b}{sep}{r}")
                for w in ["ffffff", "fefefe", "104", "101010"]:
                    if r:
                        add_c(f"{w}{sep}{r}{sep}{y}{sep}{b}")
                        add_c(f"#{w}{sep}#{r}{sep}#{y}{sep}#{b}")

# 2. Sustituyendo en el texto del poema o junto con 'enter', 'thispassword', 'anstoo'
for y in ["200", "fff200", "242", "2552420", "16773632"]:
    for b in ["348", "3f48cc", "48", "6372204", "4147404"]:
        for r in ["124", "ed1c24", "2372836", ""]:
            yb = f"{y}{b}"
            r_yb = f"{r}{y}{b}"
            for tok in ["enter", "thispassword", "enterthispassword", "anstoo", "salphaseion", "salvation", "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand"]:
                add_c(f"{yb}{tok}")
                add_c(f"{tok}{yb}")
                add_c(f"{r_yb}{tok}")
                add_c(f"{tok}{r_yb}")
                add_c(f"{tok}{yb}anstoo")

# 3. Factores primos de los numeros de color:
# 200 = 2^3 * 5^2, 348 = 2^2 * 3 * 29, 124 = 2^2 * 31
# Primos hasta 200 y 348, o factores primos:
# 0xfff200 = 16773632 = 2^9 * 32761 (32761 = 181^2!) -> ¡¡¡ESPERA: 16773632 = 2^9 * 181^2!!!
# 0x3f48cc = 4147404  = 2^2 * 3 * 345617 (345617 = 17 * 20330? veamos!)
# 0xed1c24 = 15539236 = 2^2 * 3884809
for p_str in [
    "200348", "348200", "124200348", "254200348",
    "252329", "232925", "181", "29", "31",
    "fff2003f48cc", "3f48ccfff200",
    "#fff200#3f48cc", "#ffffff#ed1c24#fff200#3f48cc",
    "#fefefe#ed1c24#fff200#3f48cc",
]:
    add_c(p_str)

print(f"Total candidatos de colores Hex/RGB generados para los 4 oraculos: {len(cands)}")

hits = 0
tested = 0
for s in cands:
    pw = s.encode()
    h1_hex = hashlib.sha256(pw).hexdigest().encode()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()
    for oname, salt, ct in ORACLES:
        for p in (pw, h1_hex, h2_hex):
            for kdf in (evp_sha256, evp_md5):
                k, iv = kdf(p, salt)
                tested += 1
                res = check_dec(k, iv, ct)
                if res:
                    hits += 1
                    print(f"[¡¡¡HIT EN {oname}!!!] ({s}): {res[:120]}")

# 4. Probar en la receta de 4 partes de COSMIC:
# yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
MSL_VARS = [
    "6108766549978798108108736759668",
    "6108766659978798108108737859668",
    "matrixsumlist",
]
LW_VARS = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
]
YBP_VARS = [
    "200348", "348200", "124200348", "fff2003f48cc", "3f48ccfff200",
    "200", "348", "242204", "25524206372204",
    "233147127", "77179103151167191", "23314712777179103151167191", "BYYYBBBYBBB", "byyybbbybbb",
]
YY_VARS = [
    "yinyang", "yingyang",
    "ffffff000000", "000000ffffff", "fefefe000000",
    "ed1c24", "fff2003f48cc", "200348", "124",
    "8686", "86", "172", "104", "64", "127",
    "halfandbetterhalf", "betterhalf",
    "followthewhiterabbit", "whiterabbit",
]

cos_tested = 0
for ybp in YBP_VARS:
    for msl in MSL_VARS:
        for lw in LW_VARS:
            for yy in YY_VARS:
                for sep in ["", " "]:
                    combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}".encode()
                    h_hex = hashlib.sha256(combo).hexdigest().encode()
                    for p in (combo, h_hex):
                        k, iv = evp_sha256(p, COS_SALT)
                        cos_tested += 1
                        res = check_dec(k, iv, COS_CT)
                        if res:
                            hits += 1
                            print(f"[¡¡¡HIT EN COSMIC 4-PART!!!] ({combo}): {res[:120]}")

print(f"Total decrypts: {tested + cos_tested} | Hits: {hits}")

