# -*- coding: utf-8 -*-
"""
Experimento 127: Asalto Canónico 'shabef our first hint is your last command ... shabef anstoo'
Fundamento:
1. El candado salph_inner está encapsulado exactamente por:
   shabef our first hint is your last command [BLOB] enter [BLOB] shabef anstoo
2. Relaciones biyectivas de los dos extremos:
   - Extremo 1 (first hint / last command):
     * Hash primer hint (#225): 5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
     * Preimagen primer hint: theflowerblossomsthroughwhatseemstobeaconcretesurface
     * Hash último comando (SalPhaseIon URL): 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
     * Preimagen último comando: GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
   - Extremo 2 (anstoo):
     * Answer 1 de Phase 3.2: ciaobellao / ciao bella o / theone
     * Answer 2 de Phase 3.2 (VIC): IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE
     * Subfrases: HALF AND BETTER HALF, BETTER HALF, Lucy, 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
3. Modelos de Combinación (shabef = sha256):
   - Model A: sha256(first_hint) + sha256(anstoo)
   - Model B: sha256(first_hint + anstoo)
   - Model C: sha256(last_cmd + anstoo)
   - Model D: sha256(first_hint + enter + anstoo)
   - Model E: sha256(anstoo) directo y doble sha256(sha256(anstoo))
Evaluados contra salph_inner y p32_trailing bajo OpenSSL sha256 y md5.
"""

import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc")

def load_oracle(fname):
    txt = (BASE_DIR / fname).read_text().strip()
    raw = base64.b64decode(txt)
    return raw[8:16], raw[16:]

salt_salph, ct_salph = load_oracle("ct_salphaseion.txt")
salt_p32, ct_p32 = load_oracle("ct_p32_trailing.txt")

def evp_md5(pwd_bytes: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pwd_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pwd_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(pwd_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + pwd_bytes + salt).digest()
    return d1, d2[:16]

first_hints = [
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "followthewhiterabbit",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "HASHTHETEXT",
    "hashthetext",
]

ans_too_list = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF",
    "half and better half",
    "halfandbetterhalf",
    "BETTER HALF",
    "better half",
    "betterhalf",
    "Lucy",
    "lucy",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "ciao bella o",
    "ciaobellao",
    "ciao bella",
    "ciaobella",
    "theone",
    "the one",
    "POINT TO YIN",
    "point to yin",
    "KNOW HINT",
    "FOR HERE EVEN SOVIET",
    "FOUR THEM",
    "salvation",
]

candidates = set()

# 1. Anstoo directo y con doble sha256
for ans in ans_too_list:
    candidates.add(ans)
    # Con newline
    candidates.add(ans + "\n")
    candidates.add(ans + "\r\n")

# 2. Parejas first_hint + anstoo con diferentes separadores
separators = ["", " ", "\n", "\r\n", ":", "enter", "enter\n", "\nenter\n"]

for fh in first_hints:
    fh_hash = hashlib.sha256(fh.encode("utf-8")).hexdigest()
    for ans in ans_too_list:
        ans_hash = hashlib.sha256(ans.encode("utf-8")).hexdigest()
        
        for sep in separators:
            # Combinación de textos planos
            candidates.add(f"{fh}{sep}{ans}")
            candidates.add(f"{ans}{sep}{fh}")
            
            # Combinación de hashes
            candidates.add(f"{fh_hash}{sep}{ans_hash}")
            candidates.add(f"{ans_hash}{sep}{fh_hash}")
            
            # Hash del primero + texto del segundo
            candidates.add(f"{fh_hash}{sep}{ans}")
            candidates.add(f"{fh}{sep}{ans_hash}")

# 3. Combinaciones triples con thispassword
for fh in ["5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", "theflowerblossomsthroughwhatseemstobeaconcretesurface", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"]:
    for ans in ["HALF AND BETTER HALF", "ciaobellao", "Lucy", "POINT TO YIN"]:
        candidates.add(f"thispassword {fh} {ans}")
        candidates.add(f"thispassword\n{fh}\n{ans}")
        candidates.add(f"{fh}\nenter\n{ans}")
        candidates.add(f"{fh} enter {ans}")

print(f"Total contraseñas base generadas para Experimento 127: {len(candidates)}")

hits = []
tested_ops = 0

for pwd_str in candidates:
    pwd_b = pwd_str.encode("utf-8", errors="ignore")
    h_hex = hashlib.sha256(pwd_b).hexdigest().encode("ascii")
    h_bin = hashlib.sha256(pwd_b).digest()
    h_double = hashlib.sha256(h_hex).hexdigest().encode("ascii")

    test_modes = [
        ("raw", pwd_b),
        ("sha256_hex", h_hex),
        ("sha256_bin", h_bin),
        ("double_hex", h_double),
    ]

    for mode_label, k_bytes in test_modes:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            # Probar salph_inner
            tested_ops += 1
            k, iv = kdf_fn(k_bytes, salt_salph)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("salph_inner", pwd_str, mode_label, kdf_name, pr, clean))
                    print(f"\n[!!! HIT SALPH_INNER !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_label}")
                    print(f"  Clave: '{pwd_str[:60]}' -> Plaintext: {clean[:80]}")

            # Probar p32_trailing
            k, iv = kdf_fn(k_bytes, salt_p32)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_p32)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits.append(("p32_trailing", pwd_str, mode_label, kdf_name, pr, clean))
                    print(f"\n[!!! HIT P32_TRAILING !!!] pr={pr:.2f} | kdf={kdf_name} | mode={mode_label}")
                    print(f"  Clave: '{pwd_str[:60]}' -> Plaintext: {clean[:80]}")

print(f"\nTotal pruebas de descifrado ejecutadas sobre candados de 80B: {tested_ops * 2}")
print(f"Total hits legibles encontrados: {len(hits)}")

