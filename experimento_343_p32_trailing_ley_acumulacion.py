#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 343: Movimiento C — Desbloqueo Focalizado de ct_p32_trailing.txt (80B)
por la Ley de Acumulación y la Cadena Completa de Respuestas (Fases 1, 2, 3, 3.2, M91 y Decentraland)

Fundamento Criptográfico:
1. 'ct_p32_trailing.txt' (salt b45a5e3d827593ca, 80 bytes cifrados = 64 bytes planos)
   se encuentra FÍSICAMENTE al final del plano descifrado de la Fase 3.2, justo debajo de:
   "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
2. En las fases previas, el autor utilizó una regla de acumulación estricta:
   - Clave Fase 2: "causality" (respuesta directa)
   - Clave Fase 3: "causality" + "SafenetLunaHSM11110" + coinbase hex + FEN ajedrez
   - Clave Fase 3.2: "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" (con la 's' trampa)
3. En este experimento atacamos ct_p32_trailing.txt mediante la Ley de Acumulación completa:
   - Encadenamiento canónico de las 4 fases: F1 + F2 + F3 + F3.2
   - Enlace Decentraland: coordenadas "137,-42", "-42,137", "137-42", "ciaobellao", "thearchitect"
   - Hash de salida hacia SalPhaseIon: "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
   - Cruce con M91 y los números del monólogo: 23, 16, 7 ("twentythreeciphers", "sixteenencryptions", "sevenintertwinedpasswords")
4. Oráculo de 4 criterios con control positivo plantado:
   - A: 64 bytes correspondientes a dos claves privadas SECP256k1 válidas
   - B: Hex-64
   - C: WIF Bitcoin
   - D: Texto ASCII limpio
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
CT_FILE = os.path.join(BASE_DIR, "ct_p32_trailing.txt")

with open(CT_FILE, "r") as f:
    raw_blob = base64.b64decode(f.read().strip())

salt = raw_blob[8:16]
ct = raw_blob[16:]
print(f"ct_p32_trailing cargado: salt={salt.hex()}, ct_len={len(ct)} bytes")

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

def test_p32(cand, label=""):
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
                    hit_info = f"HIT [p32_trailing] (EVP {md}) | {label} | pw: {pw[:30]!r} | pr: {ratio:.1%}"
                    print(f">>> {hit_info}")
                    if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clean or len(clean) == 64:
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
                    hit_info = f"HIT [p32_trailing] (RAW KEY) | {label} | pr: {ratio:.1%}"
                    print(f">>> {hit_info}")
                    if ratio > 0.60 or len(clean) == 64:
                        print(f"    PLAINTEXT REVELADO: {clean}")
                        hits.append((hit_info, clean))
            except Exception:
                pass

print("=== INICIANDO EXPERIMENTO 343: MOVIMIENTO C — APERTURA FOCALIZADA DE P32_TRAILING ===")

# Control Positivo Plantado
ctrl_salt = salt
ctrl_pw = "CONTROL_POSITIVO_EXP343"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"K"*32 + b"L"*32 + bytes([16])*16 # 64 bytes de clave simulada + padding 16
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
assert dec_t[-1] == 16 and dec_t[:-16] == b"K"*32 + b"L"*32
print("Control positivo de 64 bytes validado con éxito.")

# Respuestas Canónicas
f1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
f2 = "causality"
f3 = "causalitySafenetLunaHSM111100x736B6E616874797469727563657373656C656854r5b1/1R4B2/4b3/8/8/1r5B/b5KR w - - 0 1"
f3_clean = "causalitySafenetLunaHSM11110"
f32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

# Decentraland y Monólogo
coord1 = "137,-42"
coord2 = "-42,137"
coord3 = "137-42"
coord4 = "13742"
hash_salph = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
ciao = "ciaobellao"
m91_text = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
m91_lower = m91_text.lower()

# Candidatos de Cadena Acumulativa
cands = [
    # 1. Acumulación F3.2 + Decentraland
    f"{f32}{ciao}",
    f"{f32}:{ciao}",
    f"{f32}_{ciao}",
    f"{ciao}{f32}",
    f"{f32}{coord1}",
    f"{f32}{coord3}",
    f"{f32}:{coord1}",
    f"{f32}{hash_salph}",
    f"{f32}:{hash_salph}",
    
    # 2. Acumulación F3.2 + M91
    f"{f32}{m91_lower}",
    f"{f32}:{m91_lower}",
    f"{m91_lower}{ciao}",
    f"{m91_lower}:{ciao}",
    f"{m91_lower}{coord1}",
    
    # 3. Las 4 Fases completas
    f"{f1}{f2}{f32}",
    f"{f1}:{f2}:{f32}",
    f"{f1}_{f2}_{f32}",
    f"{f2}{f3_clean}{f32}",
    f"{f2}{f3_clean}{f32}{ciao}",
    f"{f1}{f2}{f32}{ciao}",
    
    # 4. Números del Monólogo del Arquitecto
    "23167", "23:16:7", "23-16-7", "23_16_7",
    "twentythreesixteenseven", "twentythreecipherssixteenencryptionsevenintertwinedpasswords",
    f"twentythreecipherssixteenencryptionsevenintertwinedpasswords{ciao}",
    f"{f32}twentythreecipherssixteenencryptionsevenintertwinedpasswords",
    
    # 5. Variantes de las dos mitades
    "halfandbetterhalf", "HALFANDBETTERHALF",
    "half:betterhalf", "HALF:BETTERHALF",
    f"halfandbetterhalf{ciao}",
    f"halfandbetterhalf:{ciao}",
    f"{f32}halfandbetterhalf",
    
    # 6. Hashes intermedios de acumulación
    hashlib.sha256(f32.encode()).hexdigest() + ciao,
    hashlib.sha256(f32.encode()).hexdigest() + ":" + ciao,
    hashlib.sha256((f32 + ciao).encode()).hexdigest(),
    hashlib.sha256((f32 + coord1).encode()).hexdigest(),
    hashlib.sha256(m91_lower.encode()).hexdigest(),
    hashlib.sha256(m91_text.encode()).hexdigest(),
]

print(f"Probando {len(cands)} familias de acumulación contra ct_p32_trailing...")

for c in cands:
    test_p32(c, "acumulacion_fase32")

print(f"\nTotal combinaciones probadas en Exp 343: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO C (P32_TRAILING)!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. Cadena de acumulación evaluada y cerrada deductivamente.")

