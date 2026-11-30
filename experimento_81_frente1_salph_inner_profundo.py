# -*- coding: utf-8 -*-
"""
Experimento 81: Frente 1 - Ataque Profundo a salph_inner (ct_salphaseion.txt)
Examinando cada detalle del entorno inmediato de salph_inner:
- 'thispassword' (hex, dec, ascii, mayusculas, variaciones)
- 'ourfirsthintisyourlastcommand' / 'fourfirsthintisyourlastcommand'
- 'our first hint' cruzado con 'your last command'
- 'theseedisplanted', 'theflowerblossomsthroughwhatseemstobeaconcretesurface',
  poema 2020 'Roses are White...', 'HASHTHETEXT'
- Inyeccion de 'enter' (como literal, como '\\n', '\\r\\n', espacio)
- Interpretaciones de 'anstoo' (answer too, aanstoot, sha256(answer))
- KDF: EVP md5 y sha256 con OpenSSL AES-256-CBC.
"""
import base64
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
raw_salph = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text().strip())
SALT = raw_salph[8:16]
CT = raw_salph[16:]

print(f"Objetivo salph_inner: Salt={SALT.hex()}, CT={len(CT)} bytes (5 bloques)")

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

def check_decrypt(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested:
        return
    tested.add(pwb)
    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        key, iv = kdf_fn(pwb, SALT)
        pt = AES.new(key, AES.MODE_CBC, iv).decrypt(CT)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            body = pt[:-pad]
            pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
            if pr >= 0.65:
                print(f"\n[¡¡¡BINGO EN SALPH_INNER!!!] KDF={kdf_name} | {label}")
                print(f"Texto Descifrado ({len(body)} bytes): {body}")
                hits += 1

def try_all_modes(s: str, label: str):
    if not s: return
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h_hex).hexdigest().encode("ascii")
    h2_raw = hashlib.sha256(h_raw).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")
    check_decrypt(h2_hex, f"{label}:sha2_hex")
    check_decrypt(h2_raw, f"{label}:sha2_raw")

# 1. 'thispassword' en todas sus formas
try_all_modes("thispassword", "thispassword")
try_all_modes("THISPASSWORD", "THISPASSWORD")
try_all_modes("ThisPassword", "ThisPassword")
try_all_modes("this password", "this password")
try_all_modes("36026487402470099740341006948", "cfob_decimal")
try_all_modes("7468697370617373776f7264", "cfob_hex")
try_all_modes("cfobfdhgdobdgooiigdocdaoofidh", "cfob_soup")

# 2. 'ourfirsthintisyourlastcommand' y 'fourfirsthintisyourlastcommand'
hint_commands = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    "firsthintisyourlastcommand",
    "first hint is your last command",
    "ourfirsthint",
    "yourlastcommand",
    "firsthint",
    "lastcommand",
]
for hc in hint_commands:
    try_all_modes(hc, "hint_command")

# 3. ¿Cual fue 'our first hint'?
first_hints = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "Roses are White but often Red.",
    "Roses are White but often Red. Yellow has a number and so does Blue.",
    "RosesareWhitebutoftenRed",
    "YellowhasanumberandsodoesBlue",
    "GisforGravity",
    "warning",
    "logic",
    "thewarning",
]

# 4. ¿Cual fue 'your last command'?
last_commands = [
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "sha256",
    "openssl",
    "enter",
    "enter the password",
    "enterthepassword",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "return to the source codes",
    "returntothesourcecodes",
    "ciaobella",
    "ciaobellao",
]

for fh in first_hints:
    try_all_modes(fh, "first_hint")
    for lc in last_commands:
        try_all_modes(fh + lc, "fh+lc")
        try_all_modes(fh + " " + lc, "fh_space_lc")
        try_all_modes(lc + fh, "lc+fh")

# 5. La interaccion con 'enter' (la palabra binaria dentro del blob salph_inner)
# En el blob, 'enter' divide la primera mitad de la segunda mitad!
for s in ["thispassword", "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand", "theseedisplanted"]:
    for ent in ["enter", "\n", "\r\n", " "]:
        try_all_modes(s + ent, "s+enter")
        try_all_modes(ent + s, "enter+s")

# 6. 'anstoo' y 'shabef anstoo'
# ans = answer, too = tambien
answers_previous = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "1a57c572caf3272255d2b9b23d73c933b9a43d53912b9470933834a627f8f822",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f7233a691e6b58f560224739a6f924f5011a5f72e71ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "salphaseion",
    "SalPhaseIon",
    "salvation",
    "Salvation",
]
for ans in answers_previous:
    try_all_modes(ans, "ans_prev")
    try_all_modes(ans + "anstoo", "ans+anstoo")
    try_all_modes("anstoo" + ans, "anstoo+ans")
    # Doble sha256 de la respuesta ("shabef anstoo" -> sha256(sha256(ans)))
    h_ans = hashlib.sha256(ans.encode()).hexdigest()
    try_all_modes(h_ans, "h_ans")
    h2_ans = hashlib.sha256(hashlib.sha256(ans.encode()).digest()).hexdigest()
    try_all_modes(h2_ans, "h2_ans")

# 7. Aanstoot (neerlandes) y variaciones de jerga del creador
dutch_words = [
    "aanstoot", "aanstootgevend", "geestverruimend", "salvatie", "verlossing",
    "wederhelft", "de wederhelft", "dewederhelft", "lucy", "loes", "luus",
]
for dw in dutch_words:
    try_all_modes(dw, "dutch_salph")

print(f"Total candidatos probados en Frente 1 (salph_inner): {len(tested)} ({len(tested)*2} descifrados AES) | Hits: {hits}")

