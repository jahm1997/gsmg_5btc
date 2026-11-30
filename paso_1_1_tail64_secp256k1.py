# -*- coding: utf-8 -*-
"""
Paso 1.1: Evaluación de Mapeo Hexadecimal y Base-16 de tail_64 a Claves Secp256k1
================================================================================
Entrada:
  tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA" (64 caracteres)
Objetivo:
  Verificar si cualquier mapeo canónico (Base-26, Base-16, mod 16, pares de nibbles, etc.)
  deriva en la clave privada secp256k1 de HALF (1GSMG1...) o LUCY (17ucy1...).
"""

import sys, os, hashlib, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import check_secp256k1_privkey, SECP_N, HASH160_HALF, HASH160_LUCY

tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
assert len(tail_64) == 64, "tail_64 debe tener exactamente 64 caracteres"

candidates = []

# Variante 1: Nibbles mod 16 (Big-Endian y Little-Endian de pares)
# 64 caracteres -> 64 nibbles -> 32 bytes
nibbles_0 = [(ord(c) - ord('A')) % 16 for c in tail_64]
bytes_nibbles_be = bytes([(nibbles_0[2*i] << 4) | nibbles_0[2*i+1] for i in range(32)])
bytes_nibbles_le = bytes([(nibbles_0[2*i+1] << 4) | nibbles_0[2*i] for i in range(32)])
candidates.append(("nibbles_mod16_be", bytes_nibbles_be))
candidates.append(("nibbles_mod16_le", bytes_nibbles_le))

# Variante 1b: Reverse de tail_64 en nibbles mod 16
tail_64_rev = tail_64[::-1]
nibbles_rev = [(ord(c) - ord('A')) % 16 for c in tail_64_rev]
bytes_rev_be = bytes([(nibbles_rev[2*i] << 4) | nibbles_rev[2*i+1] for i in range(32)])
bytes_rev_le = bytes([(nibbles_rev[2*i+1] << 4) | nibbles_rev[2*i] for i in range(32)])
candidates.append(("nibbles_mod16_rev_be", bytes_rev_be))
candidates.append(("nibbles_mod16_rev_le", bytes_rev_le))

# Variante 2: Mapeo directo 1..16 (A=1 ... P=16 mod 16)
nibbles_1 = [((ord(c) - ord('A') + 1) % 16) for c in tail_64]
bytes_n1_be = bytes([(nibbles_1[2*i] << 4) | nibbles_1[2*i+1] for i in range(32)])
bytes_n1_le = bytes([(nibbles_1[2*i+1] << 4) | nibbles_1[2*i] for i in range(32)])
candidates.append(("nibbles_1_16_be", bytes_n1_be))
candidates.append(("nibbles_1_16_le", bytes_n1_le))

# Variante 3: Conversión Base 26 a Entero BigInt -> 32 bytes
# Caso A: A=0 .. Z=25
val_base26_0 = 0
for c in tail_64:
    val_base26_0 = val_base26_0 * 26 + (ord(c) - ord('A'))
try:
    candidates.append(("base26_0_bigint", (val_base26_0 % SECP_N).to_bytes(32, 'big')))
except:
    pass

# Caso B: A=1 .. Z=26
val_base26_1 = 0
for c in tail_64:
    val_base26_1 = val_base26_1 * 26 + (ord(c) - ord('A') + 1)
try:
    candidates.append(("base26_1_bigint", (val_base26_1 % SECP_N).to_bytes(32, 'big')))
except:
    pass

# Caso C: Base 26 invertida
val_base26_rev = 0
for c in tail_64[::-1]:
    val_base26_rev = val_base26_rev * 26 + (ord(c) - ord('A'))
try:
    candidates.append(("base26_rev_bigint", (val_base26_rev % SECP_N).to_bytes(32, 'big')))
except:
    pass

# Variante 4: Tratamiento como string hex directo sustituyendo letras fuera de A-F
# ej: mod 16 en caracteres hex '0'-'9', 'a'-'f'
hex_str_mod16 = "".join([hex((ord(c) - ord('A')) % 16)[2:] for c in tail_64])
bytes_hex_mod16 = bytes.fromhex(hex_str_mod16)
candidates.append(("hex_str_mod16", bytes_hex_mod16))

# Variante 5: SHA-256 de tail_64 (como string ASCII y en minúsculas)
candidates.append(("sha256_ascii_upper", hashlib.sha256(tail_64.encode('ascii')).digest()))
candidates.append(("sha256_ascii_lower", hashlib.sha256(tail_64.lower().encode('ascii')).digest()))
candidates.append(("sha256_ascii_rev", hashlib.sha256(tail_64[::-1].encode('ascii')).digest()))

# Variante 6: SHA-256 de la salchicha completa (YOUWON + tail_64)
youwon_tail = "YOUWON" + tail_64
candidates.append(("sha256_youwon_tail", hashlib.sha256(youwon_tail.encode('ascii')).digest()))
candidates.append(("sha256_youwon_tail_lower", hashlib.sha256(youwon_tail.lower().encode('ascii')).digest()))

# Variante 7: SHA-256 de la resta modular completa de 91 chars
diff_91 = "VOZIJBDTIQBRGVEOMZNBCYOUWON" + tail_64
candidates.append(("sha256_diff91_upper", hashlib.sha256(diff_91.encode('ascii')).digest()))
candidates.append(("sha256_diff91_lower", hashlib.sha256(diff_91.lower().encode('ascii')).digest()))

# Evaluación estricta de todos los candidatos
hits = []
results_log = []

for name, k_bytes in candidates:
    hit, addr_name = check_secp256k1_privkey(k_bytes)
    scalar_int = int.from_bytes(k_bytes, 'big')
    in_range = 1 <= scalar_int < SECP_N
    results_log.append({
        "variante": name,
        "k_hex": k_bytes.hex(),
        "in_secp_range": in_range,
        "hit": hit,
        "address_matched": addr_name
    })
    if hit:
        hits.append((name, addr_name, k_bytes.hex()))

output_data = {
    "paso": "1.1",
    "descripcion": "Mapeo Hexadecimal y Base-16 de tail_64 a Claves Secp256k1",
    "total_candidatos_probados": len(candidates),
    "hits_encontrados": len(hits),
    "hits_detalle": hits,
    "evaluaciones": results_log
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_1_1_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 1.1 completado. Total candidatos probados: {len(candidates)}")
print(f"[+] Hits elípticos encontrados: {len(hits)}")
for item in results_log:
    print(f"  - {item['variante']}: in_range={item['in_secp_range']}, hit={item['hit']}")
