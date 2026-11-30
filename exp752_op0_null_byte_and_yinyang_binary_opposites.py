#!/usr/bin/env python3
"""
Exp 752: The OP_0 / Null Byte (0x00) Secret & Yin-Yang as Binary Opposites (OP_0/OP_1).

Hypothesis formulated with the User:
1. Yin-Yang represents the fundamental opposites:
   - Yin = Dark, Negative, False, 0, OP_0 (0x00 / OP_FALSE)
   - Yang = Light, Positive, True, 1, OP_1 (0x51 / OP_TRUE)
   "The seed is planted when opposites attract" -> OP_0 and OP_1.
2. The Null Byte (0x00 / '\\0') as the canonical C/C++ delimiter between the 4 Cosmic ingredients:
   I1 + '\\0' + I2 + '\\0' + I3 + '\\0' + I4
3. The SalPhaseIon sandwich with 0x00 / OP_0 separator.

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Evaluates: ct_salphaseion.txt (80B), ct_p32_trailing.txt (80B), ct_cosmic.txt (1328B).
"""

import os
import sys
import base64
import hashlib
from itertools import product

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 752: EL SECRETO DE OP_0 (0x00), DELIMITADOR NULO Y DUALIDAD YIN-YANG")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and len(res_p2["pt"]) == 648, f"Control P2 falló: {res_p2}"
print(f"  [*] Control P2 PASS: {len(res_p2['pt'])} bytes recuperados.")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"Control P32 falló: {res_p32}"
print(f"  [*] Control P32 PASS: {len(res_p32['pt'])} bytes recuperados.")
print("  [*] CONTROLES POSITIVOS: 2/2 PASS.")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS AUTÉNTICOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Cargando Candados Auténticos...")
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)

# ---------------------------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS: OP_0, DELIMITADOR NULO Y DUALIDAD YIN-YANG
# ---------------------------------------------------------------------------
print("\n[+] 3. Ensamblando el Espacio de OP_0, Separadores Nulos y Dualidad Cósmica...")

# Componentes Cósmicos Canónicos
i1_list = [
    b"yellowblueprimes",
    b"YELLOWBLUEPRIMES",
    b"479484",
    b"479 484",
    b"24",
    b"76"
]

i2_list = [
    b"matrixsumlist",
    b"MATRIXSUMLIST",
    b"6108766549978798108108736759668",
    b"610876654997879 8108108736759668"
]

i3_list = [
    b"lastwordsbeforearchichoice",
    b"LASTWORDSBEFOREARCHICHOICE",
    b"reinserting the prime basics",
    b"reinsertingtheprimebasics",
    b"ciaobellao",
    b"ciao bella o"
]

# yinyang bajo la hipótesis OP_0 / OP_1 / Opuestos
i4_list = [
    b"yinyang",
    b"YINYANG",
    b"salvation",
    b"SALVATION",
    # Bitcoin OP_0 / OP_FALSE / OP_1
    b"OP_0",
    b"op_0",
    b"OP_FALSE",
    b"op_false",
    b"0x00",
    b"0",
    b"\x00",
    # Duality pairs (Yin + Yang)
    b"OP_0 OP_1",
    b"OP_0OP_1",
    b"OP_FALSE OP_TRUE",
    b"OP_FALSEOP_TRUE",
    b"0 1",
    b"01",
    b"\x00\x01",
    b"\x00\x51", # OP_0 (0x00) and OP_1 (0x51 in bitcoin script)
    b"0x00 0x51",
    b"0x000x51",
    b"false true",
    b"falsetrue",
    b"black white",
    b"blackwhite",
    # The 24-bit mask from Genesis duality
    b"0xF73D92",
    b"0x08C26D"
]

delimiters = [
    b"\x00",        # Null byte (C string terminator / OP_0)
    b"\x00\x00",    # Double null byte
    b"",            # Direct concatenation
    b" ",           # Space
    b"_",           # Underscore
    b"-",           # Hyphen
    b":",           # Colon
    b"\n"           # Newline (enter)
]

candidatos_bytes = set()

# A. Ensamblaje de 4 Ingredientes con Delimitadores (especialmente Null Byte)
for i1, i2, i3, i4 in product(i1_list, i2_list, i3_list, i4_list):
    for delim in delimiters:
        combo = delim.join([i1, i2, i3, i4])
        candidatos_bytes.add(combo)
        # SHA256 hex digest
        h = hashlib.sha256(combo).hexdigest().encode("ascii")
        candidatos_bytes.add(h)
        # Raw SHA256 digest
        candidatos_bytes.add(hashlib.sha256(combo).digest())

# B. SalPhaseIon Sandwich con OP_0 / Null Byte
hint1 = b"ourfirsthintisyourlastcommand"
cmd_architect = b"reinserting the prime basics"
cmd_architect_conn = b"reinsertingtheprimebasics"
cmd_source = b"return to the source codes"
cmd_source_conn = b"returntothesourcecodes"
anstoo = b"anstoo"

commands = [cmd_architect, cmd_architect_conn, cmd_source, cmd_source_conn, b"gobacktothefirstpuzzlepiece", b"hushhush"]

for cmd in commands:
    shabef_cmd = hashlib.sha256(cmd).hexdigest().encode("ascii")
    shabef_ans = hashlib.sha256(anstoo).hexdigest().encode("ascii")
    
    # Sandwiches with 0x00 / newline / space
    for delim in [b"\x00", b"\n", b" ", b""]:
        candidatos_bytes.add(shabef_cmd + delim + shabef_ans)
        candidatos_bytes.add(b"thispassword" + delim + shabef_cmd + delim + shabef_ans)
        candidatos_bytes.add(shabef_cmd)
        candidatos_bytes.add(shabef_cmd + delim + b"enter" + delim + shabef_ans)
        candidatos_bytes.add(shabef_cmd + delim + b"\x00" + delim + shabef_ans) # OP_0 as enter

# C. Modulaciones con la Preimagen GSMGIO
preimg = b"GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
for op in [b"\x00", b"OP_0", b"0x00", b"0"]:
    candidatos_bytes.add(preimg + op)
    candidatos_bytes.add(op + preimg)
    candidatos_bytes.add(hashlib.sha256(preimg + op).hexdigest().encode("ascii"))
    candidatos_bytes.add(hashlib.sha256(op + preimg).hexdigest().encode("ascii"))

candidatos_list = list(candidatos_bytes)
print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_list)}")

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO CONTRA salph_inner, p32_trailing Y cosmic
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico Integral (EVP sha256 + md5)...")

targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

hits = []
total_evals = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name}...")
    for pw_b in candidatos_list:
        for kdf in ["sha256", "md5"]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "password": pw_b[:60],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n[HIT] Candado: {c_name} | Password: {pw_b[:50]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals}")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if len(hits) == 0:
    print("\n[+] Conclusión Exp 752: 0 hits directos. La concatenación con delimitador nulo (0x00) y las representaciones de yinyang como OP_0/OP_1 no abren directamente salph_inner, p32_trailing o cosmic bajo EVP sha256/md5.")
