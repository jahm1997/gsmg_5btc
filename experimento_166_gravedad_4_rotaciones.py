#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 166: Gravedad en las 4 Rotaciones / Direcciones Cardinales (0°, 90°, 180°, 270°).
Calcula la caída de las celdas amarillas (9 celdas) y azules (15 celdas) en las 4 direcciones:
- Hacia ABAJO  (0° / normal)
- Hacia la DERECHA (90° CW)
- Hacia ARRIBA (180° / invertido)
- Hacia la IZQUIERDA (270° CW)

Tanto chocando con celdas negras (1) como con blancas (0).
Prueba todas las secuencias numéricas y sus combinaciones contra los 4 oráculos AES.
"""
import base64
import hashlib
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

# Matriz 14x14
grid = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
]

yellow_coords = sorted([(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)])
blue_coords = sorted([(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(8,13),(9,2),(11,8),(12,1),(13,2),(13,10)])

directions = [
    ("ABAJO", 1, 0),      # 0° (Down)
    ("DERECHA", 0, 1),    # 90° CW (Right)
    ("ARRIBA", -1, 0),    # 180° (Up)
    ("IZQUIERDA", 0, -1)  # 270° CW (Left)
]

def simulate_gravity(coords, dr, dc, target_val=1):
    distances = []
    landings = []
    for r, c in coords:
        cur_r, cur_c = r + dr, c + dc
        dist = 0
        hit = False
        while 0 <= cur_r < 14 and 0 <= cur_c < 14:
            dist += 1
            if grid[cur_r][cur_c] == target_val:
                hit = True
                landings.append((cur_r, cur_c))
                break
            cur_r += dr
            cur_c += dc
        if hit:
            distances.append(dist)
        else:
            distances.append(0) # o 99 si no choca
            landings.append((-1, -1))
    return distances, landings

gravity_results = {}

print("=== SIMULACIÓN DE GRAVEDAD EN LOS 4 GIROS ===")
for dname, dr, dc in directions:
    # 1. Amarillos chocando con Negros (1)
    y_dists, y_lands = simulate_gravity(yellow_coords, dr, dc, target_val=1)
    s_y = "".join(str(d) for d in y_dists)
    gravity_results[f"yellow_{dname}_black"] = s_y
    print(f"Amarillos hacia {dname:9s} (chocando con Negro 1): distancias = {y_dists} -> '{s_y}'")

    # 2. Amarillos chocando con Blancos (0)
    y_dists_w, _ = simulate_gravity(yellow_coords, dr, dc, target_val=0)
    s_yw = "".join(str(d) for d in y_dists_w)
    gravity_results[f"yellow_{dname}_white"] = s_yw
    print(f"Amarillos hacia {dname:9s} (chocando con Blanco 0): distancias = {y_dists_w} -> '{s_yw}'")

    # 3. Azules chocando con Negros (1)
    b_dists, _ = simulate_gravity(blue_coords, dr, dc, target_val=1)
    s_b = "".join(str(d) for d in b_dists)
    gravity_results[f"blue_{dname}_black"] = s_b
    print(f"Azules hacia    {dname:9s} (chocando con Negro 1): distancias = {b_dists} -> '{s_b}'")

print("\n=== CONSTRUCCIÓN DE CANDIDATOS CRIPTOGRÁFICOS ===")
cands = set()

# Cadenas directas y reversas de cada dirección
for k, seq in gravity_results.items():
    cands.add(seq)
    cands.add(seq[::-1])

# Las 4 direcciones concatenadas de Amarillos (0° -> 90° -> 180° -> 270°)
four_rot_yellow = "".join([
    gravity_results["yellow_ABAJO_black"],
    gravity_results["yellow_DERECHA_black"],
    gravity_results["yellow_ARRIBA_black"],
    gravity_results["yellow_IZQUIERDA_black"]
])
print(f"Secuencia 4 giros completa de Amarillos: '{four_rot_yellow}' (longitud {len(four_rot_yellow)})")
cands.add(four_rot_yellow)
cands.add(four_rot_yellow[::-1])

# Cruce de Amarillos y Azules en las 4 rotaciones
four_rot_blue = "".join([
    gravity_results["blue_ABAJO_black"],
    gravity_results["blue_DERECHA_black"],
    gravity_results["blue_ARRIBA_black"],
    gravity_results["blue_IZQUIERDA_black"]
])
cands.add(four_rot_blue)
cands.add(four_rot_yellow + four_rot_blue)
cands.add(four_rot_blue + four_rot_yellow)

# Cruce con Receta Cósmica H8 como yinyang
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for seq in [four_rot_yellow, gravity_results["yellow_ABAJO_black"], gravity_results["yellow_DERECHA_black"],
            gravity_results["yellow_ARRIBA_black"], gravity_results["yellow_IZQUIERDA_black"]]:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{seq}")
        cands.add(f"{seq}{sep}{yellowblue}{sep}{matrix}{sep}{archichoice}")

print(f"\n[*] Evaluando {len(cands)} candidatos de gravedad en las 4 rotaciones...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Gravity4Rot: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 166. Probados: {len(cands)}. Hits reales: {hits}")

