# -*- coding: utf-8 -*-
"""
Paso 4.8: La Hipótesis de Inversión de Polaridad Dual (Yin-Yang Bit Inversion)
sobre los Bloques Binarios abba1, abba2, los 24 Bits de Color y el Acoplamiento Modular
======================================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Inspiración: Hipótesis de inversión de polaridad planteada por el usuario ("¿y si invirtió algunas?")
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK
  - Demostración de inversión de polaridad bit a bit: not_bits(not_bits(x)) == x -> OK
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

# 1. Cargar candados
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

c0 = sopa_text.split("z")[0]
dbbi = c0[:91]
msl_bits = c0[91:195] # 104 bits
faed = c0[195:]       # 570 chars
abba2 = sopa_text.split("z")[4][:40]

m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# 2. Verificación de Controles Positivos
print("=" * 70)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS")
print("=" * 70)

# Control 1: Phase 2
h_p2 = hashlib.sha256(b"causality").hexdigest().encode()
res_c1 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_c1 is not None, "FALLO CONTROL POSITIVO 1: Phase 2"
print("  [OK] Control Positivo 1 (Phase 2): Detectado correctamente ->", res_c1["tipo"])

# Control 2: Phase 3.2
key_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p32 = hashlib.sha256(key_p32).hexdigest().encode()
res_c2 = evaluar_candidato_aes(ct_p32_full, h_p32, md="sha256")
assert res_c2 is not None, "FALLO CONTROL POSITIVO 2: Phase 3.2"
print("  [OK] Control Positivo 2 (Phase 3.2): Detectado correctamente ->", res_c2["tipo"])

# Control 3: Inversión de bits analítica
def not_bits(b_str: str) -> str:
    return "".join("1" if c == "0" else "0" for c in b_str)

test_b = "10110010110"
assert not_bits(not_bits(test_b)) == test_b, "FALLO CONTROL POSITIVO 3: not_bits"
print("  [OK] Control Positivo 3: Identidad de inversión de polaridad validada al 100%")

print("  Todos los controles positivos superados con éxito.")

# 3. Construcción del Espacio de Candidatos
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.8 (INVERSIÓN DE POLARIDAD)")
print("=" * 70)

# A. Inversión de polaridad en abba1 (104 bits) y abba2 (40 bits)
# abba1 normal (a=0, b=1 -> matrixsumlist)
bits_msl_norm = "".join("0" if c == "a" else "1" for c in msl_bits)
b_msl_norm = bytes([int(bits_msl_norm[i:i+8], 2) for i in range(0, 104, 8)])
assert b_msl_norm == b"matrixsumlist"

# abba1 invertido (a=1, b=0)
bits_msl_inv = not_bits(bits_msl_norm)
b_msl_inv = bytes([int(bits_msl_inv[i:i+8], 2) for i in range(0, 104, 8)])

# abba2 normal (a=0, b=1 -> enter)
bits_enter_norm = "".join("0" if c == "a" else "1" for c in abba2)
b_enter_norm = bytes([int(bits_enter_norm[i:i+8], 2) for i in range(0, 40, 8)])
assert b_enter_norm == b"enter"

# abba2 invertido (a=1, b=0)
bits_enter_inv = not_bits(bits_enter_norm)
b_enter_inv = bytes([int(bits_enter_inv[i:i+8], 2) for i in range(0, 40, 8)])

# B. Los 24 bits de color de la espiral Génesis (15 Blue, 9 Yellow)
# Secuencia: B B B B Y B B B Y Y B B B B Y B B Y Y B Y Y B Y
spiral_colors = "BBBBYBBBYYBBBBYBBYYBYYBY"
bits_spiral_norm = "".join("0" if c == "B" else "1" for c in spiral_colors)
bits_spiral_inv = not_bits(bits_spiral_norm)

b_spiral_norm = bytes([int(bits_spiral_norm[i:i+8], 2) for i in range(0, 24, 8)])
b_spiral_inv = bytes([int(bits_spiral_inv[i:i+8], 2) for i in range(0, 24, 8)])

# Involución H8 sobre los bits de color (Fórmula 19 del proyecto)
def h8_bytes(b: bytes) -> bytes:
    rev_bits = [int(f"{byte:08b}"[::-1], 2) for byte in b]
    return bytes(rev_bits[::-1])

b_spiral_h8_norm = h8_bytes(b_spiral_norm)
b_spiral_h8_inv = h8_bytes(b_spiral_inv)

# C. Partición invertida de faed (570 chars) bajo abba1
sub_a = "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi" # 48 chars
sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca" # 56 chars

def to_base9_int(s):
    val = 0
    for c in s: val = val * 9 + (ord(c) - ord('a'))
    return val

# Polaridad normal: Sub A (19B) + Sub B (23B) = 42B
val_a = to_base9_int(sub_a)
val_b = to_base9_int(sub_b)
b_sub_a = val_a.to_bytes((val_a.bit_length() + 7) // 8, 'big')
b_sub_b = val_b.to_bytes((val_b.bit_length() + 7) // 8, 'big')
faed_42b_norm = b_sub_a + b_sub_b

# Polaridad invertida de orden: Sub B (23B) + Sub A (19B) = 42B
faed_42b_rev_order = b_sub_b + b_sub_a

# Polaridad invertida de dígitos (Base 9 complement: d -> 8 - d)
sub_a_comp = "".join([chr(ord('a') + (8 - (ord(c) - ord('a')))) for c in sub_a])
sub_b_comp = "".join([chr(ord('a') + (8 - (ord(c) - ord('a')))) for c in sub_b])
val_a_comp = to_base9_int(sub_a_comp)
val_b_comp = to_base9_int(sub_b_comp)
b_sub_a_comp = val_a_comp.to_bytes((val_a_comp.bit_length() + 7) // 8, 'big')
b_sub_b_comp = val_b_comp.to_bytes((val_b_comp.bit_length() + 7) // 8, 'big')
faed_42b_comp = b_sub_a_comp + b_sub_b_comp
faed_42b_hybrid1 = b_sub_a + b_sub_b_comp
faed_42b_hybrid2 = b_sub_a_comp + b_sub_b

# Bitwise NOT (XOR 0xFF) sobre faed_42b
not_faed_42b = bytes([x ^ 0xFF for x in faed_42b_norm])

# D. Inversión Modular en tail_64 y el Segmento de 24
seg_24_norm = "XMJYLZBUWERDNXYDESKUOBXC"
blue_15 = "XMJYLZBUWERDNXY"
yellow_9_norm = "DESKUOBXC"
yellow_9_beau = "XWIQGMZDY"  # Beaufort (m91 - dbbi) % 26
yellow_9_atbash = "WVHPFLYCX" # Atbash

seg_24_inv1 = f"{blue_15}{yellow_9_beau}"
seg_24_inv2 = f"{blue_15}{yellow_9_atbash}"
seg_24_inv3 = f"{yellow_9_beau}{blue_15}"

thispw = "thispassword"
enter_cmd = "enter"
lw = "ciaobellao"
msl_str = "6108766549978798108108736759668"

raw_passwords = set()

# 1. Variantes binarias y hex de abba1 y abba2 invertidos
for b_cand, lbl in [(b_msl_inv, "msl_inv"), (b_enter_inv, "enter_inv")]:
    raw_passwords.add(b_cand)
    raw_passwords.add(b_cand.hex().encode("utf-8"))
    raw_passwords.add(b_cand.hex().upper().encode("utf-8"))
    for sep in [b"", b" ", b"\n"]:
        raw_passwords.add(b"thispassword" + sep + b_cand)
        raw_passwords.add(b_cand + sep + b"thispassword")

# 2. Variantes de los 24 bits de color de la espiral
for b_sp, lbl in [(b_spiral_norm, "sp_norm"), (b_spiral_inv, "sp_inv"), 
                  (b_spiral_h8_norm, "sp_h8_norm"), (b_spiral_h8_inv, "sp_h8_inv")]:
    raw_passwords.add(b_sp)
    raw_passwords.add(b_sp.hex().encode("utf-8"))
    raw_passwords.add(b_sp.hex().upper().encode("utf-8"))
    for st in ["thispassword", "enter", "salvation"]:
        raw_passwords.add(f"{st}_{b_sp.hex()}".encode("utf-8"))
        raw_passwords.add(f"{b_sp.hex()}_{st}".encode("utf-8"))

# 3. Variantes de faed 42B con inversión de polaridad
faed_variants = [
    faed_42b_norm,
    faed_42b_rev_order,
    faed_42b_comp,
    faed_42b_hybrid1,
    faed_42b_hybrid2,
    not_faed_42b
]

for fv in faed_variants:
    raw_passwords.add(fv)
    raw_passwords.add(fv.hex().encode("utf-8"))
    raw_passwords.add(fv.hex().upper().encode("utf-8"))
    for st in [thispw, enter_cmd, "salvation", "yinyang"]:
        raw_passwords.add(f"{st}_{fv.hex()}".encode("utf-8"))
        raw_passwords.add(f"{fv.hex()}_{st}".encode("utf-8"))
        raw_passwords.add(f"{st}\n{fv.hex()}".encode("utf-8"))

# 4. Variantes del segmento 24 con Yellow invertido
for s24 in [seg_24_norm, seg_24_inv1, seg_24_inv2, seg_24_inv3]:
    raw_passwords.add(s24.encode("utf-8"))
    raw_passwords.add(s24.lower().encode("utf-8"))
    # Receta cósmica H8 con s24
    for yy in ["yinyang", "42", "D", "104", "#FEFEFE"]:
        for sep in ["", "_", " ", "\n"]:
            rc = f"{s24}{sep}{msl_str}{sep}{lw}{sep}{yy}".encode("utf-8")
            raw_passwords.add(rc)
            raw_passwords.add(rc.lower())

passwords_lista = sorted(list(raw_passwords), key=lambda x: (len(x), x))
print(f"Total candidatos de passphrase únicos construidos: {len(passwords_lista)}")

# Búsqueda SECP256K1 sobre los hashes de candidatos y buffers de 32B
print("\n  Evaluando claves privadas SECP256K1...")
secp_hits = []
for p in passwords_lista:
    # Si mide exactamente 32 bytes, chequear directo
    if len(p) == 32:
        is_hit, wname = check_secp256k1_privkey(p)
        if is_hit:
            secp_hits.append((repr(p), wname))
            print(f"  🚨 SECP256K1 HIT DIRECTO (32B): {repr(p)} -> {wname}")
    
    # Evaluar SHA-256
    h = hashlib.sha256(p).digest()
    is_hit, wname = check_secp256k1_privkey(h)
    if is_hit:
        secp_hits.append((f"sha256({repr(p)})", wname))
        print(f"  🚨 SECP256K1 HIT SHA-256: sha256({repr(p)}) -> {wname}")

print(f"  Total comprobaciones SECP256K1: {len(passwords_lista)} -> Hits: {len(secp_hits)}")

# 4. Evaluación Criptográfica sobre los 3 Candados
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_salphaseion.txt, ct_p32_trailing.txt Y ct_cosmic.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evals = 0

targets = [
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

for idx, pw in enumerate(passwords_lista):
    pw_sha = hashlib.sha256(pw).hexdigest().encode("utf-8")
    variantes = [(pw, "raw"), (pw_sha, "sha256hex")]
    
    for val_pw, tipo_pw in variantes:
        for md in ["sha256", "md5"]:
            for name, ct_bytes, hit_list in targets:
                total_evals += 1
                res = evaluar_candidato_aes(ct_bytes, val_pw, md=md)
                if res is not None:
                    hit_info = {
                        "pw_repr": repr(pw),
                        "pw_len": len(pw),
                        "tipo_pw": tipo_pw,
                        "md": md,
                        "resultado": res
                    }
                    hit_list.append(hit_info)
                    print(f"  🚨🚨 HIT DETECTADO EN {name}! ({md}, {tipo_pw}) -> {res['tipo']}")
                    print(f"     Clave: {repr(pw)}")
                    print(f"     Detalle: {res}")

print(f"\nEvaluaciones totales ejecutadas: {total_evals}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:       {len(hits_cosmic)}")

# 5. Guardar resultados
output_data = {
    "paso": "4.8",
    "descripcion": "Hipótesis de Inversión de Polaridad Dual (Yin-Yang Bit Inversion)",
    "total_candidatos": len(passwords_lista),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": [repr(p) for p in passwords_lista[:30]],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

out_path = BASE_DIR / "paso_4_8_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
