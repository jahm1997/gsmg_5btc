#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 168: La Cola de 64 Caracteres (tail_64), el Cifrador VIC y las Claves de Half & Better Half.
Evaluación Profunda de:
- tail_64 (64 chars) y sus mitades Half 1 (32 chars) y Half 2 (32 chars).
- Conversión Base 26 a 32 bytes enteros y derivación estricta de direcciones Bitcoin SECP256k1 vs W1 (GSMG) y W2 (Lucy).
- Codificación VIC (straddles 1 y 4) -> 104 dígitos decimales y sus representaciones en bytes.
- Descifrado de sustitución polialfabética (Vigenère y Beaufort) con claves de Fase 3.2.
- Evaluación como passphrases en salph_inner (80B) y p32_trailing (80B).
- Inserción como el 4º ingrediente 'yinyang' en ct_cosmic.txt (1328B).

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import json
import base64
import hashlib
import ecdsa
from Crypto.Hash import RIPEMD160
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

# Target Wallets
W1_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
W1_HASH160 = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"

W2_ADDR = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
W2_HASH160 = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

def hash160_bytes(data):
    h = RIPEMD160.new()
    h.update(hashlib.sha256(data).digest())
    return h.digest()

def check_privkey_against_wallets(priv_bytes):
    if len(priv_bytes) != 32:
        return None
    try:
        sk = ecdsa.SigningKey.from_string(priv_bytes, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        # Comprimida
        pub_comp = (b'\x02' if vk.pubkey.point.y() % 2 == 0 else b'\x03') + vk.pubkey.point.x().to_bytes(32, 'big')
        h160_comp = hash160_bytes(pub_comp).hex()
        # No comprimida
        pub_uncomp = b'\x04' + vk.to_string()
        h160_uncomp = hash160_bytes(pub_uncomp).hex()
        
        for h160, is_comp in [(h160_comp, True), (h160_uncomp, False)]:
            if h160 == W1_HASH160:
                return f"HIT W1 (GSMG, comp={is_comp})"
            if h160 == W2_HASH160:
                return f"HIT W2 (Lucy, comp={is_comp})"
    except Exception:
        pass
    return None

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# 1. Obtención exacta de tail_64
dbbi = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))["dbbi"]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

diff = []
for cd, cm in zip(dbbi, m91):
    vd = ord(cd) - ord('a')
    vm = ord(cm) - ord('A')
    diff.append(chr(ord('a') + ((vd - vm) % 26)))

res_can = "".join(diff)
tail_64 = res_can[27:]
half_1 = tail_64[:32]
half_2 = tail_64[32:]

print(f"Tail 64: {tail_64} (len {len(tail_64)})")
print(f"Half 1:  {half_1} (len {len(half_1)})")
print(f"Half 2:  {half_2} (len {len(half_2)})")

# 2. Análisis Base 26 a 32 bytes para BTC
wallet_hits = []

def b26_to_int(s):
    n = 0
    for c in s.lower():
        n = n * 26 + (ord(c) - ord('a'))
    return n

# Probar half_1, half_2, tail_64
for label, s in [("half_1", half_1), ("half_2", half_2), ("tail_64", tail_64)]:
    n = b26_to_int(s)
    # big endian 32B
    try:
        b_be = n.to_bytes(32, 'big')
        hit = check_privkey_against_wallets(b_be)
        if hit: wallet_hits.append((label, "BE", hit, b_be.hex()))
    except: pass
    try:
        b_le = n.to_bytes(32, 'little')
        hit = check_privkey_against_wallets(b_le)
        if hit: wallet_hits.append((label, "LE", hit, b_le.hex()))
    except: pass

# 3. Codificación VIC Checkerboard (straddles 1 y 4)
table = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
    '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
inv_table = {v: k for k, v in table.items() if v != '.'}

vic_digits = "".join(inv_table[c.upper()] for c in tail_64)
print(f"VIC Digits de tail_64 (len {len(vic_digits)}): {vic_digits}")
vic_half_1 = vic_digits[:len(vic_digits)//2]
vic_half_2 = vic_digits[len(vic_digits)//2:]

# Probar conversión de vic_digits a clave BTC
try:
    n_vic = int(vic_digits)
    b_vic = n_vic.to_bytes(32, 'big')
    hit = check_privkey_against_wallets(b_vic)
    if hit: wallet_hits.append(("vic_digits", "BE", hit, b_vic.hex()))
except: pass

print(f"Aciertos de Claves Privadas Bitcoin directas: {len(wallet_hits)}")
for wh in wallet_hits:
    print(f"  [★★★ WALLET HIT: {wh} ★★★]")

# 4. Sustitución Vigenère y Beaufort de tail_64
keys_p32 = [
    "THEMATRIXHASYOU",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "CIAOBELLAO",
    "HALFANDBETTERHALF",
    "THISPASSWORD",
    "POINTTOYIN",
    "YELLOWBLUE",
    "ARCHICHOICE",
    "THEONE",
    "GSMG",
    "REINSERTPRIMES",
    "PRIMEBASICS"
]

def vigenere_dec(ct, key):
    res = []
    key = key.lower()
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        res.append(chr((ord(c) - ord(k)) % 26 + ord('a')))
    return ''.join(res)

def beaufort_dec(ct, key):
    res = []
    key = key.lower()
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        res.append(chr((ord(k) - ord(c)) % 26 + ord('a')))
    return ''.join(res)

decoded_variants = set()
for k in keys_p32:
    v = vigenere_dec(tail_64, k)
    b = beaufort_dec(tail_64, k)
    decoded_variants.add(v)
    decoded_variants.add(b)
    decoded_variants.add(v[:32])
    decoded_variants.add(v[32:])
    decoded_variants.add(b[:32])
    decoded_variants.add(b[32:])

# 5. Generación masiva de passphrases para salph_inner y p32_trailing
passphrases_80b = set()

# Raw y mitades
for s in [tail_64, half_1, half_2, f"{half_1}{half_2}", f"{half_2}{half_1}", vic_digits, vic_half_1, vic_half_2]:
    passphrases_80b.add(s)
    passphrases_80b.add(s.upper())
    passphrases_80b.add(hashlib.sha256(s.encode()).hexdigest())
    passphrases_80b.add(hashlib.sha256(s.upper().encode()).hexdigest())

# Decodificadas
for dv in decoded_variants:
    passphrases_80b.add(dv)
    passphrases_80b.add(dv.upper())
    passphrases_80b.add(hashlib.sha256(dv.encode()).hexdigest())

# Cruces con thispassword y ciaobellao
for base in [tail_64, half_1, half_2, vic_digits]:
    for kw in ["thispassword", "ciaobellao", "479484", "matrixsumlist"]:
        passphrases_80b.add(f"{base}{kw}")
        passphrases_80b.add(f"{kw}{base}")
        passphrases_80b.add(hashlib.sha256(f"{base}{kw}".encode()).hexdigest())

print(f"Total passphrases a probar en oráculos de 80B: {len(passphrases_80b)}")

total_ops_80b = 0
hits_80b = []

oracles_80b = {
    "salph_inner": (salph_salt, salph_ct),
    "p32_trailing": (p32_salt, p32_ct),
}

for oname, (salt, ct) in oracles_80b.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in passphrases_80b:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops_80b += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits_80b.append((oname, md, cand, clean))
            except Exception:
                pass

# 6. Evaluación como 4º Ingrediente 'yinyang' en ct_cosmic.txt
print(f"\n--- Probando tail_64 y variantes como 'yinyang' en Receta Cósmica ---")
ybp_list = ["479484", "484479", "963", "yellowblueprimes"]
msl_val = "6108766549978798108108736759668"
lwbac_val = "ciaobellao"

yinyang_cands = [tail_64, tail_64.upper(), half_1, half_2, vic_digits] + list(decoded_variants)[:20]

cosmic_ops = 0
cosmic_hits = []

for yy in yinyang_cands:
    for ybp in ybp_list:
        for sep in ["", "_", " "]:
            combo = f"{ybp}{sep}{msl_val}{sep}{lwbac_val}{sep}{yy}"
            pw_variants_cosmic = [combo, hashlib.sha256(combo.encode()).hexdigest()]
            for p_cos in pw_variants_cosmic:
                p_b = p_cos.encode("utf-8")
                for md in ("sha256", "md5"):
                    cosmic_ops += 1
                    try:
                        k, iv = openssl_kdf(p_b, cosmic_salt, md=md)
                        cipher = AES.new(k, AES.MODE_CBC, iv)
                        pt = cipher.decrypt(cosmic_ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                            clean = pt[:-pad]
                            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                            ratio = printable / len(clean) if clean else 0
                            if ratio >= 0.70 or b"5" in clean[:5] or b"L" in clean[:5] or b"K" in clean[:5]:
                                print(f"\n[★★★ HIT CÓSMICO ★★★]")
                                print(f"Combo: {combo[:60]}... | KDF: {md}")
                                print(f"Plaintext ({len(clean)}B): {clean[:100]}")
                                cosmic_hits.append((md, combo, clean))
                    except Exception:
                        pass

print(f"\n==========================================")
print(f"Total operaciones 80B evaluadas: {total_ops_80b} | Hits: {len(hits_80b)}")
print(f"Total operaciones Cósmicas evaluadas: {cosmic_ops} | Hits: {len(cosmic_hits)}")
print(f"Total hits de claves Bitcoin directas: {len(wallet_hits)}")

