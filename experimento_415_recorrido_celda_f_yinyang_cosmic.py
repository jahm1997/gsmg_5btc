# experimento_415_recorrido_celda_f_yinyang_cosmic.py
import sys
import os
import json
import hashlib
import base64
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar el tablero 14x14
with open(os.path.join(BASE_DIR, "tablero_genesis_14x14.json"), "r") as f:
    grid = json.load(f)

# Cargar ct_cosmic.txt
with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    raw = f.read().strip()

blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]
print(f"ct_cosmic: Salt={salt.hex()}, CT={len(ct)} bytes")

# Ubicacion de la celda F:
r_F, c_F = 7, 4
print(f"Celda focal F en el tablero: fila {r_F}, col {c_F} (caracter: {grid[r_F][c_F]})")

# Texto de P_98:
txt = "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"

# Movimientos:
moves = {'R': (0, 1), 'L': (0, -1), 'U': (-1, 0), 'D': (1, 0)}

# Probemos dos sentidos de navegacion:
# 1. Partiendo desde la celda F (7, 4)
# 2. Partiendo desde una posicion inicial tal que termine exactamente en la celda F (7, 4)
# 3. Partiendo desde las 4 esquinas: (0,0), (0,13), (13,0), (13,13) y el centro (6,6), (7,7)

start_positions = [
    ("F_cell", r_F, c_F),
    ("TopLeft", 0, 0),
    ("Center", 6, 6),
    ("Center7", 7, 7),
    ("Yellow1", 0, 13),
    ("Blue1", 0, 5)
]

# Calcular posicion inversa para terminar en F:
dr_total = sum(moves[c][0] for c in txt if c in moves)
dc_total = sum(moves[c][1] for c in txt if c in moves)
print(f"Desplazamiento neto total del camino: dRow={dr_total}, dCol={dc_total}")
start_to_end_at_F = ((r_F - dr_total) % 14, (c_F - dc_total) % 14)
print(f"Punto de inicio necesario para TERMINAR en F (7, 4): {start_to_end_at_F}")
start_positions.append(("EndAtF", start_to_end_at_F[0], start_to_end_at_F[1]))

extracted_yinyang_cands = set()

# Para cada punto de inicio, simulemos la maquina de lectura:
for name, r_start, c_start in start_positions:
    r, c = r_start, c_start
    visited_cells = []
    read_on_O = []
    
    for ch in txt:
        if ch in moves:
            dr, dc = moves[ch]
            r = (r + dr) % 14
            c = (c + dc) % 14
            visited_cells.append(grid[r][c])
        elif ch == 'O':
            # 'O' representa lectura de la celda actual
            read_on_O.append(grid[r][c])
            
    seq_all = "".join(visited_cells)
    seq_O = "".join(read_on_O)
    
    # Coordenadas finales
    final_coord_name = f"{r},{c}"
    coord_ajedrez = f"{chr(ord('a')+c)}{14-r}"
    
    extracted_yinyang_cands.add(final_coord_name)
    extracted_yinyang_cands.add(coord_ajedrez)
    extracted_yinyang_cands.add(seq_O)
    extracted_yinyang_cands.add(seq_all)
    # Contar blancas y negras en el camino
    k_cnt = seq_all.count('K')
    w_cnt = seq_all.count('W')
    extracted_yinyang_cands.add(f"{k_cnt}{w_cnt}")
    extracted_yinyang_cands.add(f"{k_cnt}/{w_cnt}")
    extracted_yinyang_cands.add(f"{k_cnt}_{w_cnt}")
    
    # Ademas, las palabras de ajedrez sobre la celda F:
    extracted_yinyang_cands.add("e7")
    extracted_yinyang_cands.add("e8")
    extracted_yinyang_cands.add("F")
    extracted_yinyang_cands.add("7,4")
    extracted_yinyang_cands.add("74")
    extracted_yinyang_cands.add("102") # indice 7*14+4

print(f"\nCandidatos dinamicos de yinyang derivados ({len(extracted_yinyang_cands)}):")
for cand in list(extracted_yinyang_cands)[:20]:
    print(f"  {cand}")

# Ahora acoplemos estos candidatos de yinyang a la Receta Cosmica:
# yellowblueprimes = "1113"
# matrixsumlist = "6108766549978798108108736759668"
# lastwordsbeforearchichoice = "ciaobellao" (y variantes de architect)

ing1_list = ["1113", "11 13", "143"]
ing2_list = ["6108766549978798108108736759668"]
ing3_list = [
    "ciaobellao",
    "worth hundred fourty of the investment",
    "the problem is choice",
    "choice",
    "One for one, four for one"
]

def evp_key_iv(password_bytes, salt_bytes, kdf_name):
    dg = hashlib.md5 if kdf_name == "md5" else hashlib.sha256
    d = b""
    d_i = b""
    while len(d) < 48:
        h = dg()
        if d_i:
            h.update(d_i)
        h.update(password_bytes)
        h.update(salt_bytes)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

tested = 0
hits = []

for i1 in ing1_list:
    for i2 in ing2_list:
        for i3 in ing3_list:
            for yy in extracted_yinyang_cands:
                for sep in ["", " "]:
                    pw_str = f"{i1}{sep}{i2}{sep}{i3}{sep}{yy}"
                    
                    pw_variants = [
                        pw_str.encode('utf-8', errors='ignore'),
                        hashlib.sha256(pw_str.encode()).hexdigest().encode('ascii')
                    ]
                    
                    for b_cand in pw_variants:
                        for kdf in ["sha256", "md5"]:
                            tested += 1
                            k, iv = evp_key_iv(b_cand, salt, kdf)
                            cipher = AES.new(k, AES.MODE_CBC, iv)
                            pt = cipher.decrypt(ct)
                            pad = pt[-1]
                            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                                pt_un = pt[:-pad]
                                printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
                                ratio = printable / len(pt_un)
                                print(f"[PAD!] KDF={kdf} Ratio={ratio:.2f} Len={len(pt_un)} PW={b_cand[:40]}")
                                if ratio > 0.60:
                                    print(f"*** ¡¡¡APERTURA EXITOSA DE CT_COSMIC!!! ***")
                                    print(f"Password: {b_cand}")
                                    print(f"Plaintext: {pt_un[:300]}")
                                    hits.append((b_cand, kdf, pt_un))
                                    sys.exit(0)

print(f"\nEvaluacion completada. Probadas {tested} combinaciones. Hits legibles: {len(hits)}")

