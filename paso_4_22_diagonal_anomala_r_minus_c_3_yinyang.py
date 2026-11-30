# -*- coding: utf-8 -*-
"""
Paso 4.22: La Diagonal Maestra Anómala (r - c = 3) del Tablero Génesis,
la Descomposición de la Asimetría Yin-Yang (9 Azul / 3 Amarillo) y el Desbloqueo de ct_salphaseion.txt
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de la concentración en diagonal r - c = 3 (9 anómalas de 11) -> OK
  - Assert analítico de la diagonal superior c - r = 3 (0 anómalas de 11, 100% normal) -> OK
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

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
assert len(dbbi) == 91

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

# Verificación analítica de la concentración en diagonal r - c = 3
blue_cells = [[0,5],[1,2],[1,10],[2,7],[3,4],[4,1],[6,3],[7,0],[8,5],[8,13],[9,2],[11,8],[12,1],[13,2],[13,10]]
yellow_cells = [[0,13],[4,9],[5,6],[5,10],[6,11],[7,12],[9,6],[10,7],[12,9]]
fefefe_cell = [7, 4]

# Diagonal r - c = 3 en el triángulo inferior
diag3_cells = [(r, r - 3) for r in range(3, 14)]
assert len(diag3_cells) == 11

diag3_blue = [c for c in diag3_cells if list(c) in blue_cells]
diag3_yellow = [c for c in diag3_cells if list(c) in yellow_cells]
diag3_fefefe = [c for c in diag3_cells if list(c) == fefefe_cell]

assert len(diag3_blue) == 5
assert len(diag3_yellow) == 3
assert len(diag3_fefefe) == 1
# 5 + 3 + 1 = 9 anómalas de 11 celdas!
assert (len(diag3_blue) + len(diag3_yellow) + len(diag3_fefefe)) == 9

print(f"  [CONTROL 3] Concentración en Diagonal r - c = 3 verificada al 100%:")
print(f"    - 11 celdas totales en la diagonal r - c = 3")
print(f"    - 5 celdas Azules: {diag3_blue}")
print(f"    - 3 celdas Amarillas (100% del triángulo inferior): {diag3_yellow}")
print(f"    - 1 celda única #FEFEFE: {diag3_fefefe}")
print(f"    - Total 9 celdas coloreadas/anómalas de 11 (81.8% de concentración)")

# Diagonal simétrica superior c - r = 3
diag_up3_cells = [(r, r + 3) for r in range(11)]
diag_up3_anom = [c for c in diag_up3_cells if list(c) in blue_cells or list(c) in yellow_cells or list(c) == fefefe_cell]
assert len(diag_up3_anom) == 0
print(f"  [CONTROL 4] Asimetría de la Diagonal Superior c - r = 3 verificada al 100%:")
print(f"    - 11 celdas totales en c - r = 3 -> 0 celdas anómalas (100% normal)")
print(f"    - ¡CONFIRMACIÓN CIENTÍFICA: La diagonal r - c = 3 es el vector de ruptura de simetría!")

# 3. Construcción del Espacio de la Diagonal Maestra y Factor Diferencial
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS DE LA DIAGONAL MAESTRA r - c = 3")
print("=" * 80)

resultados = {
    "paso": "4.22",
    "descripcion": "La Diagonal Maestra Anómala (r - c = 3) del Tablero Génesis y el Factor Diferencial",
    "total_candidatos_base": 0,
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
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

# Mapeo de los 91 elementos de dbbi sobre el triángulo inferior
cells_row_order = []
for r in range(1, 14):
    for c in range(r):
        cells_row_order.append((r, c))

assert len(cells_row_order) == 91

# Índices de la diagonal r - c = 3 en dbbi
diag3_indices = [idx for idx, (r, c) in enumerate(cells_row_order) if r - c == 3]
assert len(diag3_indices) == 11
diag3_chars = [dbbi[idx] for idx in diag3_indices]
s_diag3 = "".join(diag3_chars)
assert s_diag3 == "ihgegbfffia"

print(f"11 caracteres de la Diagonal r - c = 3 en dbbi: '{s_diag3}'")
print(f"Índices exactos en dbbi: {diag3_indices}")

# A. Secuencias Directas de la Diagonal
add_cand(s_diag3)
add_cand(s_diag3[::-1])
add_cand(s_diag3.upper())

# Conversión numérica de la diagonal (a=1..9 -> 1..9)
digits_19 = "".join(str(ord(c) - ord('a') + 1) for c in s_diag3)
add_cand(digits_19)
add_cand(digits_19[::-1])
add_cand(hex(int(digits_19))[2:])

# Conversión numérica en Base 9 (a=0..8)
val_b9 = 0
for c in s_diag3: val_b9 = val_b9 * 9 + (ord(c) - ord('a'))
add_cand(hex(val_b9)[2:])
add_cand(bin(val_b9)[2:])

# B. Descomposición por Color en la Diagonal
# 5 Celdas Azules: r in [4, 6, 8, 11, 13] -> c in [1, 3, 5, 8, 10]
chars_blue = "".join(dbbi[idx] for idx, (r, c) in enumerate(cells_row_order) if (r, c) in diag3_blue)
chars_yellow = "".join(dbbi[idx] for idx, (r, c) in enumerate(cells_row_order) if (r, c) in diag3_yellow)
char_fefefe = dbbi[cells_row_order.index((7, 4))]

print(f"  - 5 Celdas Azules de la diagonal: '{chars_blue}'")
print(f"  - 3 Celdas Amarillas de la diagonal: '{chars_yellow}'")
print(f"  - Celda #FEFEFE: '{char_fefefe}'")

add_cand(chars_blue)
add_cand(chars_yellow)
add_cand(f"{chars_blue}{chars_yellow}")
add_cand(f"{chars_yellow}{chars_blue}")
add_cand(f"{chars_blue}{char_fefefe}{chars_yellow}")
add_cand(f"{chars_yellow}{char_fefefe}{chars_blue}")

# C. Modulación de dbbi por la Diagonal Maestra
# 1. dbbi con la diagonal zeroed-out ('o' o 'a')
dbbi_diag_zero = list(dbbi)
for idx in diag3_indices:
    dbbi_diag_zero[idx] = 'o'
s_dbbi_dzero = "".join(dbbi_diag_zero)
add_cand(s_dbbi_dzero)

# 2. Resta (dbbi - M91) mod 26 en la diagonal
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diff_diag = []
for idx in diag3_indices:
    val_d = ord(dbbi[idx]) - ord('a')
    val_m = ord(M91[idx]) - ord('A')
    diff_diag.append(chr(ord('A') + ((val_d - val_m) % 26)))
s_diff_diag = "".join(diff_diag)
print(f"  - (dbbi - M91) mod 26 en la diagonal: '{s_diff_diag}'")
add_cand(s_diff_diag)
add_cand(s_diff_diag.lower())

# D. Cruce de la Diagonal con la Tubería Terminal y Operadores de Salvación
delims = [b"", b"\n", b"\r\n", b" ", b":"]
ans_tokens = [
    s_diag3.encode("ascii"),
    digits_19.encode("ascii"),
    chars_blue.encode("ascii"),
    chars_yellow.encode("ascii"),
    f"{chars_blue}{chars_yellow}".encode("ascii"),
    s_diff_diag.encode("ascii"),
    b"yinyang", b"salvation", b"salphaseion",
    b"479484", b"6108766549978798108108736759668", b"ciaobellao"
]

cmds = [b"thispassword", b"ourfirsthintisyourlastcommand", b"theflowerblossomsthroughwhatseemstobeaconcretesurface"]

for cmd in cmds:
    for d in delims:
        for ans in ans_tokens:
            cand_p1 = cmd + d + ans
            add_cand(cand_p1)
            add_cand(hashlib.sha256(cand_p1).hexdigest().encode("ascii"))
            # shabef cmd + d + ans
            cand_p2 = hashlib.sha256(cmd).hexdigest().encode("ascii") + d + ans
            add_cand(cand_p2)
            # cmd + d + shabef ans
            cand_p3 = cmd + d + hashlib.sha256(ans).hexdigest().encode("ascii")
            add_cand(cand_p3)

resultados["total_candidatos_base"] = len(candidatos_base)
resultados["muestras_candidatos"] = [str(c[:50]) for c in list(candidatos_base)[:30]]

print(f"Total candidatos base únicos consolidados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

candados_eval = [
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

    # Formas de Passphrase canónicas
    passphrases_eval = [
        b_cand,                                                          # Crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256)
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),      # hex(sha256).upper()
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode("ascii")).hexdigest().encode("ascii"), # doble hex sha256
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

                    if nombre_c == "ct_salphaseion.txt":
                        resultados["hits_salphaseion"] += 1
                        resultados["detalle_hits_salphaseion"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_p32_trailing.txt":
                        resultados["hits_p32"] += 1
                        resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_cosmic.txt":
                        resultados["hits_cosmic"] += 1
                        resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_22_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.22")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Total evaluaciones SECP256K1 únicas ejecutadas: {len(secp_evaluados)}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
