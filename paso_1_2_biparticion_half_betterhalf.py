# -*- coding: utf-8 -*-
"""
Paso 1.2: Bipartición Simétrica de tail_64 (HALF & BETTER HALF)
==============================================================
Entrada:
  tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA" (64 caracteres)
  Mitad 1 (32 chars) = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJ"
  Mitad 2 (32 chars) = "YLZBUWERDNXYDESKUOBXCAMVDJLQTSGA" (contiene "DESK")
Objetivo:
  Verificar si Mitad 1 corresponde a HALF (1GSMG1...) y Mitad 2 a BETTER HALF / LUCY (17ucy1...),
  o viceversa, evaluando sus derivaciones elípticas y contra ct_p32_trailing.txt.
"""

import sys, os, hashlib, json, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import check_secp256k1_privkey, SECP_N, evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_p32 = candados["ct_p32_trailing.txt"]

tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
h1 = tail_64[:32]
h2 = tail_64[32:]
assert len(h1) == 32 and len(h2) == 32

mitades = [("half_1", h1), ("half_2", h2)]

secp_candidates = []
aes_candidates = []

for name, s in mitades:
    # 1. 32 bytes directos ASCII
    secp_candidates.append((f"{name}_ascii_raw", s.encode('ascii')))
    secp_candidates.append((f"{name}_ascii_lower", s.lower().encode('ascii')))
    
    # 2. SHA-256 de la mitad
    secp_candidates.append((f"{name}_sha256", hashlib.sha256(s.encode('ascii')).digest()))
    secp_candidates.append((f"{name}_sha256_lower", hashlib.sha256(s.lower().encode('ascii')).digest()))
    
    # 3. Base 26 a BigInt -> 32 bytes
    val_b26 = 0
    for c in s:
        val_b26 = val_b26 * 26 + (ord(c) - ord('A'))
    secp_candidates.append((f"{name}_b26_bigint", (val_b26 % SECP_N).to_bytes(32, 'big')))
    
    # 4. 32 caracteres interpretados como 32 hex nibbles (16 bytes), rellenados a 32 bytes
    nibbles = [(ord(c) - ord('A')) % 16 for c in s]
    b16 = bytes([(nibbles[2*i] << 4) | nibbles[2*i+1] for i in range(16)])
    # pad al inicio y pad al final
    secp_candidates.append((f"{name}_nibbles16_pad_front", b"\x00"*16 + b16))
    secp_candidates.append((f"{name}_nibbles16_pad_back", b16 + b"\x00"*16))

    # Para AES
    aes_candidates.append((f"{name}_raw", s))
    aes_candidates.append((f"{name}_lower", s.lower()))
    aes_candidates.append((f"{name}_sha256_hex", hashlib.sha256(s.encode('ascii')).hexdigest()))

# Probar candidatos elípticos
hits_secp = []
log_secp = []
for vname, k_bytes in secp_candidates:
    hit, addr = check_secp256k1_privkey(k_bytes)
    in_range = 1 <= int.from_bytes(k_bytes, 'big') < SECP_N
    log_secp.append({"variante": vname, "in_secp_range": in_range, "hit": hit, "matched": addr})
    if hit:
        hits_secp.append((vname, addr))

# Probar candidatos AES contra ct_p32_trailing
hits_aes = []
log_aes = []
for aname, cand_str in aes_candidates:
    for md in ["sha256", "md5"]:
        res = evaluar_candidato_aes(ct_p32, cand_str.encode('utf-8'), md=md)
        if res:
            log_aes.append({"candidato": aname, "md": md, "res": res})
            if res.get("secp256k1_match") or res.get("racha", 0) >= 20:
                hits_aes.append((aname, md, res))

output_data = {
    "paso": "1.2",
    "descripcion": "Bipartición Simétrica de tail_64 (HALF & BETTER HALF)",
    "total_secp_evaluados": len(secp_candidates),
    "hits_secp": hits_secp,
    "total_aes_evaluados": len(aes_candidates) * 2,
    "hits_aes": hits_aes,
    "log_secp": log_secp
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_1_2_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"[+] Paso 1.2 completado.")
print(f"    - Evaluaciones SECP: {len(secp_candidates)} | Hits SECP: {len(hits_secp)}")
print(f"    - Evaluaciones AES:  {len(aes_candidates)*2} | Hits AES:  {len(hits_aes)}")
for item in log_secp:
    print(f"  - {item['variante']}: in_range={item['in_secp_range']}, hit={item['hit']}")
