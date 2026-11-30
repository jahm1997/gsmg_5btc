#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 156: Inserción de ceros ('o' = 0) en dbbi y faed usando las máscaras
descubiertas y posterior conversión Decimal -> Hex -> ASCII (método agda/cfob).
1. faed (570 chars): en sus 144 posiciones coprimas, reemplazar por 'o' cuando el bit sea 0 (o 1).
2. dbbi (91 chars): en sus 24 posiciones primas, reemplazar por 'o' según amarillo/azul.
3. Convertir a Decimal -> Hex -> ASCII y evaluar si emerge texto en inglés o la clave.
"""
import base64, binascii, hashlib, json, math, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)

dbbi = d["dbbi"]
faed = d["faed"]
abba1 = d["abba1"]
enter_bits = "".join(bin(ord(c))[2:].rjust(8, '0') for c in "enter")
bits_144 = abba1.replace("a", "0").replace("b", "1") + enter_bits
coprimes_570 = [i for i in range(1, 571) if math.gcd(i, 570) == 1]

# Mapeo a..i -> 1..9, o -> 0
MAP_DIGITS = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
MAP_DIGITS['o'] = '0'

def to_hex_ascii(s):
    try:
        d_str = "".join(MAP_DIGITS.get(c, '0') for c in s)
        n = int(d_str)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = '0' + h
        raw = binascii.unhexlify(h)
        pr = sum(1 for b in raw if 32 <= b < 127) / max(1, len(raw))
        txt = raw.decode("latin1", errors="ignore")
        return raw, txt, pr, h
    except:
        return b"", "", 0.0, ""

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    h = hashlib.sha256(pw.encode()).hexdigest()
    passwords.add(h)

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]):
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡DESCIFRADO EXITOSO EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

# 1. faed con ceros en los 144 coprimos segun bits_144
faed_chars_0 = list(faed)
faed_chars_1 = list(faed)
for idx, b in zip(coprimes_570, bits_144):
    if b == '0':
        faed_chars_0[idx - 1] = 'o'
    else:
        faed_chars_1[idx - 1] = 'o'

s_faed_0 = "".join(faed_chars_0)
s_faed_1 = "".join(faed_chars_1)

r0, t0, pr0, h0 = to_hex_ascii(s_faed_0)
r1, t1, pr1, h1 = to_hex_ascii(s_faed_1)

print(f"faed bit=0 a 'o': ratio {pr0:.4f}, len raw {len(r0)}, primeros bytes: {t0[:30]}")
print(f"faed bit=1 a 'o': ratio {pr1:.4f}, len raw {len(r1)}, primeros bytes: {t1[:30]}")

test_pw(t0[:64], "faed_t0_64")
test_pw(t1[:64], "faed_t1_64")
test_pw(h0[:64], "faed_h0_64")
test_pw(h1[:64], "faed_h1_64")

# 2. Solo los 144 coprimos de faed convertidos a hex
c144_0 = "".join('o' if b == '0' else faed[idx - 1] for idx, b in zip(coprimes_570, bits_144))
c144_1 = "".join('o' if b == '1' else faed[idx - 1] for idx, b in zip(coprimes_570, bits_144))

rc0, tc0, prc0, hc0 = to_hex_ascii(c144_0)
rc1, tc1, prc1, hc1 = to_hex_ascii(c144_1)
print(f"coprimes 144 bit=0 a 'o': ratio {prc0:.4f}, text: '{tc0[:40]}'")
print(f"coprimes 144 bit=1 a 'o': ratio {prc1:.4f}, text: '{tc1[:40]}'")

test_pw(tc0, "c144_tc0")
test_pw(tc1, "c144_tc1")
test_pw(tc0[:64], "c144_tc0_64")
test_pw(tc1[:64], "c144_tc1_64")

# 3. dbbi con los 24 primos reemplazados por 'o'
primes_91 = [i for i in range(1, 92) if math.gcd(i, 91) > 1 or i in [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]]
dbbi_chars_p = list(dbbi)
for p in [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89]:
    dbbi_chars_p[p - 1] = 'o'

s_dbbi_p = "".join(dbbi_chars_p)
r_db, t_db, pr_db, h_db = to_hex_ascii(s_dbbi_p)
print(f"dbbi 24 primos a 'o': ratio {pr_db:.4f}, text: '{t_db[:40]}'")

test_pw(t_db, "dbbi_t_db")
test_pw(h_db, "dbbi_h_db")

print("Experimento 156 finalizado.")

