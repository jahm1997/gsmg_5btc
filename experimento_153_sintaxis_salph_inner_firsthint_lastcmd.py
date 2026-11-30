#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 153: Sintaxis y Ensamble de 'thispassword' + 'our first hint is your last command' + 'enter' + 'anstoo'
Prueba exhaustiva de la formulación exacta de contraseña en salph_inner, p32_trailing y cosmic.
"""

import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(passphrase)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

# Componentes de First Hint
first_hints = [
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "The seed is planted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "Nice to see you around! Good luck little bunny hunter ;)",
    "Nice to see you around! Good luck little bunny hunter",
    "good luck little bunny hunter",
    "HASHTHETEXT",
    "hashthetext",
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "roses are white but often red",
    "Go back to the first puzzle piece without further ado.",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "beware that the rabbits nest may contain a whole lot more",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "OUR FIRST HINT IS YOUR LAST COMMAND",
]

# Componentes de Last Command
last_commands = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "SHA256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)",
    "sha256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)",
    "HASHTHETEXT",
    "hashthetext",
    "openssl enc -aes-256-cbc -d -a",
    "openssl",
    "ciao bella o",
    "ciaobellao",
    "CIAO BELLA O",
    "theone",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "giveitjustonesecond",
    "enter",
    "ENTER",
    "thispassword",
    "THISPASSWORD",
    "anstoo",
    "ANSTOO",
]

# Construir pares y combinaciones
passphrases = set()

# 1. Cada token individual (literal, mayúscula, minúscula, sha256hex, sha256bytes)
for token in first_hints + last_commands:
    passphrases.add(token)
    passphrases.add(hashlib.sha256(token.encode('utf-8')).hexdigest())

# 2. Combinaciones sintácticas First Hint + Last Command
separators = ["", " ", "\n", ":", "_", "-", "/", "\\", "+"]
for fh in first_hints:
    for lc in last_commands:
        for sep in separators:
            comb1 = f"{fh}{sep}{lc}"
            comb2 = f"{lc}{sep}{fh}"
            passphrases.add(comb1)
            passphrases.add(comb2)
            passphrases.add(hashlib.sha256(comb1.encode('utf-8')).hexdigest())
            passphrases.add(hashlib.sha256(comb2.encode('utf-8')).hexdigest())

# 3. Flanqueo con 'thispassword', 'enter', 'anstoo'
sub_cands = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "ciaobellao",
    "HASHTHETEXT",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
]

for sc in sub_cands:
    passphrases.add(f"thispassword{sc}")
    passphrases.add(f"thispassword {sc}")
    passphrases.add(f"thispassword\n{sc}")
    passphrases.add(f"{sc}enter")
    passphrases.add(f"{sc} enter")
    passphrases.add(f"{sc}\nenter")
    passphrases.add(f"thispassword{sc}enter")
    passphrases.add(f"thispassword {sc} enter")
    passphrases.add(f"thispassword\n{sc}\nenter")
    passphrases.add(f"{sc}anstoo")
    passphrases.add(f"{sc} anstoo")
    passphrases.add(f"sha256({sc})")
    passphrases.add(f"SHA256({sc})")

# 4. Doble hash (sha256 ans too)
for p in list(passphrases):
    if len(p) == 64 and all(c in '0123456789abcdefABCDEF' for c in p):
        # sha256 del hash hex
        passphrases.add(hashlib.sha256(p.encode('utf-8')).hexdigest())
        # sha256 de los bytes del hash
        try:
            raw_bytes = bytes.fromhex(p)
            passphrases.add(hashlib.sha256(raw_bytes).hexdigest())
            passphrases.add(hashlib.sha256(raw_bytes).digest())
        except:
            pass

print(f"Total de passphrases únicas generadas: {len(passphrases)}")

# Evaluador
def check_pkcs7(pt):
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt.endswith(bytes([pad]) * pad):
            return True, pt[:-pad]
    return False, pt

def is_meaningful(b):
    if not b: return False
    # Ver si contiene palabras clave del puzzle o alta ratio ASCII imprimible
    printable = sum(1 for x in b if 32 <= x <= 126 or x in (10, 13, 9))
    ratio = printable / len(b)
    if ratio >= 0.70:
        return True
    # Revisar si contiene firmas conocidas: bitcoin, private, 5k, 5J, L, K, gsmg, etc.
    low = b.lower()
    for kw in [b'salted__', b'u2fsdgvk', b'bitcoin', b'private', b'gsmg', b'half', b'better', b'yinyang', b'yin', b'yang']:
        if kw in low:
            return True
    return False

hits = []
kdfs = [('sha256', 32, 16), ('md5', 32, 16)]

total_ops = 0
for target_name, (salt, ct) in targets.items():
    print(f"Evaluando oráculo: {target_name} ({len(ct)} bytes CT)...")
    for pw in passphrases:
        pw_bytes = pw if isinstance(pw, bytes) else str(pw).encode('utf-8', errors='ignore')
        for md_name, klen, ivlen in kdfs:
            total_ops += 1
            key, iv = evp_openssl(pw_bytes, salt, md=md_name, key_len=klen, iv_len=ivlen)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            valid_pad, clean = check_pkcs7(pt)
            if valid_pad and is_meaningful(clean):
                hits.append((target_name, md_name, pw, clean))
                print(f"🎉 HIT EN {target_name}! KDF={md_name} | PW={pw[:50]}... | Text={clean[:60]}")

print("\n" + "="*60)
print(f"RESUMEN FINAL EXPERIMENTO 153:")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE: {h}")
else:
    print("0 hits legibles encontrados.")

