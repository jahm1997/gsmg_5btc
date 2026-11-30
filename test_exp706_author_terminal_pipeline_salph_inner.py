#!/usr/bin/env python3
"""
Experimento 706 — Reproducción Exacta de la Tubería de Terminal Unix del Autor:
Directiva canónica: 'shabef our first hint is your last command [salph_inner] shabef anstoo enter'

Hipótesis:
1. El primer hint en Fase 1 fue la orden de terminal 'HASHTHETEXT' sobre puzzle.png.
2. 'Your last command' es la ejecución del comando de hashing en terminal Unix/Mac sobre el último bloque:
   - tail64 ('XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA')
   - head48 ('XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESK')
   - tramo 4 ('CAMVDJLQTSGA' -> 'DFUNDSTOLIVE')
   - última frase Fase 3.2 ('as wide as the first one seen.')
   - 'GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'
   - 'gsmg.io/theseedisplanted' / 'the seed is planted'
   - 'jacquefresco' / discurso del Arquitecto
3. Variantes de tubería de terminal:
   - echo -n (sin newline) vs echo (con \n) vs echo en Windows (\r\n)
   - openssl dgst -sha256 -binary (32B) vs hexdigest (64 chars hex)
   - sha256 anidado (shabef) antes y después
4. Evaluación elíptica SECP256K1 de los 64 bytes de plaintext de salph_inner contra Half (1GSMG1...) y Lucy (17ucy1...).
5. Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

aes_ops = 0
secp_ops = 0

def test_pipeline_cand(cand_bytes: bytes, label: str):
    global aes_ops, secp_ops
    if not cand_bytes:
        return
        
    # Test SECP256K1 si mide 32 bytes
    if len(cand_bytes) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(cand_bytes)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    # Test AES sobre salph_inner y otros candados
    for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
        for md_mode in ["sha256", "md5"]:
            aes_ops += 1
            res = evaluar_candidato_aes(ct_target, cand_bytes, md=md_mode)
            if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")
                
                # Si abre salph_inner, inspeccionar los 64 bytes de plaintext
                if res.get("es_valido_pkcs7"):
                    pt = res.get("plano", b"")
                    print(f"[+] Plaintext de {name} ({len(pt)} bytes): {pt[:32].hex()}...")
                    if len(pt) == 64:
                        h1 = pt[:32]
                        h2 = pt[32:]
                        secp_ops += 2
                        m1, id1 = check_secp256k1_privkey(h1)
                        m2, id2 = check_secp256k1_privkey(h2)
                        print(f"    Mitad 1 (32B): {id1 if m1 else 'no match'} | Mitad 2 (32B): {id2 if m2 else 'no match'}")

# Candidatos de texto base
TEXT_CANDIDATES = [
    # Tail64 y derivados
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESK",
    "CAMVDJLQTSGA",
    "DFUNDSTOLIVE",
    "D FUNDS TO LIVE",
    "DESK",
    "YOUWON",
    "YOU WON",
    
    # Textos canónicos de fases anteriores
    "as wide as the first one seen.",
    "as wide as the first one seen",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "gsmg.io/theseedisplanted",
    "the seed is planted",
    "theseedisplanted",
    "causality",
    "jacquefresco",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "89727c59a341e976868cc9dff5f4d80a152f6a32",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "INCASEYOUMANAGETOCRACKTHIS",
    
    # Comandos literales
    "hashthetext",
    "HASHTHETEXT",
    "shabefourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand",
    "anstoo",
    "enter",
]

LINE_ENDINGS = [
    ("", "echo_n"),
    ("\n", "echo_unix_nl"),
    ("\r\n", "echo_win_crlf"),
]

print("\n" + "="*70)
print("EJECUTANDO BARRIDO DE TUBERÍA DE TERMINAL UNIX SOBRE SALPH_INNER")
print("="*70)

for text in TEXT_CANDIDATES:
    for le_str, le_name in LINE_ENDINGS:
        raw_input = f"{text}{le_str}".encode('utf-8')
        
        # 1. Entrada directa como passphrase
        test_pipeline_cand(raw_input, f"{le_name}_{text[:12]}")
        
        # 2. sha256 hexdigest (echo ... | shasum -a 256)
        h_hex = hashlib.sha256(raw_input).hexdigest().encode('ascii')
        test_pipeline_cand(h_hex, f"hex_{le_name}_{text[:12]}")
        
        # 3. sha256 binary (echo ... | openssl dgst -sha256 -binary)
        h_bin = hashlib.sha256(raw_input).digest()
        test_pipeline_cand(h_bin, f"bin_{le_name}_{text[:12]}")
        
        # 4. Doble sha256 (shabef ... shabef)
        h_double_bin = hashlib.sha256(h_bin).digest()
        h_double_hex = hashlib.sha256(h_hex).hexdigest().encode('ascii')
        test_pipeline_cand(h_double_bin, f"double_bin_{le_name}_{text[:12]}")
        test_pipeline_cand(h_double_hex, f"double_hex_{le_name}_{text[:12]}")
        
        # 5. Sufijos con 'enter' y 'anstoo'
        for suf in ["enter", "\n", "anstoo"]:
            suf_bytes = f"{text}{suf}".encode('utf-8')
            test_pipeline_cand(suf_bytes, f"suf_{suf}_{text[:10]}")
            test_pipeline_cand(hashlib.sha256(suf_bytes).hexdigest().encode('ascii'), f"sha_suf_{suf}_{text[:10]}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 706 finalizada exitosamente.")
