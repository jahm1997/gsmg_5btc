"""
Experimento 25: Prueba Exhaustiva de Keyed Alphabets y Layouts de Checkerboard sobre DBBI (54 tokens, 26 unicos)
contra salph_inner, p32_trailing, urlblob y cosmic.
"""
import base64
import hashlib
import string
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
digits = [ord(c) - ord("a") + 1 for c in DBBI]

# Tokenizacion Straddling Checkerboard con primos {2, 3, 5, 7}
S = {2, 3, 5, 7}
tokens = []
i = 0
while i < len(digits):
    d = digits[i]
    if d in S and i + 1 < len(digits):
        tokens.append(d * 10 + digits[i + 1])
        i += 2
    else:
        tokens.append(d)
        i += 1

# Ordenes posibles de los 26 simbolos unicos en el tablero:
uniq_num = sorted(set(tokens))  # Orden numerico (fila 0, luego fila 2, 3, 5, 7 por columnas)
uniq_app = list(dict.fromkeys(tokens))  # Orden de primera aparicion en dbbi
from collections import Counter
uniq_freq = [k for k, _ in Counter(tokens).most_common()]  # Orden de frecuencia (ETAOI...)

# Orden por columnas del checkerboard 5x9 (filas = [0, 2, 3, 5, 7], cols = 1..9):
# En fila 0 estan 1,4,6,8,9; en filas 2,3,5,7 estan d*10 + c
uniq_col = []
for c in range(1, 10):
    if c in uniq_num:
        uniq_col.append(c)
    for r in [2, 3, 5, 7]:
        v = r * 10 + c
        if v in uniq_num:
            uniq_col.append(v)

def make_keyed(kw: str, base_alpha: str = string.ascii_lowercase) -> str:
    kw_clean = "".join(c for c in kw.lower() if c in base_alpha)
    seen = "".join(dict.fromkeys(kw_clean))
    rest = "".join(c for c in base_alpha if c not in seen)
    return seen + rest

# Lista completa de keywords y alfabetos derivados de la imagen, poemas, fases 0-3.2 y pistas del creador:
RAW_KEYWORDS = [
    # Alfabetos VIC explicitos de Fase 3.2 (26 letras sin puntos)
    "fubcdoralethingkymvpsjqzxw",
    "fubcdoralethingkymvpszjqwx",
    "fubcdkingoraclequeenthingkymvps",
    "sadboard",
    "onasaadboardbutaswideasthefirstoneseen",
    # De la Primera Imagen (Fase 0) y URL
    "gsmgiotheseedisplanted",
    "theseedisplanted",
    "gsmgio",
    "gsmgiobtcpuzzlechallenge",
    "whiterabbit",
    "followthewhiterabbit",
    "rabbitsnest",
    "fefefe",
    "byyybbbybbb",
    # Del Poema de las Rosas (2020-01-14 "our first hint is your last command")
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    # De la Sopa de SalPhaseIon
    "salphaseion",
    "salphation",
    "salvation",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "enterthispassword",
    "shabef",
    "anstoo",
    "shabefanstoo",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand",
    # De Master Hint (Cosmic Duality)
    "yellowblueprimes",
    "yinyang",
    "yingyang",
    "cosmicduality",
    "wewontgiveawaythepassword",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "verylaststepisatruegiveaway",
    "promised",
    # De Fases 1, 2, 3.1, 3.2
    "thewarning",
    "logic",
    "oppositesattract",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "choiceisanillusion",
    "averyspecialdessertiwroteitmyself",
    "causality",
    "merovingian",
    "safenet",
    "gemalto",
    "jacquefresco",
    "thevenusproject",
    "thechoiceisours",
    "freewill",
    "cheshirecat",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "thematrixhasyou",
    "wakeupneo",
    "whyamihere",
    "oneforonefourforone",
    "thearchitect",
    "reinsertingtheprimebasics",
    "returntothesourcecodes",
    "sevenintertwinedpasswords",
    "halfandbetterhalf",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "ciaobella",
    "ciaobellao",
    "theone",
    "hashthetext",
    "decentraland",
    # Pistas de Telegram del Creador
    "anotherdoor",
    "thereisanotherdoor",
    "theoryofeverything",
    "infrared",
    "purplepill",
    "globallysupportingmygeneration",
    "psilocybeazurescens",
    # Frecuencia estandar del ingles
    "etaoinshrdlcumwfgypbvkjxqz",
    "abcdefghijklmnopqrstuvwxyz",
]

# Generar alfabetos de 26 letras (directos e invertidos, minusculas y mayusculas)
alphabets = {}
for kw in RAW_KEYWORDS:
    a_low = make_keyed(kw, string.ascii_lowercase)
    a_rev = make_keyed(kw, string.ascii_lowercase[::-1])
    alphabets[f"{kw[:20]}_std"] = a_low
    alphabets[f"{kw[:20]}_rev"] = a_low[::-1]
    alphabets[f"{kw[:20]}_z2a"] = a_rev

# Generar candidatos decodificados de los 54 tokens
candidates = {}
for o_name, u_order in [("num", uniq_num), ("app", uniq_app), ("col", uniq_col), ("freq", uniq_freq)]:
    for a_name, alpha in alphabets.items():
        mp = dict(zip(u_order, alpha))
        dec_low = "".join(mp[t] for t in tokens)
        dec_up  = dec_low.upper()
        candidates[f"{o_name}_{a_name}_low"] = dec_low.encode()
        candidates[f"{o_name}_{a_name}_up"]  = dec_up.encode()
        # Variante con el bloque 4 (indices de caracteres 28..34 = 'gebebbg') eliminado antes de tokenizar o cero-out:

print(f"Total secuencias de 54 letras generadas: {len(candidates)}")

# Cargar los 4 oraculos
def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT   = load_blob("ct_salphaseion.txt")
P32_SALT,   P32_CT     = load_blob("ct_p32_trailing.txt")
URL_SALT,   URL_CT     = load_blob("ct_urlblob.txt")
COS_SALT,   COS_CT     = load_blob("ct_cosmic.txt")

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
    if pr >= 0.80 or b"Salted__" in pt:
        return pt
    return None

hits = 0
tested = 0
for lbl, pw in candidates.items():
    h1_hex = hashlib.sha256(pw).hexdigest().encode()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()
    h2_bin = hashlib.sha256(hashlib.sha256(pw).digest()).hexdigest().encode()
    for oname, salt, ct in ORACLES:
        for p in (pw, h1_hex, h2_hex, h2_bin):
            for kdf in (evp_sha256, evp_md5):
                k, iv = kdf(p, salt)
                tested += 1
                res = check_dec(k, iv, ct)
                if res:
                    hits += 1
                    print(f"[HIT!] {oname} | {lbl} -> {res[:100]}")

print(f"Total decrypts ejecutados: {tested} | Hits: {hits}")

