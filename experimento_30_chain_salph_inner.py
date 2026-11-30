"""
Experimento 30: Ataque a salph_inner usando las 10 contraseñas de las fases previas
y tecnicas de encadenamiento (KDF chaining)
En la Fase 3, el creador uso sha256 de las respuestas de los acertijos anteriores para descifrar el siguiente blob.
¿Y si salph_inner se descifra con una cadena de hashes o combinacion de las fases resueltas?
1. gsmg.io/theseedisplanted
2. theflowerblossomsthroughwhatseemstobeaconcretesurface
3. causality
4. jacquefresco
5. giveitjustonesecond
6. heisenbergsuncertaintyprinciple
7. jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple
8. 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
9. THEMATRIXHASYOU
10. INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE
11. HASHTHETEXT
12. GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
13. 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
14. matrixsumlist
15. lastwordsbeforearchichoice
16. thispassword
17. enter
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

b64 = "".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split())
raw = base64.b64decode(b64)
SALT = raw[8:16]
CT   = raw[16:]

CHAIN_PASSWORDS = [
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "causality",
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HASHTHETEXT",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "salphaseion",
    "salvation",
    "shabef",
    "anstoo",
    "ciaobella",
    "ciaobellao",
    "theone",
    "whiterabbit",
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

def check_pw(pw: bytes):
    for kdf_name, kdf in [("sha256", evp_sha256), ("md5", evp_md5)]:
        k, iv = kdf(pw, SALT)
        dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
        last = dec.update(CT[-32:]) + dec.finalize()
        pad = last[-1]
        if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
            full = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = (full.update(CT) + full.finalize())[:-pad]
            pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
            if pr >= 0.70 or b"Salted__" in pt:
                return kdf_name, pt
    return None

cands = set()
# Directas y combinadas en pares
for p1 in CHAIN_PASSWORDS:
    cands.add(p1.encode())
    cands.add(hashlib.sha256(p1.encode()).hexdigest().encode())
    cands.add(hashlib.sha256(p1.encode()).digest())

for p1 in CHAIN_PASSWORDS:
    for p2 in ["thispassword", "enter", "anstoo", "ourfirsthintisyourlastcommand", "salvation"]:
        cands.add(f"{p1}{p2}".encode())
        cands.add(f"{p2}{p1}".encode())
        cands.add(hashlib.sha256(f"{p1}{p2}".encode()).hexdigest().encode())

# SHA256(hash de entrada + texto)
base_hash = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
for w in ["thispassword", "enter", "salphaseion", "salvation", "ourfirsthintisyourlastcommand", "rosesarewhitebutoftenred"]:
    cands.add(f"{base_hash}{w}".encode())
    cands.add(f"{w}{base_hash}".encode())
    cands.add(hashlib.sha256(f"{base_hash}{w}".encode()).hexdigest().encode())

print(f"Probando {len(cands)} combinaciones de la cadena histórica...")

hits = 0
for cand in cands:
    res = check_pw(cand)
    if res:
        hits += 1
        print(f"\n[¡¡¡HIT ENCONTRADO EN salph_inner!!!]")
        print(f"Password: {cand}")
        print(f"KDF: {res[0]}")
        print(f"Plaintext: {res[1]}")
        break

print(f"Experimento 30 terminado. Hits: {hits}")

