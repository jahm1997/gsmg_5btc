# -*- coding: utf-8 -*-
"""
Variante 1.2 — Notaciones FEN de Posición sobre Tablero de Ancho 14 (Sad Board 2x14 y 14x14)
Construye posiciones FEN que integran las 6 piezas (K, Q, R, B, N, P) en las columnas
de números primos {2, 3, 5, 7, 11, 13} (y sus complementarias), evaluando:
1. Sad Board 2x14 con las 2 filas del tablero VIC
2. FENs con y sin banderas de turno ('w - - 0 1', 'b - - 0 1')
3. Mayúsculas (Blancas), minúsculas (Negras) y combinaciones de bando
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

def comprimir_fila_fen(celdas_14):
    """Convierte una lista de 14 caracteres (vacío = '.') en notación FEN."""
    res = []
    empty = 0
    for c in celdas_14:
        if c == '.' or c == ' ':
            empty += 1
        else:
            if empty > 0:
                res.append(str(empty))
                empty = 0
            res.append(c)
    if empty > 0:
        res.append(str(empty))
    return "".join(res)

# Columnas primas (0-indexed de 0..13):
# 2 -> col 1
# 3 -> col 2
# 5 -> col 4
# 7 -> col 6
# 11 -> col 10
# 13 -> col 12
PRIMES_0IDX = [1, 2, 4, 6, 10, 12]

# Mapeos de piezas sobre las 6 columnas primas:
# 1. K=col 1 (B=2), B=col 2 (C=3), Q=col 4 (E=5), R=col 6 (G=7), N=col 10 (K=11), P=col 12 (M=13)
# 2. Inverso
# 3. K y Q en las primas de FUBCD y ORACLE, piezas menores en las restantes
mapeos = [
    {1: 'K', 2: 'B', 4: 'Q', 6: 'R', 10: 'N', 12: 'P'},
    {1: 'k', 2: 'b', 4: 'q', 6: 'r', 10: 'n', 12: 'p'},
    {1: 'K', 2: 'b', 4: 'Q', 6: 'r', 10: 'N', 12: 'p'}, # Bicolor
    {1: 'k', 2: 'B', 4: 'q', 6: 'R', 10: 'n', 12: 'P'},
    
    # Asignación por texto: King en FUBCD (col 1 o 2), Queen en ORACLE (col 2 o 4), etc.
    {1: 'K', 4: 'Q', 6: 'N', 12: 'P'},
    {1: 'k', 4: 'q', 6: 'n', 12: 'p'},
    {2: 'K', 4: 'Q', 6: 'N', 12: 'P'},
    {2: 'k', 4: 'q', 6: 'n', 12: 'p'},
    
    # Asignación de 2 Reyes y 2 Damas (Raising the stakes: King & Queen vs King & Queen)
    {1: 'K', 4: 'Q', 10: 'k', 12: 'q'},
    {1: 'K', 4: 'q', 10: 'k', 12: 'Q'},
]

candidatos_fen = set()

for m in mapeos:
    # Fila con piezas
    fila_con_piezas = ['.'] * 14
    for col, piece in m.items():
        fila_con_piezas[col] = piece
    r_fen = comprimir_fila_fen(fila_con_piezas)
    
    # Configuraciones sobre el Sad Board 2x14:
    # Caso A: Fila 2 vacía (14), Fila 1 con piezas
    candidatos_fen.add(f"14/{r_fen}")
    # Caso B: Fila 2 con piezas, Fila 1 vacía (14)
    candidatos_fen.add(f"{r_fen}/14")
    # Caso C: Ambas filas con piezas
    candidatos_fen.add(f"{r_fen}/{r_fen}")
    
    # Caso D: Fila superior blancas, fila inferior negras (invertir case)
    fila_inv = ['.'] * 14
    for col, piece in m.items():
        fila_inv[col] = piece.swapcase()
    r_inv = comprimir_fila_fen(fila_inv)
    candidatos_fen.add(f"{r_fen}/{r_inv}")
    candidatos_fen.add(f"{r_inv}/{r_fen}")

# Añadir sufijos de turno y reloj (como en Fase 2: ' b - - 0 1', ' w - - 0 1', ' b', ' w', etc.)
sufijos = [
    "",
    " w",
    " b",
    " w - - 0 1",
    " b - - 0 1",
    " w - - 1 1",
    " b - - 1 1",
]

todos_fens = set()
for base_fen in candidatos_fen:
    for suf in sufijos:
        todos_fens.add(f"{base_fen}{suf}")

print(f"[+] Total candidatos FEN Variante 1.2: {len(todos_fens)}")

total_evals = 0
hits = []

for cand_str in sorted(todos_fens):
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
    print("[*] Variante 1.2 evaluada al 100%: 0 hits en posiciones FEN 2x14.")
