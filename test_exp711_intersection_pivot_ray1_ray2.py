#!/usr/bin/env python3
"""
Experimento 711 — Intersección Geométrica Exacta Rayo 1 x Rayo 2 (Celda Pivote Maestra):
Ecuaciones de las rectas:
- Rayo 1 (Azul -> Amarillo): c + 3r = 13 (pendiente -1/3)
  Puntos: (4, 1), (3, 4), (2, 7), (1, 10), (0, 13)
- Rayo 2 (Amarillo -> Azul): c - r = 5 (pendiente +1/1, diagonal de alfil)
  Puntos: (4, 9), (5, 10), (6, 11), (7, 12), (8, 13)

Resolución del sistema lineal 2x2:
  c = 13 - 3r
  c = r + 5
  => 13 - 3r = r + 5 => 4r = 8 => r = 2
  => c = 7
  PUNTO DE INTERSECCIÓN EXACTO: (2, 7)

Propiedades de (2, 7):
1. Es una coordenada entera exacta dentro del tablero 14x14.
2. Es precisamente la celda central del Rayo 1 (Azul).
3. Es una de las 15 celdas azules canónicas del Génesis.
4. Celda simétrica transpuesta en el triángulo inferior (dbbi): (7, 2).
5. Intersección con la gran diagonal FUBCDORA.LETHI.

Evaluación:
- Extracción de caracteres en (2, 7) en M91, y en (7, 2) en dbbi.
- Operación Beaufort / Vigenère entre (2, 7) y (7, 2).
- Cruce con los oráculos AES (salph_inner, p32_trailing, cosmic) y SECP256K1 (1GSMG1..., 17ucy1...).
- Controles positivos: Fase 2 (causality) y Fase 3.2 (jacquefresco).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
ct_cosmic = (BASE_DIR / "ct_cosmic.txt").read_bytes()

# Reconstruir Matriz 14x14
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG = "FUBCDORA.LETHI"

grid = [['' for _ in range(14)] for _ in range(14)]
for i in range(14): grid[i][i] = DIAG[i]
ku = 0
for r in range(14):
    for c in range(r + 1, 14):
        grid[r][c] = M91[ku]; ku += 1
kl = 0
for r in range(14):
    for c in range(r):
        grid[r][c] = DBBI[kl]; kl += 1

# Celda Pivote de Intersección: (2, 7)
p_char = grid[2][7]
# Celda simétrica transpuesta: (7, 2)
p_sym_char = grid[7][2]
# Diagonal en fila 2: (2, 2)
diag_r2 = grid[2][2]
# Diagonal en fila 7: (7, 7)
diag_r7 = grid[7][7]

print(f"[+] Celda Pivote (2, 7) en M91: '{p_char}' (ASCII: {ord(p_char)})")
print(f"[+] Celda Simétrica (7, 2) en dbbi: '{p_sym_char}' (ASCII: {ord(p_sym_char)})")
print(f"[+] Anclas Diagonales: (2, 2) = '{diag_r2}' | (7, 7) = '{diag_r7}'")

# Operaciones entre (2, 7) y (7, 2)
# Beaufort: (p_char - p_sym_char) mod 26
diff_char = chr(ord('A') + ((ord(p_char) - ord('A')) - (ord(p_sym_char) - ord('a'))) % 26)
sum_char = chr(ord('A') + ((ord(p_char) - ord('A')) + (ord(p_sym_char) - ord('a'))) % 26)
print(f"[+] Resta Beaufort (2,7) - (7,2): '{diff_char}'")
print(f"[+] Suma Vigenère (2,7) + (7,2): '{sum_char}'")

# Cruces rectangulares entre (2, 2), (2, 7), (7, 2), (7, 7)
rect_chars = f"{diag_r2}{p_char}{p_sym_char}{diag_r7}"
print(f"[+] Rectángulo Maestro (2,2)-(2,7)-(7,2)-(7,7): '{rect_chars}'")

candidates = [
    f"{p_char}{p_sym_char}",
    f"{p_sym_char}{p_char}",
    rect_chars,
    rect_chars.lower(),
    f"PIVOT_{p_char}_{p_sym_char}",
    f"{diff_char}{sum_char}",
    f"{rect_chars}LEDSF",
    f"LEDSF{rect_chars}",
    f"{rect_chars}hKPKA",
    f"hKPKA{rect_chars}",
    # Cruces con receta cósmica
    f"{rect_chars}.matrixsumlist.lastwordsbeforearchichoice.yinyang",
]

aes_ops = 0
secp_ops = 0

def test_cand(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_salph, "salphaseion"), (ct_trail, "p32_trailing"), (ct_cosmic, "cosmic")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

print("\n" + "="*70)
print("EVALUACIÓN CRIPTOGRÁFICA DE LA INTERSECCIÓN MAESTRA (2, 7)")
print("="*70)

for c in candidates:
    test_cand(c, f"pivot_{c}")
    test_cand(hashlib.sha256(c.encode()).hexdigest(), f"sha_pivot_{c}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución de Exp 711 finalizada exitosamente.")
