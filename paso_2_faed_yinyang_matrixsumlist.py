# -*- coding: utf-8 -*-
"""
Paso 2: Análisis Forense de faed (570) acoplado a matrixsumlist (104 bits)
========================================================================
Entrada:
  faed = 570 caracteres base-9 ('a'..'i')
  matrixsumlist = 104 bits ('a' y 'b', 48 'a' y 56 'b')
  104 primos <= 570 (pi(570) = 104)

Objetivo:
  1. Extraer los 104 caracteres primos de faed.
  2. Bipartición unívoca por matrixsumlist (Subcadena A: 48 chars, Subcadena B: 56 chars).
  3. Conversión de bases: Base-9, Base-10 (método AGDA/CFOB) -> Hex -> Bytes/ASCII.
  4. Evaluación de los bytes resultantes contra SECP256K1 (HALF/LUCY) y ct_salphaseion.txt / ct_cosmic.txt.
"""

import sys, os, hashlib, json, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import check_secp256k1_privkey, SECP_N, evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

# 1. Cargar sopa y extraer faed y matrixsumlist
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa = f.read().strip()

matrixsumlist_bits = sopa[91:195]
faed = sopa[195:765]

assert len(matrixsumlist_bits) == 104
assert len(faed) == 570
assert matrixsumlist_bits.count('a') == 48
assert matrixsumlist_bits.count('b') == 56

# 2. Generar los 104 primos <= 570
def criba_primos(n):
    es_primo = [True] * (n + 1)
    es_primo[0] = es_primo[1] = False
    for p in range(2, int(n**0.5) + 1):
        if es_primo[p]:
            for i in range(p*p, n + 1, p):
                es_primo[i] = False
    return [p for p in range(2, n + 1) if es_primo[p]]

primos_570 = criba_primos(570)
assert len(primos_570) == 104, f"Se esperaban 104 primos, se obtuvieron {len(primos_570)}"

# 3. Extracción de los 104 caracteres primos (1-indexed: faed[p-1])
primes_chars = [faed[p - 1] for p in primos_570]
primes_104_str = "".join(primes_chars)

# 4. Bipartición por matrixsumlist (abba1)
sub_a = "".join(ch for ch, bit in zip(primes_chars, matrixsumlist_bits) if bit == 'a')
sub_b = "".join(ch for ch, bit in zip(primes_chars, matrixsumlist_bits) if bit == 'b')
assert len(sub_a) == 48
assert len(sub_b) == 56

print(f"[+] 104 primos de faed extraídos: {primes_104_str[:40]}...")
print(f"[+] Subcadena A (48 chars): {sub_a}")
print(f"[+] Subcadena B (56 chars): {sub_b}")

# 5. Decodificación Base 9 (a=0..i=8)
def base9_to_bytes(s):
    val = 0
    for c in s:
        val = val * 9 + (ord(c) - ord('a'))
    bit_len = val.bit_length()
    byte_len = (bit_len + 7) // 8
    return val.to_bytes(byte_len, 'big'), bit_len

bytes_a_b9, bits_a = base9_to_bytes(sub_a)
bytes_b_b9, bits_b = base9_to_bytes(sub_b)
bytes_tot_b9, bits_tot = base9_to_bytes(primes_104_str)

# 6. Decodificación Base 10 método AGDA/CFOB (a=1..i=9, o=0 -> BigInt -> hex -> bytes)
def agda_cfob_decode(s):
    map_digs = {'o': '0'}
    for i in range(1, 10):
        map_digs[chr(ord('a') + i - 1)] = str(i)
    digits = "".join(map_digs.get(c, '0') for c in s)
    val = int(digits)
    h = hex(val)[2:]
    if len(h) % 2 != 0: h = '0' + h
    return bytes.fromhex(h), h

bytes_a_b10, hex_a_b10 = agda_cfob_decode(sub_a)
bytes_b_b10, hex_b_b10 = agda_cfob_decode(sub_b)
bytes_tot_b10, hex_tot_b10 = agda_cfob_decode(primes_104_str)

candidatos_eval = [
    # Strings canónicos
    ("primes_104_str", primes_104_str),
    ("sub_a_48", sub_a),
    ("sub_b_56", sub_b),
    ("sub_a_plus_b", sub_a + sub_b),
    ("sub_b_plus_a", sub_b + sub_a),
    # Base 9 hex
    ("b9_a_hex", bytes_a_b9.hex()),
    ("b9_b_hex", bytes_b_b9.hex()),
    ("b9_tot_hex", bytes_tot_b9.hex()),
    # Base 10 hex
    ("b10_a_hex", hex_a_b10),
    ("b10_b_hex", hex_b_b10),
    ("b10_tot_hex", hex_tot_b10),
]

# Evaluación elíptica SECP256K1
hits_secp = []
for name, val in candidatos_eval:
    # Como raw bytes si mide 32B
    raw_b = bytes.fromhex(val) if all(c in "0123456789abcdefABCDEF" for c in val) and len(val) % 2 == 0 else val.encode('ascii')
    if len(raw_b) == 32:
        hit, addr = check_secp256k1_privkey(raw_b)
        if hit: hits_secp.append((name, "raw_32", addr))
    # SHA256 de los bytes
    sha_k = hashlib.sha256(raw_b).digest()
    hit_s, addr_s = check_secp256k1_privkey(sha_k)
    if hit_s: hits_secp.append((name, "sha256", addr_s))

# Evaluación AES contra ct_salphaseion y ct_cosmic
hits_aes = []
for name, val in candidatos_eval:
    val_bytes = val.encode('utf-8')
    for cand_input in [val_bytes, hashlib.sha256(val_bytes).hexdigest().encode('ascii')]:
        for md in ["sha256", "md5"]:
            # Sobre ct_salphaseion
            r1 = evaluar_candidato_aes(ct_salph, cand_input, md=md)
            if r1 and (r1.get("secp256k1_match") or r1.get("racha", 0) >= 20):
                hits_aes.append((name, "ct_salphaseion", md, r1))
            # Sobre ct_cosmic
            r2 = evaluar_candidato_aes(ct_cosmic, cand_input, md=md)
            if r2 and (r2.get("secp256k1_match") or r2.get("racha", 0) >= 20):
                hits_aes.append((name, "ct_cosmic", md, r2))

output_data = {
    "paso": "2.1_y_2.2",
    "descripcion": "Bipartición de faed (104 primos) por matrixsumlist y análisis de bases",
    "sub_a_len": len(sub_a),
    "sub_b_len": len(sub_b),
    "bits_base9": {"sub_a": bits_a, "sub_b": bits_b, "total_104": bits_tot},
    "hex_base10": {"sub_a": hex_a_b10, "sub_b": hex_b_b10, "total_104": hex_tot_b10},
    "hits_secp": hits_secp,
    "hits_aes": hits_aes
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_2_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 2 completado.")
print(f"    - Bits Base-9: Sub A = {bits_a} bits (~{bits_a//8} bytes) | Sub B = {bits_b} bits (~{bits_b//8} bytes)")
print(f"    - Hex Base-10: Sub A ({len(hex_a_b10)} hex chars = {len(bytes_a_b10)} B) | Sub B ({len(hex_b_b10)} hex chars = {len(bytes_b_b10)} B)")
print(f"    - Hits SECP: {len(hits_secp)} | Hits AES: {len(hits_aes)}")
