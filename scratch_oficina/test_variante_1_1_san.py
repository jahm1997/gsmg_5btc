# -*- coding: utf-8 -*-
"""
Variante 1.1 — Notación Algebraica de Movimientos (SAN) sobre Tablero de Ancho 14
Evalúa jugadas individuales y secuencias de jugadas entre King, Queen, Knight y Pawn.
"""
import sys, os, hashlib, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# Columnas en tablero de 14: a..n
# Columnas asociadas:
# King (fubcd): b, c, d, f
# Queen (oracle): a, c, e
# Knight (thingky): g, h, i, k
# Pawn (mvps): m
COLS_KING = ['b', 'c', 'd', 'f']
COLS_QUEEN = ['a', 'c', 'e']
COLS_KNIGHT = ['g', 'h', 'i', 'k']
COLS_PAWN = ['m']

# Filas: 1 y 2 (Sad Board 2x14)
ROWS = ['1', '2']

candidatos_san = set()

# 1. Movimientos simples (ej. Kb1, Qd2, Ng1, Pm2)
for col in COLS_KING:
    for row in ROWS:
        candidatos_san.add(f"K{col}{row}")
        candidatos_san.add(f"k{col}{row}")
for col in COLS_QUEEN:
    for row in ROWS:
        candidatos_san.add(f"Q{col}{row}")
        candidatos_san.add(f"q{col}{row}")
for col in COLS_KNIGHT:
    for row in ROWS:
        candidatos_san.add(f"N{col}{row}")
        candidatos_san.add(f"n{col}{row}")

# 2. Movimientos compuestos (de casilla origen a casilla destino, ej. Kb1-c2, Qd1xe2)
for k_c in COLS_KING:
    for q_c in COLS_QUEEN:
        for r1 in ROWS:
            for r2 in ROWS:
                # Movimiento de Rey a casilla de Dama
                candidatos_san.add(f"K{k_c}{r1}-{q_c}{r2}")
                candidatos_san.add(f"K{k_c}{r1}x{q_c}{r2}")
                # Movimiento de Dama a casilla de Rey
                candidatos_san.add(f"Q{q_c}{r1}-{k_c}{r2}")
                candidatos_san.add(f"Q{q_c}{r1}x{k_c}{r2}")
                # Secuencia de 2 jugadas: 1. K... Q...
                candidatos_san.add(f"1. K{k_c}{r1} Q{q_c}{r2}")
                candidatos_san.add(f"1.K{k_c}{r1} 1...Q{q_c}{r2}")
                candidatos_san.add(f"K{k_c}{r1} Q{q_c}{r2}")
                candidatos_san.add(f"K{k_c}{r1}{q_c}{r2}")

# 3. Subpromociones ("Raising the stakes without extra chances of winning"):
# En ajedrez, coronar a caballo (N) en lugar de dama (Q) es una subpromoción
for c in COLS_PAWN:
    candidatos_san.add(f"{c}2=N")
    candidatos_san.add(f"{c}2=N+")
    candidatos_san.add(f"{c}2=N#")
    candidatos_san.add(f"{c}2=Q")
    candidatos_san.add(f"{c}2=Q+")
    candidatos_san.add(f"{c}1=N")
    candidatos_san.add(f"{c}1=Q")

# 4. Jaques y mates entre Rey y Dama
for k_c in COLS_KING:
    for q_c in COLS_QUEEN:
        for r in ROWS:
            candidatos_san.add(f"Q{q_c}{r}+")
            candidatos_san.add(f"Q{q_c}{r}#")

print(f"[+] Total candidatos SAN generados: {len(candidatos_san)}")

total_evals = 0
hits = []

for cand_str in sorted(candidatos_san):
    # Formas de clave: literal, sha256_hex, digest binario 32B
    variants = [
        cand_str.encode("utf-8"),
        hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("ascii"),
        hashlib.sha256(cand_str.encode("utf-8")).digest(),
    ]
    for cand_bytes in variants:
        for cname, ct in candados.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand_bytes, md=md)
                if res and (res.get("racha", 0) >= 20 or res.get("tipo") == "SECP256K1_HIT" or res.get("pkcs7_valido", False)):
                    hits.append((cname, cand_str, md, res))

print(f"Total evaluaciones ejecutadas: {total_evals}")
print(f"Hits encontrados: {len(hits)}")
if hits:
    for h in hits:
        print("  [HIT DETECTADO]:", h)
else:
    print("[*] Variante 1.1 evaluada al 100%: 0 hits en notaciones SAN directas.")
