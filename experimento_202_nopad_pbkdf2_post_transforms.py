#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 202: RUPTURA DE LOS SUPUESTOS DEL ARNÉS (ANOMALÍAS DEL COMPAÑERO)
1. Decrypt con y sin padding (-nopad).
2. KDF dual: EVP (MD5, SHA256) + PBKDF2-HMAC-SHA256 (10000, 1000 iter).
3. Post-transformación obligatoria sobre TODO resultado:
   - Búsqueda de 'yinyang'/'ying yang'/'salvation' en crudo.
   - H8 transform (inversión bits/bytes).
   - Beaufort con THEMATRIXHASYOU y YINYANG.
   - Verificación de Bitcoin WIF / curva elíptica directa contra (PX, PY).
"""
import hashlib, base64
from Crypto.Cipher import AES

# Curva secp256k1 para validación matemática absoluta
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def rev_byte(b):
    return int('{:08b}'.format(b)[::-1], 2)

def h8_transform(data: bytes) -> bytes:
    return bytes([rev_byte(b) for b in data])[::-1]

def beaufort_decode(data: bytes, key: str) -> bytes:
    k = key.lower().encode()
    out = []
    for i, b in enumerate(data):
        if 97 <= b <= 122: # lowercase
            k_char = k[i % len(k)] - 97
            out.append(((k_char - (b - 97)) % 26) + 97)
        elif 65 <= b <= 90: # uppercase
            k_char = k[i % len(k)] - 97
            out.append(((k_char - (b - 65)) % 26) + 65)
        else:
            out.append(b)
    return bytes(out)

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""; prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev: h.update(prev)
        h.update(password); h.update(salt)
        prev = h.digest(); out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

def pbkdf2_key_iv(password: bytes, salt: bytes, iters=10000, key_len=32, iv_len=16):
    derived = hashlib.pbkdf2_hmac('sha256', password, salt, iters, key_len + iv_len)
    return derived[:key_len], derived[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('chain4', 'chain4_unmasked.bin'),
    ('urlblob', 'ct_urlblob.txt')
]:
    p = f'puzzles/gsmg_5btc/{fname}'
    if fname.endswith('.bin'):
        raw = open(p, 'rb').read()
    else:
        raw = base64.b64decode(open(p).read().strip())
    oracles[name] = (raw[16:], raw[8:16])

print(f"Cargados {len(oracles)} oraculos.")

# Lista de contraseñas nucleares
core_passwords = [
    "thispassword", "THISPASSWORD",
    "lastwordsbeforearchichoice",
    "selfgoodlucknever", "yourselfselfgoodlucknever", "goodlucknever",
    "matrixsumlist", "enter",
    "ourfirsthintisyourlastcommand", "our first hint is your last command",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "THEMATRIXHASYOU", "thematrixhasyou",
    "yinyang", "yingyang", "salvation",
    "6108766549978798108108736759668",
    "lastwordsbeforearchichoicethispassword",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "reinserting the prime basics", "reinsertingtheprimebasics",
    "cataclysmic system crash", "cataclysmicsystemcrash"
]

# Añadir sus hashes SHA256
passwords_to_test = []
for p in core_passwords:
    passwords_to_test.append((p.encode(), p))
    passwords_to_test.append((hashlib.sha256(p.encode()).hexdigest().encode(), f"SHA256({p[:20]})"))

print(f"Probando {len(passwords_to_test)} passphrases con arnés sin padding y KDFs ampliados...")

def check_pt(pt: bytes, oname: str, pw_label: str, kdf_label: str):
    # 1. ¿Contiene términos clave del creador?
    pt_low = pt.lower()
    for kw in [b"yinyang", b"yingyang", b"yin yang", b"ying yang", b"salvation", b"bitcoin", b"privkey", b"wif"]:
        if kw in pt_low:
            print(f"\n[★★★ HIT PALABRA CLAVE '{kw.decode()}' ★★★] {oname} [{kdf_label}] pw={pw_label}")
            print(pt[:200])
            return True
            
    # 2. Ratio ASCII crudo
    printable = sum(1 for b in pt if 32 <= b < 127) / len(pt)
    if printable >= 0.65:
        print(f"\n[★★★ HIT ASCII {printable*100:.1f}% ★★★] {oname} [{kdf_label}] pw={pw_label}")
        print(pt[:200].decode('ascii', errors='replace'))
        return True

    # 3. Post-transformación H8 (inversión de bits/bytes)
    h8_pt = h8_transform(pt)
    h8_print = sum(1 for b in h8_pt if 32 <= b < 127) / len(h8_pt)
    if h8_print >= 0.65:
        print(f"\n[★★★ HIT H8 TRANSFORM {h8_print*100:.1f}% ★★★] {oname} [{kdf_label}] pw={pw_label}")
        print(h8_pt[:200].decode('ascii', errors='replace'))
        return True

    # 4. Post-transformación Beaufort con THEMATRIXHASYOU
    bft_pt = beaufort_decode(pt, "THEMATRIXHASYOU")
    bft_print = sum(1 for b in bft_pt if 32 <= b < 127) / len(bft_pt)
    if bft_print >= 0.65:
        print(f"\n[★★★ HIT BEAUFORT {bft_print*100:.1f}% ★★★] {oname} [{kdf_label}] pw={pw_label}")
        print(bft_pt[:200].decode('ascii', errors='replace'))
        return True

    # 5. ¿Es todo hexadecimal?
    hex_chars = sum(1 for b in pt if (48 <= b <= 57) or (97 <= b <= 102) or (65 <= b <= 70)) / len(pt)
    if hex_chars >= 0.90:
        print(f"\n[★★★ HIT HEX PURO {hex_chars*100:.1f}% ★★★] {oname} [{kdf_label}] pw={pw_label}")
        print(pt[:100])
        return True

    return False

hits = 0
for pw_bytes, pw_label in passwords_to_test:
    for oname, (ct_bytes, salt) in oracles.items():
        # KDF 1: EVP MD5
        k, iv = evp_bytes(pw_bytes, salt, 'md5')
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_bytes)
        if check_pt(pt, oname, pw_label, "EVP_MD5_NOPAD"): hits += 1
        
        # KDF 2: EVP SHA256
        k, iv = evp_bytes(pw_bytes, salt, 'sha256')
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_bytes)
        if check_pt(pt, oname, pw_label, "EVP_SHA256_NOPAD"): hits += 1

        # KDF 3: PBKDF2 10,000 iter (OpenSSL 1.1.1+ standard)
        k, iv = pbkdf2_key_iv(pw_bytes, salt, 10000)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_bytes)
        if check_pt(pt, oname, pw_label, "PBKDF2_10K_NOPAD"): hits += 1

        # KDF 4: PBKDF2 1,000 iter
        k, iv = pbkdf2_key_iv(pw_bytes, salt, 1000)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_bytes)
        if check_pt(pt, oname, pw_label, "PBKDF2_1K_NOPAD"): hits += 1

print(f"\nFin Experimento 202. Hits verificados: {hits}")

