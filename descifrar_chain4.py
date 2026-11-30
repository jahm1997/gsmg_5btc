#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Intentar descifrar chain4_unmasked.bin (formato openssl 'Salted__')."""
import hashlib
from Crypto.Cipher import AES

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
raw = open(f"{base}\\chain4_unmasked.bin", "rb").read()
print(f"chain4_unmasked.bin: {len(raw)} bytes, cabecera={raw[:8]!r}")
assert raw[:8] == b"Salted__"
salt = raw[8:16]
ct = raw[16:]
print(f"salt={salt.hex()}  ciphertext={len(ct)} bytes")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md='md5'):
    h = hashlib.new(md)
    out = b""; prev = b""
    while len(out) < key_len + iv_len:
        prev = h.copy(); prev.update(prev.digest() if out else b"")
        prev = hashlib.new(md, (prev.digest() if out else b"") + passphrase + salt).digest()
        out += prev
    return out[:key_len], out[key_len:key_len+iv_len]

def printable_ratio(b):
    return sum(1 for x in b if 32 <= x < 127) / max(1, len(b))

def try_pass(passphrase, md, label):
    k, iv = evp_bytes_to_key(passphrase, salt, md=md)
    pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
    # quitar padding
    try:
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
            pt = pt[:-pad]
    except Exception:
        pass
    r = printable_ratio(pt)
    if r > 0.85:
        print(f"\n  ★★ POSIBLE DESCIFRADO [{label}] ratio={r:.0%}:")
        print(f"     {pt[:500]!r}")
        return pt
    return None

passphrases = [
    "thispassword", "lastwordsbeforearchichoice", "lastwordsbeforearchichoice",
    "matrixsumlist", "enter", "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "THEMATRIXHASYOU", "thematrixhasyou", "hereismysecret", "causality",
    "theone", "iamtheone", "secondanswer", "yourlastcommand",
    "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
    "SalPhaseIon", "salphaseion", "ALPHANOISES", "alphanoises",
    "redpill", "entertherabbithole", "leavethematrix",
    "itisonlywiththeheartthatoneseesrightlywhatisessentialisinvisibletotheeye",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
]
# añadir sha256 de cada una (el puzzle usa sha256 como contraseña)
extra = [hashlib.sha256(p.encode()).hexdigest() for p in list(passphrases)]
passphrases += extra

# la clave maestra XOR como hex string
passphrases.append("818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402")

hit = False
for p in passphrases:
    for md in ('md5', 'sha256'):
        r = try_pass(p.encode(), md, f"pass={p[:40]!r} kdf={md}")
        if r: hit = True

# también: clave directa 818af53d... con IV=salt
try:
    mk = bytes.fromhex("818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402")
    pt = AES.new(mk, AES.MODE_CBC, salt + b"\x00"*8).decrypt(ct)
    if printable_ratio(pt) > 0.85:
        print(f"  ★★ clave directa master: {pt[:500]!r}"); hit = True
except Exception as e:
    pass

print("\nResultado:", "🎉 DESCIFRADO" if hit else "ninguna contraseña conocida lo descifra.")
