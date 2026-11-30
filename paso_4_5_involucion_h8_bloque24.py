# -*- coding: utf-8 -*-
"""
Paso 4.5: La Involución H8 (Bit-Reversal y Byte-Reversal) sobre el Bloque de 24 Caracteres
(XMJYLZBUWERDNXYDESKUOBXC) y tail_64
========================================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> OK
  - ct_phase32.txt con sha256("jacquefresco...") -> OK
  - Demostración de involución matemática: h8(h8(x)) == x y atbash(atbash(x)) == x -> OK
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
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Funciones de Transformación H8 e Involución
def h8_transform(b: bytes) -> bytes:
    """Invierte los bits dentro de cada byte y luego invierte la secuencia de bytes completa."""
    rev_bits = [int(f"{byte:08b}"[::-1], 2) for byte in b]
    return bytes(rev_bits[::-1])

def bit_reverse_only(b: bytes) -> bytes:
    """Solo invierte los bits dentro de cada byte (sin cambiar el orden de los bytes)."""
    return bytes([int(f"{byte:08b}"[::-1], 2) for byte in b])

def byte_reverse_only(b: bytes) -> bytes:
    """Solo invierte el orden de los bytes."""
    return b[::-1]

def atbash_str(s: str) -> str:
    """Aplica la involución modular alfabética Atbash (A <-> Z, B <-> Y, etc.)."""
    res = []
    for c in s:
        if 'A' <= c <= 'Z':
            res.append(chr(ord('Z') - (ord(c) - ord('A'))))
        elif 'a' <= c <= 'z':
            res.append(chr(ord('z') - (ord(c) - ord('a'))))
        else:
            res.append(c)
    return "".join(res)

def pack_5bit(s: str) -> bytes:
    """Empaqueta una cadena A-Z en grupos de 5 bits (A=0 ... Z=25)."""
    bits = ""
    for c in s.upper():
        val = ord(c) - ord('A')
        bits += f"{val:05b}"
    # Pad to multiple of 8
    pad_len = (8 - (len(bits) % 8)) % 8
    bits += "0" * pad_len
    byte_vals = [int(bits[i:i+8], 2) for i in range(0, len(bits), 8)]
    return bytes(byte_vals)

# 3. Verificación de Controles Positivos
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

# Control 3: Involución H8 (f(f(x)) == x)
test_payload = b"YELLOWBLUEPRIMES_GSMG_TEST_12345"
assert h8_transform(h8_transform(test_payload)) == test_payload, "FALLO CONTROL POSITIVO 3: Involución H8"
print("  [OK] Control Positivo 3: Involución matemática H8 validada (f(f(x)) == x)")

# Control 4: Involución Atbash (g(g(x)) == x)
test_atbash_payload = "XMJYLZBUWERDNXYDESKUOBXC"
assert atbash_str(atbash_str(test_atbash_payload)) == test_atbash_payload, "FALLO CONTROL POSITIVO 4: Involución Atbash"
print("  [OK] Control Positivo 4: Involución alfabética Atbash validada (g(g(x)) == x)")

print("  Todos los controles positivos superados al 100%.")

# 4. Construcción de Candidatos
print("\n" + "=" * 70)
print("2. CONSTRUCCIÓN DE CANDIDATOS PARA PASO 4.5 (INVOLUCIÓN H8)")
print("=" * 70)

blue_15 = "XMJYLZBUWERDNXY"
yellow_9 = "DESKUOBXC"
seg_24 = "XMJYLZBUWERDNXYDESKUOBXC"
block_24_left = "XCPKWGBNXDGJGDUNNVMPBTFP"
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

# 4.1 Búsqueda Exhaustiva SECP256K1 sobre tail_64 transformado por H8
print("\n  Evaluando claves privadas SECP256K1 sobre ventanas de 32 bytes de tail_64 transformado...")
secp_hits = []

transformaciones_tail = {
    "tail_64_raw": tail_64.encode("latin1"),
    "tail_64_h8": h8_transform(tail_64.encode("latin1")),
    "tail_64_rev_bits": bit_reverse_only(tail_64.encode("latin1")),
    "tail_64_rev_bytes": byte_reverse_only(tail_64.encode("latin1")),
    "tail_64_atbash": atbash_str(tail_64).encode("latin1"),
    "tail_64_atbash_h8": h8_transform(atbash_str(tail_64).encode("latin1")),
    "tail_64_atbash_rev_bits": bit_reverse_only(atbash_str(tail_64).encode("latin1")),
    "tail_64_atbash_rev_bytes": byte_reverse_only(atbash_str(tail_64).encode("latin1"))
}

for name_t, buffer_64 in transformaciones_tail.items():
    # Ventanas deslizantes de 32 bytes
    for offset in range(len(buffer_64) - 31):
        window_32 = buffer_64[offset:offset+32]
        is_hit, wname = check_secp256k1_privkey(window_32)
        if is_hit:
            secp_hits.append((f"{name_t}[off_{offset}]", wname))
            print(f"  🚨 SECP256K1 HIT DIRECTO: {name_t}[off_{offset}] -> {wname}")
        
        # También evaluar SHA-256 de la ventana de 32 bytes
        h_win = hashlib.sha256(window_32).digest()
        is_hit_h, wname_h = check_secp256k1_privkey(h_win)
        if is_hit_h:
            secp_hits.append((f"sha256({name_t}[off_{offset}])", wname_h))
            print(f"  🚨 SECP256K1 HIT SHA256: sha256({name_t}[off_{offset}]) -> {wname_h}")

    # Evaluar SHA-256 del buffer completo de 64 bytes
    h_full = hashlib.sha256(buffer_64).digest()
    is_hit_full, wname_full = check_secp256k1_privkey(h_full)
    if is_hit_full:
        secp_hits.append((f"sha256({name_t}_full)", wname_full))
        print(f"  🚨 SECP256K1 HIT SHA256 FULL: sha256({name_t}_full) -> {wname_full}")

print(f"  Total comprobaciones SECP256K1 ejecutadas: {len(transformaciones_tail) * 33 * 2 + len(transformaciones_tail)} -> Hits: {len(secp_hits)}")

# 4.2 Candidatos de Passphrase para OpenSSL AES
raw_passwords = set()

# Lista de cadenas base
cadenas_base = [
    seg_24,
    seg_24.lower(),
    blue_15,
    yellow_9,
    block_24_left,
    f"{yellow_9}{blue_15}",
    f"{blue_15}{yellow_9}",
    tail_64,
    tail_64.lower()
]

# Agregar versiones Atbash
for s in list(cadenas_base):
    cadenas_base.append(atbash_str(s))

msl = "6108766549978798108108736759668"
lw = "ciaobellao"
thispw = "thispassword"
enter_cmd = "enter"

for s in cadenas_base:
    b = s.encode("utf-8")
    
    # 1. Variantes de inversión sobre b
    b_h8 = h8_transform(b)
    b_rev_bits = bit_reverse_only(b)
    b_rev_bytes = byte_reverse_only(b)
    
    for variant in [b, b_h8, b_rev_bits, b_rev_bytes]:
        # Formas en string / bytes
        raw_passwords.add(variant)
        raw_passwords.add(variant.hex().encode("utf-8"))
        raw_passwords.add(variant.hex().upper().encode("utf-8"))
        
        # Si es decodificable como ascii
        try:
            ascii_str = variant.decode("latin1")
            raw_passwords.add(ascii_str.encode("utf-8"))
        except:
            pass

    # 2. Empaquetado de 5 bits para cadenas de solo letras
    if s.isalpha():
        p5 = pack_5bit(s)
        p5_h8 = h8_transform(p5)
        p5_rev_bits = bit_reverse_only(p5)
        for pv in [p5, p5_h8, p5_rev_bits]:
            raw_passwords.add(pv)
            raw_passwords.add(pv.hex().encode("utf-8"))
            raw_passwords.add(pv.hex().upper().encode("utf-8"))

    # 3. Receta Cósmica H8 con el bloque transformado
    # ybp + msl + lw + yy
    for ybp_form in [s, atbash_str(s), b_h8.hex(), b_rev_bits.hex()]:
        for yy in ["yinyang", "8686", "172", "42", "CIV", "104", "D"]:
            for sep in ["", "_", " ", "\n"]:
                recipe_str = f"{ybp_form}{sep}{msl}{sep}{lw}{sep}{yy}"
                r_bytes = recipe_str.encode("utf-8")
                raw_passwords.add(r_bytes)
                raw_passwords.add(h8_transform(r_bytes))
                raw_passwords.add(bit_reverse_only(r_bytes))

    # 4. Cruces con directivas de la sopa SalPhaseIon
    for directive in [thispw, enter_cmd, f"{thispw}\n{enter_cmd}"]:
        for sep in ["", "_", " ", "\n"]:
            cross_1 = f"{directive}{sep}{s}".encode("utf-8")
            cross_2 = f"{s}{sep}{directive}".encode("utf-8")
            raw_passwords.add(cross_1)
            raw_passwords.add(cross_2)
            raw_passwords.add(h8_transform(cross_1))
            raw_passwords.add(h8_transform(cross_2))

passwords_lista = sorted(list(raw_passwords), key=lambda x: (len(x), x))
print(f"Total candidatos de passphrase únicos construidos: {len(passwords_lista)}")

# 5. Evaluación Criptográfica sobre los 3 Candados
print("\n" + "=" * 70)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE ct_p32_trailing.txt, ct_salphaseion.txt Y ct_cosmic.txt")
print("=" * 70)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evals = 0

targets = [
    ("ct_p32_trailing.txt", ct_p32, hits_p32),
    ("ct_salphaseion.txt", ct_salph, hits_salph),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

for idx, pw in enumerate(passwords_lista):
    # Generar variantes de OpenSSL EVP:
    # 1. Contraseña directa (bytes)
    # 2. SHA-256 de la contraseña en hex (formato estándar de Phase 2 y Phase 3.2)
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
print(f"Hits en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Hits en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Hits en ct_cosmic.txt:       {len(hits_cosmic)}")

# 6. Registro Persistente de Resultados
output_data = {
    "paso": "4.5",
    "descripcion": "Evaluación de la Involución H8 y Atbash sobre Bloque 24 y tail_64",
    "total_candidatos": len(passwords_lista),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_cosmic": hits_cosmic
}

out_path = BASE_DIR / "paso_4_5_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_path}")
