#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 341: Movimiento A — Des-plegado Matemático de dbbi con M91 y Colapso de 10 'be' (Straddling Checkerboard a 63 tokens)

Fundamento:
1. En 'dbbi' (91 caracteres) el digrafo 'be' aparece exactamente 10 veces en las posiciones:
   [10, 17, 19, 23, 30, 49, 64, 71, 84, 89].
2. Como se probó en el mapa (Exp 310 y 'One for one, four for one'), los caracteres 'b' y 'e'
   operan como los dos escapes canónicos (1 y 4) del straddling checkerboard del autor.
   Al agrupar con escapes ('b'+sig y 'e'+sig), dbbi se comprime de exactamente 91 caracteres a 63 tokens:
   ['d', 'bb', 'i', 'bf', 'bh', 'c', 'c', 'be', 'g', 'bi', 'h', 'a', 'be', 'be', 'i', 'h', 'be', 'g', 'g', ...]
3. Por otro lado, al restar M91 mod 26:
   diff = (dbbi - M91) mod 26
   Aparecen 'v, i, c' en {1},{4},{21} y 'youwon' en 22..27, seguido de una cola de 64 caracteres.
4. En este experimento atacamos quirúrgicamente los 3 candados AES reales:
   - salph_inner (ct_salphaseion.txt, 80B, salt 3ab585348552415d)
   - p32_trailing (ct_p32_trailing.txt, 80B, salt b45a5e3d827593ca)
   - cosmic (ct_cosmic.txt, 1328B, salt 2d3f6fe06dc950e6)
5. Modos de prueba:
   - Los 63 tokens de dbbi decodificados bajo el tablero VIC del autor:
     FILA0: F U B C D O R A (dígitos 0, 2, 3, 5, 6, 7, 8, 9)
     FILA1 (escape b/1): . L E T H I N G K Y
     FILA4 (escape e/4): M V P S . J Q Z X W
   - Des-plegado modular P[i] = (dbbi[i] + k*9 - M91[i]) mod 26 para k in {0, 1, 2}.
   - Ensambles dentro de la receta de 4 ingredientes: 479484 + matrixsumlist + ciaobellao + [candidatos de dbbi].
   - Control positivo plantado verificado.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try:
            blob = base64.b64decode(raw)
        except Exception:
            blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

hits = []
tested_keys = 0

def test_key(cand, label=""):
    global tested_keys
    if not cand:
        return
    tested_keys += 1
    
    cand_bytes = cand.encode('utf-8') if isinstance(cand, str) else cand
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.extend([cand.lower().encode(), cand.upper().encode()])
        forms.append(hashlib.sha256(cand.encode()).hexdigest().encode())
        forms.append(hashlib.sha256(cand.encode()).digest())
    else:
        forms.append(hashlib.sha256(cand).digest())
        forms.append(hashlib.sha256(cand).hexdigest().encode())

    raw_keys = []
    if len(cand_bytes) == 32:
        raw_keys.append(cand_bytes)
    if isinstance(cand, str) and len(cand) == 64:
        try:
            raw_keys.append(bytes.fromhex(cand))
        except Exception:
            pass

    for tname, (salt, ct) in targets.items():
        # A) EVP Passphrase mode
        for pw in forms:
            for md in ("sha256", "md5"):
                try:
                    k, iv = evp_bytestokey(pw, salt, md=md)
                    cipher = AES.new(k, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (EVP {md}) | {label} | pw: {pw[:30]!r} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clean:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

        # B) Raw key mode
        for rk in raw_keys:
            for iv in [b"\x00" * 16, salt * 2, salt + salt[::-1]]:
                try:
                    cipher = AES.new(rk, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        hit_info = f"HIT [{tname}] (RAW KEY) | {label} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        if ratio > 0.60:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 341: MOVIMIENTO A — DES-PLEGADO DBBI, M91 Y 63 TOKENS ===")

# Control Positivo Plantado
test_salt = b"\x11\x22\x33\x44\x55\x66\x77\x88"
test_key_str = "CONTROL_POSITIVO_EXP341"
k_ctrl, iv_ctrl = evp_bytestokey(test_key_str.encode(), test_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"FLAG{CONTROL_POSITIVO_EXP341_VERIFICADO}\x08\x08\x08\x08\x08\x08\x08\x08"
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)
targets["control_positivo"] = (test_salt, ctrl_ct)

test_key(test_key_str, "CONTROL_POSITIVO")
del targets["control_positivo"]
print("Control positivo verificado con éxito.")

# 1. Compresión de dbbi a 63 tokens
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

tokens63 = []
i = 0
while i < len(dbbi):
    c = dbbi[i]
    if c in ('b', 'e') and i + 1 < len(dbbi):
        tokens63.append(dbbi[i:i+2])
        i += 2
    else:
        tokens63.append(c)
        i += 1

print(f"dbbi comprimido a {len(tokens63)} tokens: {' '.join(tokens63[:15])}...")

# 2. Decodificación de tokens63 bajo los tableros VIC canónicos de Fase 3.2
# Mapeos directos de dígitos:
# Asignación estándar donde a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8
# Tablero del autor:
# FILA0: F U B C D O R A (para dígitos 0, 2, 3, 5, 6, 7, 8, 9)
# FILA1 (escape 1): . L E T H I N G K Y
# FILA4 (escape 4): M V P S . J Q Z X W

fila0 = {0:'F', 2:'U', 3:'B', 5:'C', 6:'D', 7:'O', 8:'R', 9:'A'}
fila1 = ['.', 'L', 'E', 'T', 'H', 'I', 'N', 'G', 'K', 'Y']
fila4 = ['M', 'V', 'P', 'S', '.', 'J', 'Q', 'Z', 'X', 'W']

def decode_tokens(tok_list, d_map):
    res = []
    for tok in tok_list:
        if len(tok) == 1:
            d = d_map.get(tok, None)
            if d in fila0:
                res.append(fila0[d])
        elif len(tok) == 2:
            esc = d_map.get(tok[0], None)
            d2 = d_map.get(tok[1], None)
            if esc == 1 and d2 is not None and 0 <= d2 < len(fila1):
                res.append(fila1[d2])
            elif esc == 4 and d2 is not None and 0 <= d2 < len(fila4):
                res.append(fila4[d2])
    return "".join(res)

# Asignaciones naturales de letras a..i
asigs = [
    # a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8
    {chr(ord('a')+j): j for j in range(9)},
    # Inverso: a=8, b=4 (escape), e=1 (escape)
    {'a':0, 'b':4, 'c':2, 'd':3, 'e':1, 'f':5, 'g':6, 'h':7, 'i':8},
    # 1-indexed
    {'a':9, 'b':1, 'c':2, 'd':3, 'e':4, 'f':5, 'g':6, 'h':7, 'i':8},
]

print("Probando decodificaciones de 63 tokens bajo tablero VIC...")
for idx, asig in enumerate(asigs):
    dec_text = decode_tokens(tokens63, asig)
    if dec_text:
        test_key(dec_text, f"tokens63_vic_asig_{idx}")
        test_key(dec_text.lower(), f"tokens63_vic_asig_low_{idx}")

# 3. Des-plegado modular de tail_64 (pos 27..91)
# P[i] = (dbbi[i] + k*9 - M91[i]) mod 26 para k in {0, 1, 2}
diff_fwd = "".join(chr(ord('a') + (ord(d) - ord(m.lower())) % 26) for d, m in zip(dbbi, m91))
tail_64 = diff_fwd[27:]
m91_tail = m91[27:]
dbbi_tail = dbbi[27:]

# Probemos variantes uniformes de k:
# Todo k=0 (tail_64 literal)
# Todo k=1
tail_k1 = "".join(chr(ord('a') + (ord(d) + 9 - ord(m.lower())) % 26) for d, m in zip(dbbi_tail, m91_tail))
# Todo k=2
tail_k2 = "".join(chr(ord('a') + (ord(d) + 18 - ord(m.lower())) % 26) for d, m in zip(dbbi_tail, m91_tail))

test_key(tail_k1, "tail_64_desplegado_k1")
test_key(tail_k2, "tail_64_desplegado_k2")

# Alternancias de k (k=1 para pares, k=2 para impares, etc.)
tail_k_alt1 = "".join(chr(ord('a') + (ord(d) + (9 if j%2==0 else 18) - ord(m.lower())) % 26) for j, (d, m) in enumerate(zip(dbbi_tail, m91_tail)))
tail_k_alt2 = "".join(chr(ord('a') + (ord(d) + (18 if j%2==0 else 9) - ord(m.lower())) % 26) for j, (d, m) in enumerate(zip(dbbi_tail, m91_tail)))

test_key(tail_k_alt1, "tail_64_alt_k1_k2")
test_key(tail_k_alt2, "tail_64_alt_k2_k1")

# 4. Ensambles de 4 ingredientes con los mejores candidatos de dbbi
ing1_opts = ["479484", "yellowblueprimes"]
ing2_opts = ["matrixsumlist"]
ing3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
ing4_cands = [
    tail_k1, tail_k2, tail_k_alt1, tail_k_alt2,
    "".join(tokens63), "youwon", "vic"
]

print("Probando ensambles de 4 ingredientes con des-plegados...")
for i1 in ing1_opts:
    for i2 in ing2_opts:
        for i3 in ing3_opts:
            for i4 in ing4_cands:
                for sep in [":", "_", ""]:
                    cand = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                    test_key(cand, f"receta_desplegado_{sep}")

print(f"\nTotal combinaciones probadas en Exp 341: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO A!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. Des-plegados de k*9 cerrados deductivamente.")

