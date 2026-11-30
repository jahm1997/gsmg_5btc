# -*- coding: utf-8 -*-
"""
Paso 2.3: Evaluación Rigurosa del Protocolo SalPhaseIon sobre ct_salphaseion.txt
================================================================================
Candado: ct_salphaseion.txt (96B OpenSSL = 8B cabecera + 8B sal + 80B ciphertext)
Sal: 3ab585348552415d

Entradas Anatómicas Demostradas:
1. cfob -> "thispassword" (12 bytes)
2. abba2 -> "enter" (40 bits -> 5 bytes)
3. Subcadena A de faed en Base 9 (149 bits):
   - hex: 10eb5a8d5890c25ab7eddc6908d5294145842c (19 bytes)
   - binario: 10000111010110101101010001101010110001001000011000010010110101011011111101101110111000110100100001000110101010010100101000001010001011000010000101100
4. Subcadena B de faed en Base 9 (177 bits):
   - hex: 010b979a4055276e053cbdbefc32cf98dc9944a958 (23 bytes)
5. Textos decodificados de la máscara 149 sobre los 149 dígitos VIC:
   - "YSUAOWYOBORCRLBECABLLABBELNOTHAANUHAYDBVALDULH" (bits=1, 46 letras)
   - "CNCLUFDLUIATHCVBHPRHLURUZGLFDBLBTURLFNLEALSODUEFDDSBOLCE" (bits=0, 56 letras)
6. Directivas del protocolo en la sopa:
   - "ourfirsthintisyourlastcommand" (29 letras)
   - Parejas canónicas (hint -> ans) cruzadas con enter y thispassword.
"""

import sys, os, hashlib, json, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]

# Sub A y Sub B hex
sub_a_hex = "10eb5a8d5890c25ab7eddc6908d5294145842c"
sub_b_hex = "010b979a4055276e053cbdbefc32cf98dc9944a958"
sub_a_bits = "10000111010110101101010001101010110001001000011000010010110101011011111101101110111000110100100001000110101010010100101000001010001011000010000101100"

vic_mask_1 = "YSUAOWYOBORCRLBECABLLABBELNOTHAANUHAYDBVALDULH"
vic_mask_0 = "CNCLUFDLUIATHCVBHPRHLURUZGLFDBLBTURLFNLEALSODUEFDDSBOLCE"

candidatos_base = [
    # 1. Claves directas de la anatomía
    "thispassword",
    "THISPASSWORD",
    "this password",
    "ourfirsthintisyourlastcommand",
    "OURFIRSTHINTISYOURLASTCOMMAND",
    "our first hint is your last command",
    "shabefourfirsthintisyourlastcommand",
    "shabefanstoo",
    "anstoo",
    
    # 2. Las subcadenas A y B en Base 9
    sub_a_hex,
    sub_b_hex,
    sub_a_hex + sub_b_hex,
    sub_b_hex + sub_a_hex,
    sub_a_bits,
    
    # 3. Decodificaciones VIC de la máscara
    vic_mask_1,
    vic_mask_1.lower(),
    vic_mask_0,
    vic_mask_0.lower(),
    vic_mask_1 + vic_mask_0,
    
    # 4. Primer hint cruzado con last command
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "HASHTHETEXT",
    "hashthetext",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    
    # 5. Combinaciones de tubería con enter (\n)
    "theseedisplanted\nthispassword",
    "theseedisplanted\nenter\nthispassword",
    "HASHTHETEXT\nthispassword",
    "hashthetext\nthispassword",
    "thispassword\nenter\ntheseedisplanted",
    "thispassword\ntheseedisplanted",
    "ourfirsthintisyourlastcommand\nthispassword",
    "thispassword\nourfirsthintisyourlastcommand",
    
    # 6. Cruce de hashes (shabef = sha256 antes)
    hashlib.sha256(b"theseedisplanted").hexdigest(),
    hashlib.sha256(b"HASHTHETEXT").hexdigest(),
    hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest(),
    
    # Combinaciones hash + enter + hash
    hashlib.sha256(b"theseedisplanted").hexdigest() + "\n" + hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"HASHTHETEXT").hexdigest() + "\n" + hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"theseedisplanted").hexdigest() + "enter" + hashlib.sha256(b"thispassword").hexdigest(),
]

hits = []
log_eval = []

for s in candidatos_base:
    raw_bytes = s.encode('utf-8')
    forms = [
        (raw_bytes, "raw_utf8"),
        (hashlib.sha256(raw_bytes).hexdigest().encode('ascii'), "sha256_hex"),
        (hashlib.sha256(raw_bytes).digest(), "sha256_raw")
    ]
    
    for cand_input, enc_type in forms:
        for md in ["sha256", "md5"]:
            res = evaluar_candidato_aes(ct_salph, cand_input, md=md)
            if res:
                racha = res.get("racha", 0)
                secp_match = res.get("secp256k1_match")
                if secp_match or racha >= 20:
                    hit_entry = {
                        "texto": s[:40],
                        "enc": enc_type,
                        "md": md,
                        "racha": racha,
                        "secp_match": secp_match,
                        "pt_sample": res.get("pt", b"")[:60].decode('latin1', errors='ignore')
                    }
                    hits.append(hit_entry)
                    print(f"!!! HIT SALPHASEION: {hit_entry}")

output_data = {
    "paso": "2.3",
    "descripcion": "Evaluación del Protocolo SalPhaseIon sobre ct_salphaseion.txt",
    "total_candidatos_probados": len(candidatos_base),
    "total_evaluaciones": len(candidatos_base) * 3 * 2,
    "hits_encontrados": len(hits),
    "hits_detalle": hits
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_2_3_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 2.3 completado. Total evaluaciones sobre ct_salphaseion.txt: {len(candidatos_base)*3*2}")
print(f"[+] Hits encontrados: {len(hits)}")
