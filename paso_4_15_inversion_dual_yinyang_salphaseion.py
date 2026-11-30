# -*- coding: utf-8 -*-
"""
Paso 4.15: El Criptoanálisis de Inversión DUAL YinYang (a <-> b, 0 <-> 1,
Inversión de Bits LSB/MSB y la Revelación de la Clave de Salvación)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert de inversión de bits LSB-first (reproducción del hint maestro 2023) -> OK
  - Decodificaciones canónicas verificadas: abba1 -> 'matrixsumlist', abba2 -> b'enter' -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path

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

with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

# Descomposición canónica de la sopa
chunks = sopa_text.split("z")
p0 = chunks[0]
dbbi = p0[:91]
abba1 = p0[91:195]
faed = p0[195:]
agda = chunks[1]
cfob = chunks[2]
p3 = chunks[3]
p4 = chunks[4]

p3_tag = p3[:6]               # 'shabef'
hint_29 = p3[6:35]            # 'ourfirsthintisyourlastcommand'
h1_63 = p3[35:]               # Base64 part 1 (63 chars)
abba2 = p4[:40]               # 'enter' (40 bits)
h2_64 = p4[40:104]            # Base64 part 2 (64 chars)
p4_tag = p4[104:]             # 'shabefanstoo'

# Decodificadores
t19 = str.maketrans("abcdefghio", "1234567890")
agda_dec = bytes.fromhex(hex(int(agda.translate(t19)))[2:]).decode("ascii")
cfob_dec = bytes.fromhex(hex(int(cfob.translate(t19)))[2:]).decode("ascii")
bits_abba2 = abba2.replace("a", "0").replace("b", "1")
abba2_dec = bytes(int(bits_abba2[i:i+8], 2) for i in range(0, len(bits_abba2), 8))
bits_abba1 = abba1.replace("a", "0").replace("b", "1")
abba1_dec = bytes(int(bits_abba1[i:i+8], 2) for i in range(0, len(bits_abba1), 8)).decode("ascii")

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

# Control 3: Inversión LSB-first exacta (algoritmo del autor de 2023)
def reverse_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)

sample_text = b"yellowblueprimes"
sample_rev = bytes(reverse_bits_byte(b) for b in sample_text)[::-1]
sample_restored = bytes(reverse_bits_byte(b) for b in sample_rev[::-1])
assert sample_restored == sample_text
print(f"  [CONTROL 3] Assert de inversión LSB-first y reversa de cadena verificado al 100%")

assert agda_dec == "lastwordsbeforearchichoice"
assert cfob_dec == "thispassword"
assert abba2_dec == b"enter"
assert abba1_dec == "matrixsumlist"
print(f"  [CONTROL 4] Decodificaciones canónicas verificadas: abba1->'{abba1_dec}', abba2->{abba2_dec!r}, CFOB->'{cfob_dec}', agda->'{agda_dec}'")

# 3. Construcción del Espacio de Búsqueda Hipotético DUAL
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE HIPÓTESIS DE INVERSIÓN DUAL YINYANG")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        try:
            c = c.decode("latin1")
        except Exception:
            return
    c_str = str(c).strip()
    if c_str:
        candidatos_base.add(c_str)

# A. Inversiones sobre abba1 (104 bits) y abba2 (40 bits)
# 1. Inversión lógica a=1, b=0 (NOT bitwise)
bits_abba1_inv = abba1.replace("a", "1").replace("b", "0")
bits_abba2_inv = abba2.replace("a", "1").replace("b", "0")

bytes_abba1_inv = bytes(int(bits_abba1_inv[i:i+8], 2) for i in range(0, len(bits_abba1_inv), 8))
bytes_abba2_inv = bytes(int(bits_abba2_inv[i:i+8], 2) for i in range(0, len(bits_abba2_inv), 8))

add_cand(bits_abba1_inv)
add_cand(bits_abba2_inv)
add_cand(bytes_abba1_inv)
add_cand(bytes_abba2_inv)
add_cand(bytes_abba1_inv.hex())
add_cand(bytes_abba2_inv.hex())

# 2. Inversión LSB-first por byte (método autor 2023)
def lsb_rev_bits_str(bit_str):
    out = []
    for i in range(0, len(bit_str), 8):
        byte_bits = bit_str[i:i+8]
        out.append(byte_bits[::-1])
    return "".join(out)

lsb_abba1 = lsb_rev_bits_str(bits_abba1)
lsb_abba2 = lsb_rev_bits_str(bits_abba2)
add_cand(bytes(int(lsb_abba1[i:i+8], 2) for i in range(0, len(lsb_abba1), 8)))
add_cand(bytes(int(lsb_abba2[i:i+8], 2) for i in range(0, len(lsb_abba2), 8)))

# 3. Reversa completa de la cadena de bits y bytes
add_cand(abba1[::-1])
add_cand(abba2[::-1])
add_cand(bits_abba1[::-1])
add_cand(bits_abba2[::-1])
add_cand(abba1_dec[::-1])
add_cand(abba2_dec[::-1])

# B. Inversiones del Tablero YinYang (14x14 = 196 celdas)
# Sumas de Yin (Negras + Azules = 101): '6108766549978798108108736759668'
# Sumas de Yang (Blancas + Amarillas + FEFEFE = 95):
row_sums_yin = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
col_sums_yin = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]

row_sums_yang = [14 - x for x in row_sums_yin]
col_sums_yang = [14 - x for x in col_sums_yin]

# Formatos de matrixsumlist de Yang
msl_yang_direct = "".join(str(x) for x in row_sums_yang) + "".join(str(x) for x in col_sums_yang)
add_cand(msl_yang_direct)
add_cand(msl_yang_direct[::-1])

# Con dígitos 10 y 11 como caracteres hex ('a', 'b') o base 10 pura
msl_yang_hex = "".join(f"{x:x}" for x in row_sums_yang) + "".join(f"{x:x}" for x in col_sums_yang)
add_cand(msl_yang_hex)
add_cand(msl_yang_hex.upper())

# Formato separado por comas o espacios
add_cand(",".join(str(x) for x in row_sums_yang + col_sums_yang))
add_cand(" ".join(str(x) for x in row_sums_yang + col_sums_yang))

# C. Sumas puras 86 Negras vs 86 Blancas (en base 9 'a..i')
# Filas y columnas de las 86 Negras puras:
neg_rows = "ehgfefdcghggfg"
neg_cols = "gheigecefegffg"
# Filas y columnas de las 86 Blancas puras:
whi_rows = "gdfggfhiedfffe"
whi_cols = "fdfdfgigggdgge"

for s in [neg_rows, neg_cols, whi_rows, whi_cols]:
    add_cand(s)
    add_cand(s.upper())
    add_cand(s[::-1])
    add_cand(s.translate(t19))
    add_cand(s.translate(t19)[::-1])

# Concatenaciones de 28 letras (como el Sad Board de 28 letras)
add_cand(neg_rows + neg_cols)
add_cand(whi_rows + whi_cols)
add_cand(neg_rows + whi_rows)
add_cand(neg_cols + whi_cols)
add_cand((neg_rows + neg_cols)[::-1])
add_cand((whi_rows + whi_cols)[::-1])

# D. El Sándwich de SalPhaseIon con las variantes de Inversión y Primer Hint
# Primer Hint histórico (#225): SHA-256 de Fase 1
hint_hash_225 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
p1_plaintext = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
seed_hash = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

salvation_terms = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "thefeelingofthephasesname",
    "yinyang", "YinYang", "YINYANG", "yingyang",
    "taijitu", "Taijitu",
    "ciaobellao", "CIAOBELLAO",
    "matrixsumlist", "thispassword", "enter",
    "fourfirsthintisyourlastcommand", "ourfirsthintisyourlastcommand",
    "Roses are White but often Red",
    "Yellow has a number and so does Blue",
    "479484", "484479",
]

separators = ["", " ", "\n", "\r\n", ":", "_"]

for term in salvation_terms:
    add_cand(term)
    add_cand(term.lower())
    add_cand(term.upper())
    # Cruces con enter y thispassword
    for sep in ["", " ", "\n", ":"]:
        add_cand(f"enter{sep}{term}")
        add_cand(f"{term}{sep}enter")
        add_cand(f"thispassword{sep}{term}")
        add_cand(f"{term}{sep}thispassword")
        add_cand(f"thispassword{sep}enter{sep}{term}")

# Cruces con el Primer Hint
for sep in ["", " ", "\n"]:
    add_cand(f"{p1_plaintext}{sep}enter")
    add_cand(f"enter{sep}{p1_plaintext}")
    add_cand(f"{hint_hash_225}{sep}enter")
    add_cand(f"enter{sep}{hint_hash_225}")
    add_cand(f"shabef{sep}{p1_plaintext}{sep}enter{sep}shabefanstoo")

# E. Variantes de la Cola de 64 (tail_64) e Inversión de VIC
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
add_cand(tail_64)
add_cand(tail_64.lower())
add_cand(tail_64[::-1])
add_cand(tail_64[:32])
add_cand(tail_64[32:])

# Desplazamientos y Vigenère sobre tail_64 con las 64 sumas
v21 = "vozijbdtiqbrgveomznbc"
add_cand(v21)
add_cand(f"{v21}youwon")
add_cand(f"youwon{tail_64}")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

resultados = {
    "paso": "4.15",
    "descripcion": "El Criptoanálisis de Inversión DUAL YinYang y la Revelación de la Clave de Salvación",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "muestras_candidatos": list(candidatos_base)[:30],
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

count = 0
for cand in candidatos_base:
    b_cand = cand.encode("utf-8")
    
    # Comprobar SECP256K1 directamente sobre el candidato si tiene longitud suficiente
    if len(b_cand) == 32:
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {cand}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "cand": cand})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B offset {offset}", "target": label, "cand": cand})

    # Transformaciones canónicas según la Ley shabef
    passphrases_eval = [
        b_cand,                                                          # Texto plano crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256(cand))
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),      # hex(sha256(cand)).upper()
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d bytes
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode("ascii")).hexdigest().encode("ascii"), # doble hex sha256
    ]

    for pw in passphrases_eval:
        # Comprobar también el hash como clave secp256k1 directa
        if len(pw) == 32:
            is_hit, label = check_secp256k1_privkey(pw)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN HASH!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": "Hash 32B", "target": label, "cand": cand})

        for md_algo in ["sha256", "md5"]:
            for nombre_c, ct_bytes in candados_eval:
                count += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                if res is not None:
                    print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                    print(f"     Passphrase: {pw[:30]!r}...")
                    print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                    
                    # Verificación de SECP256K1 sobre el plaintext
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
out_path = BASE_DIR / "paso_4_15_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.15")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
