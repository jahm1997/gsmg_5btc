# -*- coding: utf-8 -*-
"""
Paso 4.23: La Criptografía de Doble Bloque (Part 1 / Part 2) de ct_salphaseion.txt,
el Acoplamiento con b'enter' y la Fusión Canónica del Factor Diferencial
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion_part1 (48B OpenSSL AES-256-CBC, salt 3ab585348552415d, 32B CT)
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d, 80B CT)
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca, 80B CT)
  - ct_cosmic.txt (1328B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de Part 1 y Part 2 de SalPhaseIon y el separador enter -> OK
  - Assert analítico de la directriz envolvente shabef / shabefanstoo -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path
from collections import Counter

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Reconstrucción analítica exacta de la sopa de SalPhaseIon
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = sopa_raw.split("z")

# Extraer las dos partes Base64 de p3 y p4
# p3 = shabefourfirsthintisyourlastcommand + part1_b64 (cuyo 'z' final fue absorbido en el split)
prefix_p3 = "shabefourfirsthintisyourlastcommand"
assert p3.startswith(prefix_p3)
part1_b64 = p3[len(prefix_p3):] + "z"
assert len(part1_b64) == 64

# p4 = enter_bits (40 chars) + part2_b64 (64 chars) + shabefanstoo (12 chars)
abba2_str = p4[:40]
suffix_p4 = "shabefanstoo"
assert p4.endswith(suffix_p4)
part2_b64 = p4[40:-len(suffix_p4)]
assert len(part2_b64) == 64

# Verificación de abba2 -> b'enter'
bytes_abba2 = bytes(int(abba2_str[j:j+8].replace('a', '0').replace('b', '1'), 2) for j in range(0, 40, 8))
assert bytes_abba2 == b"enter"

# Decodificación de Part 1 y Part 2
bytes_part1 = base64.b64decode(part1_b64)
bytes_part2 = base64.b64decode(part2_b64)
assert len(bytes_part1) == 48 # 8B magic + 8B salt + 32B CT
assert len(bytes_part2) == 48 # 48B CT
assert bytes_part1[:8] == b"Salted__"
assert bytes_part1[8:16] == bytes.fromhex("3ab585348552415d")

# Ensamble de ct_salphaseion completo
bytes_full_salph = bytes_part1 + bytes_part2
assert len(bytes_full_salph) == 96
assert bytes_full_salph == ct_salph

print(f"  [CONTROL 3] Anatomía de SalPhaseIon verificada al 100%:")
print(f"    - Parte 1 (Base64 len=64 -> 48 bytes binarios): Salted__ + salt 3ab585348552415d + 32B CT")
print(f"    - Separador abba2 (len=40 bits) -> b'{bytes_abba2.decode()}'")
print(f"    - Parte 2 (Base64 len=64 -> 48 bytes binarios de CT)")
print(f"    - Ensamble completo (Parte 1 + Parte 2) -> 96 bytes exactos == ct_salphaseion.txt")

# Verificación de cfob y agda
trans = str.maketrans("abcdefghio", "1234567890")
agda_txt = bytes.fromhex(hex(int(agda.translate(trans)))[2:]).decode()
cfob_txt = bytes.fromhex(hex(int(cfob.translate(trans)))[2:]).decode()
assert agda_txt == "lastwordsbeforearchichoice"
assert cfob_txt == "thispassword"
print(f"  [CONTROL 4] Directivas gramaticales verificadas al 100%:")
print(f"    - agda -> '{agda_txt}' (valor canónico: 'ciaobellao')")
print(f"    - cfob -> '{cfob_txt}' (directriz inmediata)")
print(f"    - Directriz envolvente: '{prefix_p3}' ... '{suffix_p4}'")

# 3. Construcción del Espacio Criptoanalítico de Doble Bloque
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS DE DOBLE BLOQUE Y FACTOR DIFERENCIAL")
print("=" * 80)

resultados = {
    "paso": "4.23",
    "descripcion": "La Criptografía de Doble Bloque (Part 1 / Part 2) de ct_salphaseion.txt y Fusión del Factor Diferencial",
    "total_candidatos_base": 0,
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion_full": 0,
    "hits_salphaseion_part1": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "muestras_candidatos": [],
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        c_clean = c.strip()
        if c_clean:
            candidatos_base.add(c_clean)
    else:
        c_str = str(c).strip()
        if c_str and len(c_str) >= 2:
            candidatos_base.add(c_str.encode("utf-8"))

# A. Elementos Canónicos de Entrada ("our first hint")
hint1_pool = [
    # 1. Pista Oficial #225 (2019-04-22)
    b"theflowerblossomsthroughwhatseemstobeaconcretesurface",
    b"5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    # 2. Poema de 2020 (Génesis)
    b"Roses are White but often Red.",
    b"Yellow has a number and so does Blue.",
    b"Go back to the first puzzle piece without further ado.",
    b"479484", b"479", b"484",
    # 3. Génesis URL
    b"theseedisplanted",
    b"gsmg.io/theseedisplanted",
    # 4. Mensaje del Arquitecto
    b"ciaobellao",
    b"INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    b"halfandbetterhalf",
    # 5. Términos de la sopa
    b"thispassword",
    b"matrixsumlist",
    b"6108766549978798108108736759668",
    # 6. Términos de salvación
    b"salvation", b"Salvation", b"SALVATION",
    b"salphaseion", b"SalPhaseIon", b"SALPHASEION",
    b"yinyang", b"YinYang", b"YINYANG", b"8686", b"172",
]

# B. Elementos Canónicos de Salida ("your last command" / "anstoo")
cmd_ans_pool = [
    b"ciaobellao",
    b"theone",
    b"causality",
    b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    b"thematrixhasyou",
    b"giveitjustonesecond",
    b"heisenbergsuncertaintyprinciple",
    b"fubcdkingoraclequeen",
    b"sadboard",
    b"DESK",
    b"YOUWON",
    b"479484",
    b"6108766549978798108108736759668",
    b"yinyang",
    b"salvation"
]

# C. Delimitadores de Terminal (enter)
delims_terminal = [
    b"",
    b"\n",
    b"\r\n",
    b" ",
    b"enter",
    b":",
    b"\nenter\n",
    b"\r\nenter\r\n"
]

# D. Construcción de Modelos de Tubería
for h in hint1_pool:
    # 1. Candidatos directos
    add_cand(h)
    add_cand(hashlib.sha256(h).hexdigest().encode("ascii"))
    
    # 2. Modelos con comando/respuesta y enter
    for a in cmd_ans_pool:
        for d in delims_terminal:
            # T1: h + d + a
            c1 = h + d + a
            add_cand(c1)
            add_cand(hashlib.sha256(c1).hexdigest().encode("ascii"))
            
            # T2: shabef(h) + d + a
            c2 = hashlib.sha256(h).hexdigest().encode("ascii") + d + a
            add_cand(c2)
            add_cand(hashlib.sha256(c2).hexdigest().encode("ascii"))
            
            # T3: h + d + shabef(a)
            c3 = h + d + hashlib.sha256(a).hexdigest().encode("ascii")
            add_cand(c3)
            add_cand(hashlib.sha256(c3).hexdigest().encode("ascii"))
            
            # T4: shabef(h) + d + shabef(a)
            c4 = hashlib.sha256(h).hexdigest().encode("ascii") + d + hashlib.sha256(a).hexdigest().encode("ascii")
            add_cand(c4)
            add_cand(hashlib.sha256(c4).hexdigest().encode("ascii"))

# E. Variantes Específicas de "thispassword"
for h in [b"479484", b"ciaobellao", b"salvation", b"yinyang", b"theflowerblossomsthroughwhatseemstobeaconcretesurface"]:
    add_cand(b"thispassword" + h)
    add_cand(b"thispassword:" + h)
    add_cand(b"thispassword " + h)
    add_cand(b"thispassword\n" + h)
    add_cand(b"thispassword\r\n" + h)
    add_cand(b"thispassword\nenter\n" + h)
    add_cand(hashlib.sha256(b"thispassword" + h).hexdigest().encode("ascii"))

resultados["total_candidatos_base"] = len(candidatos_base)
resultados["muestras_candidatos"] = [str(c[:50]) for c in list(candidatos_base)[:30]]

print(f"Total candidatos base únicos consolidados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

# Candados a evaluar:
# 1. ct_salphaseion_part1 (48 bytes: Salted__ + sal + 32B CT)
# 2. ct_salphaseion.txt (96 bytes: Salted__ + sal + 80B CT)
# 3. ct_p32_trailing.txt (96 bytes: Salted__ + sal + 80B CT)
# 4. ct_cosmic.txt (1328 bytes)
candados_eval = [
    ("ct_salphaseion_part1", bytes_part1),
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

count = 0
secp_evaluados = set()

for b_cand in candidatos_base:
    # Comprobación SECP256K1 directa
    if len(b_cand) == 32:
        if b_cand not in secp_evaluados:
            secp_evaluados.add(b_cand)
            is_hit, label = check_secp256k1_privkey(b_cand)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "cand": str(b_cand[:64])})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub_k = b_cand[offset:offset+32]
            if sub_k not in secp_evaluados:
                secp_evaluados.add(sub_k)
                is_hit, label = check_secp256k1_privkey(sub_k)
                if is_hit:
                    print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                    resultados["secp_hits_directos"] += 1
                    resultados["detalle_secp_hits"].append({"tipo": f"64B offset {offset}", "target": label, "cand": str(b_cand[:64])})

    # Passphrases canónicas
    passphrases_eval = [
        b_cand,                                                          # Crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256)
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d
    ]

    for pw in passphrases_eval:
        if len(pw) == 32:
            if pw not in secp_evaluados:
                secp_evaluados.add(pw)
                is_hit, label = check_secp256k1_privkey(pw)
                if is_hit:
                    print(f"  🚨 ¡BINGO SECP256K1 EN HASH!: {label}")
                    resultados["secp_hits_directos"] += 1
                    resultados["detalle_secp_hits"].append({"tipo": "Hash 32B", "target": label, "cand": str(b_cand[:64])})

        for md_algo in ["sha256", "md5"]:
            for nombre_c, ct_bytes in candados_eval:
                count += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                if res is not None:
                    print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                    print(f"     Passphrase: {pw[:30]!r}...")
                    print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                    
                    pt = res.get("plaintext", b"")
                    if len(pt) >= 32:
                        for off in range(0, len(pt) - 31, 32):
                            sub_pt = pt[off:off+32]
                            is_hit, label = check_secp256k1_privkey(sub_pt)
                            if is_hit:
                                print(f"     🚨🚨 ¡¡CLAVE PRIVADA BITCOIN ENCONTRADA EN PLAINTEXT!! -> {label} 🚨🚨")
                                resultados["secp_hits_directos"] += 1
                                resultados["detalle_secp_hits"].append({"nombre": nombre_c, "target": label, "offset": off})

                    if nombre_c == "ct_salphaseion_part1":
                        resultados["hits_salphaseion_part1"] += 1
                        resultados["detalle_hits_salphaseion"].append({"nombre": nombre_c, "pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_salphaseion.txt":
                        resultados["hits_salphaseion_full"] += 1
                        resultados["detalle_hits_salphaseion"].append({"nombre": nombre_c, "pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_p32_trailing.txt":
                        resultados["hits_p32"] += 1
                        resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_cosmic.txt":
                        resultados["hits_cosmic"] += 1
                        resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_23_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.23")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Total evaluaciones SECP256K1 únicas ejecutadas: {len(secp_evaluados)}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_salphaseion_part1: {resultados['hits_salphaseion_part1']}")
print(f"Aciertos en ct_salphaseion.txt (full): {resultados['hits_salphaseion_full']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
