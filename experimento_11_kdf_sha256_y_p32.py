# -*- coding: utf-8 -*-
"""
Experimento 11:
Ataque Uno por Uno — Frente 1: El Candado Corto `p32_trailing` (80 bytes, salt b45a5e3d827593ca)
y `salph_inner` (80 bytes, salt 3ab585348552415d).
Filosofia: "It's in front of your eyes, but you're not seeing it" — respuestas directas, simples,
y combinaciones de formato exactas (como en Phase 2 y Phase 3) de los elementos que estan
literalmente frente a nuestros ojos en `phase32.txt` y `salphaseion`.
"""
import base64
import hashlib
import itertools
import re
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

def evp_bytes_to_key_md5(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_bytes_to_key_sha256(password_bytes: bytes, salt: bytes):
    # OpenSSL -md sha256 usa SHA256 dentro de EVP_BytesToKey!
    # En SHA256 cada iteracion produce 32 bytes:
    # iter 1: D_1 = SHA256(password + salt) -> 32 bytes (Key!)
    # iter 2: D_2 = SHA256(D_1 + password + salt) -> primeros 16 bytes son IV!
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
    sha_hex_low = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    sha_hex_up = hashlib.sha256(b_utf8).hexdigest().upper().encode("ascii")
    sha_raw = hashlib.sha256(b_utf8).digest()

    for kdf_name, kdf_fn in [("md5", evp_bytes_to_key_md5), ("sha256", evp_bytes_to_key_sha256)]:
        for mode, pwb in [
            ("ascii", b_utf8),
            ("sha256_hex", sha_hex_low),
            ("sha256_HEX", sha_hex_up),
            ("sha256_raw", sha_raw),
        ]:
            for bname, (salt, ct) in BLOBS.items():
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                    if pr >= 0.65:
                        print(f"[!!! AES HIT !!!] {bname} | {label} (kdf={kdf_name}, mode={mode}): '{s[:80]}' -> {body[:100]}")
                        hits += 1

print("=== 1. PRUEBA CON AMBOS KDF DE OPENSSL (EVP_MD5 Y EVP_SHA256) SOBRE LAS RESPUESTAS DE PHASE 3.2 ===")
# ¡OJO CRITICO!: En el walkthrough (linea 1065 y 1103) dice:
#   openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase3.txt -pass pass:1a57c572...
# Mientras que en la linea 1207 dice:
#   openssl aes-256-cbc -in phase3.2-aes.txt -a -d -pass pass:...
# ¡En OpenSSL 1.1.0+, el digest por defecto de `openssl enc` cambio de MD5 a SHA256 (`-md sha256`),
# mientras que en OpenSSL 1.0.2 era `-md md5`!
# Nuestros motores anteriores solo usaron `evp_bytes_to_key_md5`!
# Ahora probamos AMBOS (`evp_bytes_to_key_md5` y `evp_bytes_to_key_sha256`) en todo!

# Elementos literales que estan en phase32.txt:
P32_PARTS = {
    "blank1": ["why", "Why", "WHY", "why am i here", "whyamihere", "Why am I here?"],
    "blank2": ["neo", "Neo", "NEO", "the matrix has you", "thematrixhasyou", "The Matrix has you.", "THEMATRIXHASYOU", "wakeupneo", "wakeupyou"],
    "hint_ebcdic": ["1141", "cp1141", "ebcdic", "oneforonefourforone", "14"],
    "hint_beaufort": ["beaufort", "Beaufort", "BEAUFORT", "thematrixhasyou", "THEMATRIXHASYOU"],
    "speech_end": [
        "theone", "TheOne", "THEONE",
        "ciaobella", "CiaoBella", "CIAOBELLA",
        "ciaobellao", "CiaoBellaO", "CIAOBELLAO",
        "ireallyhopeyouretheone", "ireallyhopeyouretheoneciaobellao",
        "ireallyhopeyouretheoneciaobella",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "bullshit", "BULLSHIT",
        "140", "hundredfourty", "hundredforty",
    ],
    "vic_board": [
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "fubcdora.lethingkymvps.jqzxw",
        "FUBCDORA/LETHINGKYMVPS/JQZXW",
        "fubcdora/lethingkymvpszjqwx.",
        "FUBCDORA/LETHINGKYMVPSZJQWX.",
        "fubcdoracletingkymvps",
        "fubcdkingoraclequeenthingkymvps",
    ],
    "vic_out": [
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
        "halfandbetterhalf",
        "HALFANDBETTERHALF",
        "half", "betterhalf",
    ],
    "prev_keys": [
        "thechoiceisours",
        "causality",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    ],
}

for grp, items in P32_PARTS.items():
    for it in items:
        test_pw(it, f"p32_single_{grp}")

# Combinaciones de 2, 3 y 4 respuestas de Phase 3.2 (exactamente como Phase 3 que junta 3 respuestas):
# En Phase 3.2 hay:
# 1) Los 2 huecos `...`: "why" y "thematrixhasyou" (o "neo")
# 2) El codigo de pagina: "1141"
# 3) El final del discurso del Arquitecto: "theone" / "ciaobella" / "ciaobellao" / "bullshit"
# 4) El mensaje VIC: "incaseyoumanagetocrackthis..." / "halfandbetterhalf"
# 5) El tablero VIC: "fubcdora.lethingkymvps.jqzxw"
p1_list = ["why", "whyamihere", "neo", "you", ""]
p2_list = ["thematrixhasyou", "THEMATRIXHASYOU", "1141", "beaufort", ""]
p3_list = [
    "theone", "ciaobella", "ciaobellao", "bullshit", "140",
    "ireallyhopeyouretheone", "ireallyhopeyouretheoneciaobellao", ""
]
p4_list = [
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "halfandbetterhalf",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora/lethingkymvpszjqwx.",
    ""
]

for a in p1_list:
    for b in p2_list:
        for c in p3_list:
            for d in p4_list:
                for perm in itertools.permutations([x for x in (a, b, c, d) if x]):
                    if perm:
                        test_pw("".join(perm), "p32_combo")

# Tambien probar las recetas de Cosmic Duality y SalPhaseIon con EVP_SHA256!
print("=== 2. PROBANDO RECETAS DE COSMIC DUALITY Y SALPHASEION CON EVP_MD5 Y EVP_SHA256 ===")
T1_CANDS = [
    "yellowblueprimes",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "51923711131723",
    "23711131723519",
    "915", "159", "24", "2357",
    "fff2003f48cc", "FFF2003F48CC",
]
T2_CANDS = [
    "matrixsumlist",
    "75689787857766776109752874888",
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "5876564378776778597535657667",
]
T3_CANDS = [
    "lastwordsbeforearchichoice",
    "theone", "TheOne", "THEONE",
    "ciaobellao", "ciaobella", "ireallyhopeyouretheone",
    "bullshit",
]
T4_CANDS = [
    "yinyang", "yingyang", "YinYang",
    "01", "10", "86", "8686", "8586", "8685", "95101", "10195",
    "58765643787767785975356576677467768954666564646797774775",
    "halfandbetterhalf",
]

for t1 in T1_CANDS:
    for t2 in T2_CANDS:
        for t3 in T3_CANDS:
            for t4 in T4_CANDS:
                for sep in ("", " ", "·", "."):
                    test_pw(sep.join([t1, t2, t3, t4]), "cosmic_dual_kdf")

print(f"\nTotal candidatos unicos probados en Experimento 11 (con MD5 y SHA256 KDF): {len(tested)} | Hits AES: {hits}")

