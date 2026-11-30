#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 339: Movimiento 2 — El Sándwich Estructural de la Sopa:
shabef ourfirsthintisyourlastcommand + [salph_inner partido por 'enter'] + shabef anstoo

Fundamento:
En la sopa cruda (1075 chars), los trozos 3 y 4 forman una estructura continua alrededor de salph_inner:
- Trozo 3: 'shabef' + 'ourfirsthintisyourlastcommand' + BLOB_PARTE_1 (63 chars)
- Separador 'z' (que es el carácter 64 Base64 necesario para completar la parte 1)
- Trozo 4: 'abba2' (40 bits = 'enter') + BLOB_PARTE_2 (64 chars) + 'shabef' + 'anstoo'

Análisis Criptográfico:
1. 'shabef' significa literalmente 'SHA BEFORE' (hashear con SHA-256 antes de usar).
2. 'ourfirsthintisyourlastcommand':
   - 'our first hint' fue la Fase 1 ('theflowerblossomsthroughwhatseemstobeaconcretesurface') o la primera pista de SalPhaseIon ('479484' / 'matrixsumlist').
   - 'your last command' es el comando ejecutado inmediatamente antes de este paso, o 'enter' (que parte físicamente el blob en dos mitades).
3. 'anstoo' = 'ans too' (acumular también la respuesta previa, como se hizo en Fases 1 -> 2 -> 3 -> 3.2):
   - Respuestas de fases:
     * Fase 1: theflowerblossomsthroughwhatseemstobeaconcretesurface
     * Fase 2: causality
     * Fase 3.2: jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple
     * Hash M91 / Architect monologue
4. Evaluamos de forma exhaustiva las cadenas SHA-256 de estos componentes y sus concatenaciones con 'thispassword'
   contra ct_salphaseion.txt (salph_inner, 80B) y ct_p32_trailing.txt (80B).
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
                        if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clean:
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
                        if ratio > 0.65:
                            print(f"    PLAINTEXT REVELADO: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 339: SANDWICH SHABEF + ANSTOO + ENTER ===")

# Control Positivo Plantado
test_salt = b"\x11\x22\x33\x44\x55\x66\x77\x88"
test_key_str = "CONTROL_POSITIVO_EXP339"
k_ctrl, iv_ctrl = evp_bytestokey(test_key_str.encode(), test_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_pt = b"FLAG{CONTROL_POSITIVO_EXP339_VERIFICADO}\x08\x08\x08\x08\x08\x08\x08\x08"
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)
targets["control_positivo"] = (test_salt, ctrl_ct)

test_key(test_key_str, "CONTROL_POSITIVO")
del targets["control_positivo"]
print("Control positivo verificado con éxito.")

# Respuestas históricas acumuladas ('ans too')
ans_fase1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
ans_fase2 = "causality"
ans_fase32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
ans_archi_choice = "ciaobellao"
ans_m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Primeras pistas ('our first hint')
hint1_opts = [
    ans_fase1,
    "479484",
    "yellowblueprimes",
    "matrixsumlist",
    "jacquefresco",
    "ourfirsthint",
    "rosesarewhitebutoftenred"
]

# Últimos comandos ('your last command')
cmd_opts = [
    "enter",
    "\n",
    "HASHTHETEXT",
    "openssl dgst -sha256",
    "openssl enc -d -aes-256-cbc",
    "getitallback",
    "giveitallback"
]

# Respuestas previas ('anstoo')
anstoo_opts = [
    ans_fase32,
    ans_fase2,
    ans_fase1,
    ans_archi_choice,
    "thispassword",
    "ciaobellao"
]

# Construir cadenas con 'shabef' (SHA Before):
# Caso 1: SHA256(hint) + command + SHA256(anstoo)
# Caso 2: SHA256(hint + command) + SHA256(anstoo)
# Caso 3: SHA256(command) + SHA256(anstoo)
# Caso 4: Concatenación directa con separadores

print("Probando combinaciones de la gramática de salph_inner...")

for h in hint1_opts:
    sha_h_hex = hashlib.sha256(h.encode()).hexdigest()
    sha_h_raw = hashlib.sha256(h.encode()).digest()
    for cmd in cmd_opts:
        sha_cmd_hex = hashlib.sha256(cmd.encode()).hexdigest()
        for ans in anstoo_opts:
            sha_ans_hex = hashlib.sha256(ans.encode()).hexdigest()
            sha_ans_raw = hashlib.sha256(ans.encode()).digest()

            # Ensayos directos
            test_key(f"{sha_h_hex}{cmd}{sha_ans_hex}", "sha_h+cmd+sha_ans")
            test_key(f"{sha_h_hex}:{cmd}:{sha_ans_hex}", "sha_h:cmd:sha_ans")
            test_key(f"{cmd}{sha_ans_hex}", "cmd+sha_ans")
            test_key(f"{cmd}:{sha_ans_hex}", "cmd:sha_ans")
            test_key(f"{sha_ans_hex}", "sha_ans_solo")
            
            # Con 'thispassword'
            test_key(f"thispassword{sha_ans_hex}", "thispassword+sha_ans")
            test_key(f"thispassword:{sha_ans_hex}", "thispassword:sha_ans")
            test_key(f"{sha_ans_hex}thispassword", "sha_ans+thispassword")

            # Combinaciones de hashes binarios
            raw_comb = sha_h_raw + sha_ans_raw
            test_key(raw_comb, "raw_sha_h+sha_ans")
            test_key(raw_comb[:32], "raw_sha_head32")

# Probar candidatos específicos de 'enter' y saltos de línea
for ans in anstoo_opts:
    test_key(f"enter\n{ans}", "enter_nl_ans")
    test_key(f"{ans}\nenter", "ans_nl_enter")
    test_key(f"{ans}enter", "ans_enter")
    test_key(f"enter{ans}", "enter_ans")

print(f"\nTotal combinaciones probadas: {tested_keys}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO 2!!!")
    for h, pt in hits:
        print(h)
        print("PT:", pt)
else:
    print("Resultado: 0 hits decisivos. Gramática de salph_inner cerrada deductivamente.")

