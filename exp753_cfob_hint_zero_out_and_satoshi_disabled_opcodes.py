#!/usr/bin/env python3
"""
Exp 753: The 29-Char Symmetry (cfob ↔ ourfirsthintisyourlastcommand), Zero-Out Mask,
and Satoshi's Bitcoin v0.1 Disabled Opcodes (OP_CAT, OP_SUBSTR, OP_INVERT, OP_XOR, OP_LSHIFT).

Context:
1. cfob (29 chars) and ourfirsthintisyourlastcommand (29 chars) have the EXACT same length.
   - cfob in decimal has 7 zeros at indices {2, 9, 13, 14, 19, 23, 24}.
   - (hint - cfob) mod 26 begins with 'lord'!
2. Satoshi's disabled opcodes in Bitcoin v0.1 (main.cpp/script.cpp):
   - OP_CAT (0x7e), OP_SUBSTR (0x7f), OP_LEFT (0x80), OP_RIGHT (0x81)
   - OP_INVERT (0x83), OP_AND (0x84), OP_OR (0x85), OP_XOR (0x86)
   - OP_LSHIFT (0x98), OP_RSHIFT (0x99)
   In Bitcoin v0.1, these opcodes were FULLY ACTIVE in script.cpp.

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Targets: ct_salphaseion.txt (80B), ct_p32_trailing.txt (80B), ct_cosmic.txt (1328B).
"""

import os
import sys
import base64
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 753: SIMETRÍA 29 CHARS (cfob ↔ hint), MÁSCARA ZERO-OUT Y OPCODES SATOSHI v0.1")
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
# 3. GENERACIÓN DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 3. Generando Candidatos de Simetría 29 chars y Opcodes de Satoshi v0.1...")

cands = set()

# A. Simetría 29 chars: cfob y ourfirsthintisyourlastcommand
cfob_raw = "cfobfdhgdobdgooiigdocdaoofidh"
cfob_digits = [3,6,0,2,6,4,8,7,4,0,2,4,7,0,0,9,9,7,4,0,3,4,1,0,0,6,9,4,8]
hint = "ourfirsthintisyourlastcommand"
hint_nums = [ord(c) - ord('a') for c in hint]

# 1. Modulaciones Vigenère / César dígito a dígito
sub_26 = "".join(chr((h - c) % 26 + ord('a')) for h, c in zip(hint_nums, cfob_digits))
add_26 = "".join(chr((h + c) % 26 + ord('a')) for h, c in zip(hint_nums, cfob_digits))
cands.add(sub_26) # "lordcnkmdilpbsyflkhappbomgrjv"
cands.add(add_26) # "rarhovaalipxpsyxdypavxdomsjrl"
cands.add(hashlib.sha256(sub_26.encode()).hexdigest())
cands.add(hashlib.sha256(add_26.encode()).hexdigest())

# 2. Partición por ceros en cfob
zero_pos = [i for i, c in enumerate(cfob_digits) if c == 0]
nonzero_pos = [i for i, c in enumerate(cfob_digits) if c != 0]

hint_zeros = "".join(hint[i] for i in zero_pos) # "risyaom"
hint_nonzeros = "".join(hint[i] for i in nonzero_pos) # "oufirsthntiourlstcmand"
hint_masked_0 = "".join('0' if i in zero_pos else hint[i] for i in range(29))
hint_masked_space = "".join(' ' if i in zero_pos else hint[i] for i in range(29))

cands.add(hint_zeros)
cands.add(hint_nonzeros)
cands.add(hint_masked_0)
cands.add(hint_masked_space)
cands.add(hint_masked_space.replace("  ", " ").strip())
cands.add(hashlib.sha256(hint_zeros.encode()).hexdigest())
cands.add(hashlib.sha256(hint_nonzeros.encode()).hexdigest())
cands.add(hashlib.sha256(hint_masked_0.encode()).hexdigest())

# 3. Cruces con "thispassword" (el valor decodificado de cfob)
thispw = "thispassword"
cands.add(f"{thispw}{sub_26}")
cands.add(f"{sub_26}{thispw}")
cands.add(f"{thispw} {sub_26}")
cands.add(f"{thispw}:{sub_26}")
cands.add(f"{thispw} lord")
cands.add(f"{thispw}lord")
cands.add(f"lord {thispw}")
cands.add(f"lord{thispw}")
cands.add(hashlib.sha256(f"{thispw}{sub_26}".encode()).hexdigest())
cands.add(hashlib.sha256(f"{thispw} {sub_26}".encode()).hexdigest())
cands.add(hashlib.sha256(f"{thispw}lord".encode()).hexdigest())

# 4. OP_XOR entre bytes de cfob y bytes de hint
xor_bytes = bytes(a ^ b for a, b in zip(cfob_raw.encode("ascii"), hint.encode("ascii")))
cands.add(xor_bytes.hex())
cands.add(hashlib.sha256(xor_bytes).hexdigest())
try:
    cands.add(xor_bytes.decode("latin1"))
except:
    pass

# B. Opcodes de Cadena y Bits de Satoshi v0.1
# Opcodes: OP_CAT, OP_SUBSTR, OP_LEFT, OP_RIGHT, OP_INVERT, OP_LSHIFT
# Comandos canónicos
cmd_arch = "reinserting the prime basics"
cmd_arch_conn = "reinsertingtheprimebasics"
cmd_source = "return to the source codes"
cmd_source_conn = "returntothesourcecodes"
anstoo = "anstoo"

# OP_CAT: Concatenación de hashes shabef
shabef_arch = hashlib.sha256(cmd_arch.encode()).hexdigest()
shabef_arch_conn = hashlib.sha256(cmd_arch_conn.encode()).hexdigest()
shabef_source = hashlib.sha256(cmd_source.encode()).hexdigest()
shabef_source_conn = hashlib.sha256(cmd_source_conn.encode()).hexdigest()
shabef_ans = hashlib.sha256(anstoo.encode()).hexdigest()

# OP_CAT(shabef(cmd), shabef(ans)) y viceversa
cands.add(f"{shabef_arch}{shabef_ans}")
cands.add(f"{shabef_ans}{shabef_arch}")
cands.add(f"{shabef_arch_conn}{shabef_ans}")
cands.add(f"{shabef_source}{shabef_ans}")
cands.add(f"{shabef_source_conn}{shabef_ans}")

# OP_CAT con delimitadores canónicos de Satoshi
for delim in ["", " ", "\n", "\x00", ":", "-"]:
    cands.add(f"{shabef_arch}{delim}{anstoo}")
    cands.add(f"{shabef_arch_conn}{delim}{anstoo}")
    cands.add(f"{cmd_arch}{delim}{anstoo}")
    cands.add(f"{cmd_arch_conn}{delim}{anstoo}")
    cands.add(f"{thispw}{delim}{shabef_arch}{delim}{anstoo}")
    cands.add(f"{thispw}{delim}{shabef_arch_conn}{delim}{anstoo}")

# OP_SUBSTR / OP_LEFT / OP_RIGHT sobre shabef
# Tomar primeros 16, 24, 32 caracteres (hex bytes o raw)
for h in [shabef_arch, shabef_arch_conn, shabef_source]:
    cands.add(h[:16]) # OP_LEFT 16
    cands.add(h[:32]) # OP_LEFT 32
    cands.add(h[32:]) # OP_RIGHT 32
    cands.add(h[-16:]) # OP_RIGHT 16
    cands.add(h[16:48]) # OP_SUBSTR 16 32

# OP_INVERT (Bitwise NOT: ~byte) sobre strings y hashes clave
for s in [hint, sub_26, cmd_arch_conn, "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"]:
    inv_b = bytes([(~b) & 0xFF for b in s.encode("latin1")])
    cands.add(inv_b.hex())
    cands.add(hashlib.sha256(inv_b).hexdigest())
    try:
        cands.add(inv_b.decode("latin1"))
    except:
        pass

# OP_LSHIFT / OP_RSHIFT (desplazamientos de bits)
# Desplazar 1 bit a la izquierda (rellenando con cero) sobre dbbi y titular
for s in [sub_26, "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"]:
    lshift_b = bytes([(b << 1) & 0xFF for b in s.encode("latin1")])
    rshift_b = bytes([(b >> 1) & 0xFF for b in s.encode("latin1")])
    cands.add(lshift_b.hex())
    cands.add(rshift_b.hex())
    cands.add(hashlib.sha256(lshift_b).hexdigest())
    cands.add(hashlib.sha256(rshift_b).hexdigest())

# Nombres literales de los opcodes desactivados como palabras clave
disabled_opcodes_names = [
    "OP_CAT", "OP_SUBSTR", "OP_LEFT", "OP_RIGHT",
    "OP_INVERT", "OP_AND", "OP_OR", "OP_XOR",
    "OP_2MUL", "OP_2DIV", "OP_MUL", "OP_DIV", "OP_MOD",
    "OP_LSHIFT", "OP_RSHIFT"
]
for op in disabled_opcodes_names:
    cands.add(op)
    cands.add(op.lower())
    cands.add(hashlib.sha256(op.encode()).hexdigest())
    cands.add(f"{op} {thispw}")
    cands.add(f"{thispw} {op}")
    cands.add(f"{op} {sub_26}")

candidatos_passwords = list(cands)
print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_passwords)}")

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
    for pw in candidatos_passwords:
        pw_b = pw.encode("latin1", errors="ignore")
        for kdf in ["sha256", "md5"]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "password": pw[:60],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n[HIT] Candado: {c_name} | Password: {pw[:50]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals}")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if len(hits) == 0:
    print("\n[+] Conclusión Exp 753: 0 hits directos. La simetría 29 chars (cfob ↔ hint), la máscara de 7 ceros (lord...), y los opcodes desactivados de Satoshi v0.1 no abren directamente salph_inner, p32_trailing o cosmic bajo EVP sha256/md5.")
