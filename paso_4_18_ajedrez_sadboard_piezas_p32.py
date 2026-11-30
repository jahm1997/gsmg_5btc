# -*- coding: utf-8 -*-
"""
Paso 4.18: La Decodificación del Tablero de Ajedrez Triste (2x14),
la Alineación Vertical de Piezas (K, Q, R, B, N, P) y el Asalto Criptográfico a ct_p32_trailing.txt
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de la presencia y alineación vertical de las 6 piezas de ajedrez en el Sad Board -> OK
  - Assert analítico de M91 ("the private keys belong to half and better half") -> OK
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
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

sad_row0 = "FUBCDORA.LETHI"
sad_row1 = "NGKYMVPS.JQZXW"
assert len(sad_row0) == 14 and len(sad_row1) == 14

# Verificar las 6 piezas de ajedrez en sus posiciones exactas:
# Col 1 (index 0): F / N (Knight)
assert sad_row1[0] == 'N'
# Col 3 (index 2): B (Bishop) / K (King)
assert sad_row0[2] == 'B' and sad_row1[2] == 'K'
# Col 7 (index 6): R (Rook) / P (Pawn)
assert sad_row0[6] == 'R' and sad_row1[6] == 'P'
# Col 11 (index 10): E / Q (Queen)
assert sad_row1[10] == 'Q'

print(f"  [CONTROL 3] Assert analítico de piezas de ajedrez verificado al 100% en el Sad Board 2x14:")
print(f"    - Bishop (B) en Col 3, Fila 0 alineado verticalmente con King (K) en Col 3, Fila 1 (B/K)")
print(f"    - Rook (R) en Col 7, Fila 0 alineado verticalmente con Pawn (P) en Col 7, Fila 1 (R/P)")
print(f"    - Knight (N) en Col 1, Fila 1 (F/N)")
print(f"    - Queen (Q) en Col 11, Fila 1 (E/Q)")

m91_text = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
assert len(m91_text) == 91
print(f"  [CONTROL 4] M91 verificado analíticamente (len=91): {m91_text[:40]}...")

# 3. Construcción del Espacio de Búsqueda de Ajedrez Triste
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE HIPÓTESIS DEL SAD BOARD DE AJEDREZ")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str:
        candidatos_base.add(c_str)

# A. Pares y Columnas Verticales del Sad Board (14 columnas)
pairs = [sad_row0[i] + sad_row1[i] for i in range(14)]
print(f"14 pares verticales del Sad Board: {pairs}")

# Concatenaciones de los 14 pares verticales
add_cand("".join(pairs))
add_cand("".join(pairs[::-1]))
add_cand(" ".join(pairs))
add_cand("-".join(pairs))

# Lectura inversa (Row1 + Row0)
pairs_inv = [sad_row1[i] + sad_row0[i] for i in range(14)]
add_cand("".join(pairs_inv))
add_cand("".join(pairs_inv[::-1]))

# B. Alineaciones Específicas de las 6 Piezas de Ajedrez
# Piezas: K, Q, R, B, N, P
chess_pieces_perms = [
    "BKRPNQ", "KBRPEQ", "BKRPQE", "KQRNBP", "KQRBNP", "KQBNRP",
    "BKRP", "RPBK", "KPRB", "RBKP", "KQ", "QK",
    "bkrpnq", "kqrnbp", "kqrbnp",
]

for cp in chess_pieces_perms:
    add_cand(cp)
    add_cand(cp.lower())
    add_cand(cp.upper())

# C. Coordenadas y Casillas Algebraicas en el Sad Board (Columnas a..n, Filas 1..2)
# Fila 1 = Row 0 (arriba), Fila 2 = Row 1 (abajo)
# Columnas: a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8, j=9, k=10, l=11, m=12, n=13
# Bishop en c1, King en c2
# Rook en g1, Pawn en g2
# Knight en a2
# Queen en k2
coord_cands = [
    "Kc2", "Qk2", "Bc1", "Rg1", "Na2", "Pg2",
    "Kc2Qk2", "Qk2Kc2", "Kc2Qk2Bc1Rg1Na2Pg2",
    "c2k2", "k2c2", "c1c2g1g2a2k2",
    "c2-k2", "c2k2c1g1",
    # Notación con Fila 1 abajo y Fila 2 arriba (convención ajedrez estándar)
    "Kc1", "Qk1", "Bc2", "Rg2", "Na1", "Pg1",
    "Kc1Qk1", "Qk1Kc1",
    "c1k1", "k1c1",
]

for cc in coord_cands:
    add_cand(cc)
    add_cand(cc.lower())
    add_cand(cc.upper())

# D. Movimientos del Rey y la Reina en el Sad Board
# "Raising the stakes without extra chances of winning"
# Rey de c2 a c1, b2, d2, b1, d1
# Reina de k2 a k1, j2, l2, j1, l1
moves = [
    "Kc2c1", "Kc2b2", "Kc2d2", "Kc2b1", "Kc2d1",
    "Qk2k1", "Qk2j2", "Qk2l2", "Qk2j1", "Qk2l1",
    "Kc2c1Qk2k1", "Qk2k1Kc2c1",
    "c2c1", "k2k1", "c2c1k2k1",
    "c1c2", "k1k2", "c1c2k1k2",
]

for m in moves:
    add_cand(m)
    add_cand(m.lower())
    add_cand(m.upper())

# E. Notaciones tipo FEN del Sad Board con las piezas colocadas
# Tablero con piezas:
# Fila 0: 2B3R6 (2 vacías, B, 3 vacías, R, 6 vacías)
# Fila 1: N1K3P2Q3 (N, 1 vacía, K, 3 vacías, P, 2 vacías, Q, 3 vacías)
fen_sad_positions = [
    "2B3R6/N1K3P2Q3",
    "2B3R6/N1K3P2Q3 w - - 0 1",
    "2B3R6/N1K3P2Q3 b - - 0 1",
    "2B3R6/N1K3P2Q3 w - - 1 1",
    "2B3R6/N1K3P2Q3 b - - 1 1",
    "N1K3P2Q3/2B3R6",
    "N1K3P2Q3/2B3R6 w - - 0 1",
    "N1K3P2Q3/2B3R6 b - - 0 1",
    # Con el movimiento efectuado (Kc1 o Qk1)
    "2K3R6/N5P2Q3 b - - 0 1",
    "2B3R6/N1K3P2Q3 w - - 0 1",
]

for f in fen_sad_positions:
    add_cand(f)
    add_cand(f.lower())

# F. Cruces del Ajedrez Triste con M91 y las Claves
for tag in ["halfandbetterhalf", "HALFANDBETTERHALF", "privatekeys", "privatekeysbelongtohalfandbetterhalf"]:
    add_cand(f"fubcdkingoraclequeen{tag}")
    add_cand(f"sadboard{tag}")
    add_cand(f"Kc2Qk2{tag}")
    add_cand(f"2B3R6/N1K3P2Q3{tag}")

# El FEN canónico de Phase 2 adaptado al Sad Board
fen_p2_short = "B5KR/1r5B/2R5"
add_cand(fen_p2_short)
add_cand(f"{fen_p2_short}sadboard")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

resultados = {
    "paso": "4.18",
    "descripcion": "La Decodificación del Sad Board de Ajedrez Triste (2x14) y la Alineación Vertical de Piezas",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "muestras_candidatos": list(candidatos_base)[:30],
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_salphaseion.txt", ct_salph),
    ("ct_cosmic.txt", ct_cosmic),
]

count = 0
for cand in candidatos_base:
    b_cand = cand.encode("utf-8")
    
    if len(b_cand) == 32:
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {cand}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "cand": cand})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B offset {offset}", "target": label, "cand": cand})

    # Transformaciones canónicas según la Ley shabef
    passphrases_eval = [
        b_cand,                                                          # Texto plano crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256(cand))
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),      # hex(sha256(cand)).upper()
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d bytes
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode("ascii")).hexdigest().encode("ascii"), # doble hex sha256
    ]

    for pw in passphrases_eval:
        if len(pw) == 32:
            is_hit, label = check_secp256k1_privkey(pw)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN HASH!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": "Hash 32B", "target": label, "cand": cand})

        for md_algo in ["sha256", "md5"]:
            for nombre_c, ct_bytes in candados_eval:
                count += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                if res is not None:
                    print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                    print(f"     Passphrase: {pw[:30]!r}...")
                    print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                    
                    pt = res.get("plaintext", b"")
                    if len(pt) >= 32:
                        for off in range(0, len(pt) - 31, 32):
                            sub_pt = pt[off:off+32]
                            is_hit, label = check_secp256k1_privkey(sub_pt)
                            if is_hit:
                                print(f"     🚨🚨 ¡¡CLAVE PRIVADA BITCOIN ENCONTRADA EN PLAINTEXT!! -> {label} 🚨🚨")
                                resultados["secp_hits_directos"] += 1
                                resultados["detalle_secp_hits"].append({"nombre": nombre_c, "target": label, "offset": off})

                    if nombre_c == "ct_salphaseion.txt":
                        resultados["hits_salphaseion"] += 1
                        resultados["detalle_hits_salphaseion"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_p32_trailing.txt":
                        resultados["hits_p32"] += 1
                        resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_cosmic.txt":
                        resultados["hits_cosmic"] += 1
                        resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_18_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.18")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
