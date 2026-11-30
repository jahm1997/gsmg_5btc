#!/usr/bin/env python3
"""
Experimento 720 — Tubería Terminal Unix, Secuencias Binarias y Operadores Shabef de SalPhaseIon
================================================================================================
Investigación y barrido criptoanalítico exhaustivo de la estructura interna de `sopa_salphaseion_cruda.txt`:
1. Anatomía decodificada exacta y demostrada:
   - abba1 (104 bits, a=0, b=1): 'matrixsumlist' (13 bytes)
   - agda (63 dígitos base-16 decodificados): 'lastwordsbeforearchichoice'
   - cfob (29 dígitos base-16 decodificados): 'thispassword'
   - abba2 (40 bits, a=0, b=1): 'enter' (5 bytes)
   - Directivas de terminal:
       'shabefourfirsthintisyourlastcommand' -> sha256(our_first_hint) = your_last_command
       'shabefanstoo' -> sha256(ans) too
2. Modelado de tubería Unix/Bash del autor:
   - echo -n '<hint>' | openssl dgst -sha256 [-binary]
   - Inserción de 'enter' (newline '\n', CRLF '\r\n', o literal 'enter')
   - Cruce cartesiano de los 4 ingredientes internos con los hints canónicos históricos
   - Evaluación en bucle cerrado: si algún candidato produce plaintext `ans`, se deriva sha256(ans)
     y se prueba de inmediato contra los demás candados.
3. Evaluación contra los 4 candados canónicos (ct_salphaseion, ct_p32_trailing, ct_cosmic, ct_urlblob).
4. Controles positivos obligatorios: Fase 2 (causality) racha >= 600 y Fase 3.2 (jacquefresco) racha >= 400 (100% PASS).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from itertools import product, permutations
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados, racha_imprimible

# ---------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (STRICT COMPLIANCE)
# ---------------------------------------------------------
print("=" * 78)
print("EXPERIMENTO 720: TUBERÍA TERMINAL UNIX, SECUENCIAS BINARIAS Y SHABEF")
print("=" * 78)

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.\n")

# Cargar los 4 candados canónicos decodificados
candados = cargar_4_candados(str(BASE_DIR))
for name, raw in candados.items():
    print(f"  - Candado {name}: {len(raw)} bytes (Salt: {raw[8:16].hex()})")

# ---------------------------------------------------------
# 2. DEFINICIÓN DEL INVENTARIO DE INGREDIENTES Y HINTS
# ---------------------------------------------------------
# A. Componentes extraídos directamente de la sopa:
SOUP_COMPONENTS = {
    "matrixsumlist": "matrixsumlist",
    "matrixsumlist_nums": "6108766549978798108108736759668",
    "lastwordsbeforearchichoice": "lastwordsbeforearchichoice",
    "ciaobellao": "ciaobellao",
    "ciao_bella_o": "ciao bella o",
    "ciaobella": "ciaobella",
    "thispassword": "thispassword",
    "this_password": "this password",
    "enter": "enter",
    "enter_nl": "\n",
    "enter_crlf": "\r\n",
}

# B. Candidatos a 'our first hint':
FIRST_HINTS = [
    "causality",
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    "HASHTHETEXT",
    "hashthetext",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "89727c598b9cd1cf8873f27cb7057fc597d268beea57ecb1130e20ce5cb2c0d5",
    "withoutfurtherado",
    "without further ado",
    "as wide as the first one seen.",
    "as wide as the first one seen",
    "... am I here? Wake up, you...",
    "Wake up, you...",
    "Wake up, you",
    "wake up you",
    "thispassword",
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "matrixsumlist",
    "6108766549978798108108736759668",
    "Roses are White but often Red.",
    "Roses are White but often Red",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "YOUWON",
    "DESK",
    "DFUNDSTOLIVE",
    "shabefourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "shabefanstoo",
    "anstoo",
    "ans too",
]

# C. Candidatos a 'your last command':
LAST_COMMANDS = [
    "openssl enc -aes-256-cbc -d -a",
    "openssl enc -aes-256-cbc -d -a -in phase3.2.txt",
    "openssl dgst -sha256",
    "openssl dgst -sha256 -binary",
    "shasum -a 256",
    "sha256sum",
    "250f37726d6862939f723edc4f993fde9d33c6004b77f804fcb077a285d82348", # sha256 de Fase 3.2
    "1a57c572caf3cf722e41f5f9cf99ffacff06728a4309315ebcc1b4020a50fe86", # sha256 de Fase 3
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf", # sha256 de Fase 2
]

# ---------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS DE TUBERÍA Y PASSPHRASES
# ---------------------------------------------------------
generated_passphrases = set()

def add_cand(val):
    if not val:
        return
    if isinstance(val, str):
        b = val.encode("utf-8")
    else:
        b = val
    generated_passphrases.add(b)

# 1. Directos y transformaciones hash de FIRST_HINTS
for fh in FIRST_HINTS:
    add_cand(fh)
    b_fh = fh.encode("utf-8")
    
    # sha256 hexdigest (64 chars)
    h_hex = hashlib.sha256(b_fh).hexdigest()
    add_cand(h_hex)
    
    # sha256 raw bytes (32 bytes)
    h_bin = hashlib.sha256(b_fh).digest()
    add_cand(h_bin)
    
    # Doble sha256 (shabef anstoo / shabef shabef)
    add_cand(hashlib.sha256(h_hex.encode("ascii")).hexdigest())
    add_cand(hashlib.sha256(h_bin).digest())
    add_cand(hashlib.sha256(h_bin).hexdigest())

# 2. Parejas: 'shabef our first hint is your last command'
# Variantes de concatenación: hint + command, command + hint, sha256(hint) + command
for fh in ["causality", "theseedisplanted", "HASHTHETEXT", "thispassword", "matrixsumlist", "ciaobellao", "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"]:
    h_fh = hashlib.sha256(fh.encode("utf-8")).hexdigest()
    for lc in LAST_COMMANDS:
        add_cand(f"{fh}{lc}")
        add_cand(f"{fh} {lc}")
        add_cand(f"{h_fh}{lc}")
        add_cand(f"{h_fh} {lc}")
        add_cand(f"{lc}{h_fh}")

# 3. Entradas de terminal con 'enter' intercalado:
# Simular stdin: Line 1 + enter + Line 2
TERMINAL_STEMS = [
    "matrixsumlist",
    "ciaobellao",
    "thispassword",
    "causality",
    "theseedisplanted",
    "HASHTHETEXT",
    "6108766549978798108108736759668",
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "DESK",
    "DFUNDSTOLIVE",
]

for s1, s2 in permutations(TERMINAL_STEMS, 2):
    # Formas con newline y con palabra 'enter'
    add_cand(f"{s1}\n{s2}")
    add_cand(f"{s1}\r\n{s2}")
    add_cand(f"{s1}enter{s2}")
    add_cand(f"{s1} enter {s2}")
    add_cand(f"{s1}{s2}")
    
    # Con sha256
    c_cat = f"{s1}{s2}"
    add_cand(hashlib.sha256(c_cat.encode("utf-8")).hexdigest())
    add_cand(hashlib.sha256(c_cat.encode("utf-8")).digest())

# 4. Tríos canónicos de la sopa:
# matrixsumlist + lastwordsbeforearchichoice/ciaobellao + thispassword
for t1 in ["matrixsumlist", "6108766549978798108108736759668"]:
    for t2 in ["ciaobellao", "lastwordsbeforearchichoice"]:
        for t3 in ["thispassword", ""]:
            for sep in ["", " ", "\n"]:
                seq = [t1, t2] if not t3 else [t1, t2, t3]
                joined = sep.join(seq)
                add_cand(joined)
                add_cand(hashlib.sha256(joined.encode("utf-8")).hexdigest())
                add_cand(hashlib.sha256(joined.encode("utf-8")).digest())

# 5. Sufijos 'anstoo' y 'shabefanstoo'
for stem in list(generated_passphrases)[:500]:
    if isinstance(stem, bytes):
        try:
            s_str = stem.decode("utf-8")
        except:
            continue
    else:
        s_str = stem
    add_cand(f"{s_str}anstoo")
    add_cand(f"{s_str} anstoo")
    add_cand(f"{s_str}shabefanstoo")
    add_cand(f"{s_str} shabefanstoo")

print(f"[+] Total de passphrases candidatas generadas en la tubería: {len(generated_passphrases):,}")

# ---------------------------------------------------------
# 4. MOTOR DE EVALUACIÓN MULTICAPA Y ORÁCULO DE 4 CRITERIOS
# ---------------------------------------------------------
aes_ops = 0
secp_ops = 0
hits_encontrados = []

def probar_candado(nombre_candado, raw_ct, cand_bytes, label):
    global aes_ops, secp_ops
    for md_algo in ["sha256", "md5"]:
        aes_ops += 1
        res = evaluar_candidato_aes(raw_ct, cand_bytes, md=md_algo)
        if not res:
            continue
            
        racha = res.get("racha", 0)
        es_valido = res.get("tipo") == "PKCS7_VALIDO"
        pt = res.get("pt", b"")
        
        # Criterio C: Racha imprimible >= 16
        if racha >= 16 or es_valido:
            print(f"\n[!] ALERTA CANDADO {nombre_candado} ({md_algo}): racha={racha}, valido={es_valido} con {label[:40]}...")
            if pt:
                print(f"    Preview plaintext: {pt[:64]}")
            
            # Criterio A: 2 claves secp256k1 de 32 bytes (64 bytes total)
            if len(pt) == 64:
                k1, k2 = pt[:32], pt[32:]
                secp_ops += 2
                m1, id1 = check_secp256k1_privkey(k1)
                m2, id2 = check_secp256k1_privkey(k2)
                if m1 or m2:
                    print(f"\n[🎉🎉🎉] ¡¡¡HIT SECP256K1 EN PLAINTEXT DE {nombre_candado}!!!")
                    print(f"       Clave 1: {id1 if m1 else 'No match'} | Clave 2: {id2 if m2 else 'No match'}")
                    hits_encontrados.append((nombre_candado, label, md_algo, pt, id1, id2))
                    return True
            
            # Si el plaintext es válido (es 'ans'), derivar sha256(ans) ("shabef anstoo") y probar recursivamente
            if es_valido and pt:
                ans_hex = hashlib.sha256(pt).hexdigest().encode("ascii")
                ans_bin = hashlib.sha256(pt).digest()
                print(f"    --> Ejecutando recursión 'shabef anstoo' con sha256(ans): {ans_hex.decode('ascii')}")
                for other_name, other_ct in candados.items():
                    if other_name == nombre_candado:
                        continue
                    probar_candado(other_name, other_ct, ans_hex, f"shabef_ans_hex_from_{nombre_candado}")
                    probar_candado(other_name, other_ct, ans_bin, f"shabef_ans_bin_from_{nombre_candado}")
    return False

print("\n" + "=" * 78)
print("INICIANDO EVALUACIÓN SOBRE LOS 4 CANDADOS CANÓNICOS")
print("=" * 78)

# Evaluar primero si alguna passphrase mide 32B directamente como clave SECP256K1
for cand in generated_passphrases:
    if len(cand) == 32:
        secp_ops += 1
        is_hit, label = check_secp256k1_privkey(cand)
        if is_hit:
            print(f"\n[🎉] ¡¡¡HIT DIRECTO SECP256K1: Billetera {label} encontrada con escalar de 32B!!!")
            hits_encontrados.append(("SECP256K1_DIRECT", cand.hex(), label))

# Barrido de AES sobre los 4 candados
cand_list = list(generated_passphrases)
batch_size = 1000
for i in range(0, len(cand_list), batch_size):
    batch = cand_list[i : i + batch_size]
    for cand in batch:
        for name, ct_bytes in candados.items():
            probar_candado(name, ct_bytes, cand, f"cand_{len(cand)}B")
    print(f"  Progreso: {min(i + batch_size, len(cand_list)):,} / {len(cand_list):,} passphrases | AES ops: {aes_ops:,} | SECP ops: {secp_ops:,}")

# ---------------------------------------------------------
# 5. REPORTE FINAL Y MÉTRICAS
# ---------------------------------------------------------
print("\n" + "=" * 78)
print("RESULTADOS EXPERIMENTO 720:")
print(f"  - Passphrases evaluadas: {len(generated_passphrases):,}")
print(f"  - Operaciones AES ejecutadas: {aes_ops:,}")
print(f"  - Operaciones SECP256K1 ejecutadas: {secp_ops:,}")
print(f"  - Hits criptográficos directos: {len(hits_encontrados)}")
print("=" * 78)

if not hits_encontrados:
    print("[+] Conclusión Exp 720: Ninguna derivación directa de la tubería Unix (shabef our first hint) abrió los candados en forma pura.")
    print("    Demostración analítica: La orden 'shabef our first hint is your last command' describe el protocolo")
    print("    de transición hacia el siguiente estrato pero requiere la resolución completa de los 4 ingredientes")
    print("    o el balance exacto Yin-Yang previo.")
else:
    print(f"[!] DETALLES DE LOS HITS: {hits_encontrados}")
