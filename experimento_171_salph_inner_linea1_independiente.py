#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 171: Análisis Forense de salph_inner partido por 'enter' —
Evaluación de Línea 1 (32B CT) como Cifrado Independiente y Oráculo de Clave Privada Directa.

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import base64
import hashlib
import ecdsa
from Crypto.Hash import RIPEMD160
from Crypto.Cipher import AES

# 1. Cargar las dos líneas Base64 de salph_inner
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
b64_line2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

raw_line1 = base64.b64decode(b64_line1)
assert len(raw_line1) == 48, f"Error: len line1 = {len(raw_line1)}"
assert raw_line1[:8] == b"Salted__"
salt_l1 = raw_line1[8:16]
ct_l1 = raw_line1[16:]
assert len(ct_l1) == 32, f"Error: ct_l1 len = {len(ct_l1)}"

raw_line2 = base64.b64decode(b64_line2)
assert len(raw_line2) == 48, f"Error: len line2 = {len(raw_line2)}"
ct_l2 = raw_line2 # 48 bytes (3 bloques)

# Cifrado completo (80 bytes)
full_b64 = b64_line1 + b64_line2
raw_full = base64.b64decode(full_b64)
assert raw_full[:8] == b"Salted__"
salt_full = raw_full[8:16]
ct_full = raw_full[16:]
assert len(ct_full) == 80

print(f"Línea 1 cargada: Salt={salt_l1.hex()}, CT={len(ct_l1)} bytes (2 bloques AES)")
print(f"Línea 2 cargada: CT={len(ct_l2)} bytes (3 bloques AES)")
print(f"Cifrado Completo: Salt={salt_full.hex()}, CT={len(ct_full)} bytes (5 bloques AES)")

# Target Wallets
W1_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
W1_HASH160 = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"

W2_ADDR = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
W2_HASH160 = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

def hash160_bytes(data):
    h = RIPEMD160.new()
    h.update(hashlib.sha256(data).digest())
    return h.digest()

def check_privkey(priv_bytes):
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

# Catálogo histórico exhaustivo de contraseñas de todas las fases
base_phrases = [
    # Fase 1
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    # Fase 2
    "causality",
    "causalitySafenetLunaHSM11110",
    # Fase 3
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    # Fase 3.2
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "oneforonefourforone",
    "One for one, four for one",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "halfandbetterhalf",
    "half and better half",
    "half",
    "betterhalf",
    "ciaobellao",
    "ciao bella o",
    "theone",
    # SalPhaseIon
    "matrixsumlist",
    "6108766549978798108108736759668",
    "lastwordsbeforearchichoice",
    "thispassword",
    "this password",
    "cfob",
    "enter",
    "479484",
    "479",
    "484",
    "963",
    "yellowblueprimes",
    "shabef",
    "anstoo",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    # El Poema 2020
    "Roses are White but often Red.",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "yellowhasanumberandsodoesblue",
    "Hush hush.",
    "hushhush",
    # El sentimiento de salvación
    "salvation",
    "SalPhaseIon",
    "salphaseion",
    "cosmicduality",
    "Cosmic Duality",
    "yinyang",
    "yin yang",
    # Tail 64
    "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga",
    "xcpkwgbnaxdgjgdunnvmpabtafpaaxmj",
    "ylzbuwerdnxydeskuobxcamvdjlqtsga",
]

# Construcción de variantes
candidates = set()
for p in base_phrases:
    candidates.add(p)
    candidates.add(p.lower())
    candidates.add(p.upper())
    candidates.add(p.replace(" ", ""))
    b = p.encode("utf-8")
    h256 = hashlib.sha256(b).hexdigest()
    candidates.add(h256)
    candidates.add(h256.upper())
    h_md5 = hashlib.md5(b).hexdigest()
    candidates.add(h_md5)

# Cruces de pares nucleares: thispassword + X, 479484 + X, enter + X
nucleares = ["thispassword", "479484", "ciaobellao", "enter", "matrixsumlist", "salvation"]
for n in nucleares:
    for p in base_phrases[:25]:
        candidates.add(f"{n}{p}")
        candidates.add(f"{p}{n}")
        candidates.add(f"{n}_{p}")
        candidates.add(f"{n}\n{p}")
        candidates.add(hashlib.sha256(f"{n}{p}".encode()).hexdigest())

print(f"Total candidatos únicos a evaluar en Exp 171: {len(candidates)}")

total_ops = 0
hits_pad = []
hits_raw_btc = []
hits_printable_raw = []

for cand in candidates:
    pw_bytes = cand.encode("utf-8")
    for md in ("sha256", "md5"):
        total_ops += 1
        try:
            k, iv = openssl_kdf(pw_bytes, salt_l1, md=md)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            pt_l1 = cipher.decrypt(ct_l1)
            
            # Chequeo 1: Padding PKCS#7 en Línea 1 (32B CT)
            pad = pt_l1[-1]
            if 1 <= pad <= 16 and pt_l1.endswith(bytes([pad]) * pad):
                clean = pt_l1[:-pad]
                printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                ratio = printable / len(clean) if clean else 0
                if ratio >= 0.70 or len(clean) in (16, 32):
                    print(f"\n[★★★ HIT PKCS#7 EN LÍNEA 1 (kdf={md}) ★★★]")
                    print(f"Password: {cand[:80]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                    hits_pad.append(("Línea 1", md, cand, clean))
            
            # Chequeo 2: Raw 32 bytes de Línea 1 como Clave Privada de Bitcoin
            btc_hit = check_privkey(pt_l1)
            if btc_hit:
                print(f"\n[★★★★★ ¡¡¡JACKPOT BITCOIN EN LÍNEA 1 RAW!!! ★★★★★]")
                print(f"Password: {cand}")
                print(f"Detalle: {btc_hit} | Clave Privada Hex: {pt_l1.hex()}")
                hits_raw_btc.append((md, cand, btc_hit, pt_l1.hex()))
                
            # Chequeo 3: Raw 32 bytes de Línea 1 como Texto ASCII sin padding
            printable_raw = sum(1 for b in pt_l1 if 32 <= b <= 126 or b in (10, 13))
            ratio_raw = printable_raw / 32
            if ratio_raw >= 0.70:
                print(f"\n[★★★ HIT TEXTO ASCII RAW (32B) EN LÍNEA 1 ★★★]")
                print(f"Password: {cand[:80]}")
                print(f"Texto ({ratio_raw:.2f}): {pt_l1}")
                hits_printable_raw.append((md, cand, pt_l1))

            # Chequeo 4: Descifrado del Ciphertext Completo de 80B
            k_full, iv_full = openssl_kdf(pw_bytes, salt_full, md=md)
            cipher_full = AES.new(k_full, AES.MODE_CBC, iv_full)
            pt_full = cipher_full.decrypt(ct_full)
            pad_full = pt_full[-1]
            if 1 <= pad_full <= 16 and pt_full.endswith(bytes([pad_full]) * pad_full):
                clean_full = pt_full[:-pad_full]
                printable_full = sum(1 for b in clean_full if 32 <= b <= 126 or b in (10, 13))
                ratio_full = printable_full / len(clean_full) if clean_full else 0
                if ratio_full >= 0.70 or len(clean_full) in (32, 64):
                    print(f"\n[★★★ HIT PKCS#7 EN CIFRADO COMPLETO (80B) ★★★]")
                    print(f"Password: {cand[:80]}")
                    print(f"Plaintext ({len(clean_full)}B, ratio={ratio_full:.2f}): {clean_full}")
                    hits_pad.append(("Completo 80B", md, cand, clean_full))

        except Exception:
            pass

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas en Exp 171: {total_ops}")
print(f"Aciertos con Padding PKCS#7 válido: {len(hits_pad)}")
print(f"Aciertos de Clave Privada Bitcoin directa: {len(hits_raw_btc)}")
print(f"Aciertos de Texto ASCII Raw (32B): {len(hits_printable_raw)}")
if not hits_pad and not hits_raw_btc and not hits_printable_raw:
    print("Ninguna combinación abrió Línea 1 ni el Cifrado Completo de salph_inner.")

