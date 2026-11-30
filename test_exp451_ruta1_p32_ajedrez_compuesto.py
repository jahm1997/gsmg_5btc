"""
test_exp451_ruta1_p32_ajedrez_compuesto.py
Ruta 1 (2019) - Exp 451:
1. Proyección del FEN de Fase 3 a tablero de ancho 14 y variantes de ajedrez ("sad board", stalemate).
2. Combinaciones compuestas de todas las piezas internas de Fase 3.2
   (THEMATRIXHASYOU, 1141/EBCDIC, VIC alphabet, straddles 1/4, VIC output, ciaobellao).
Evaluación estricta contra ct_p32_trailing.txt bajo gsmg_oracle.py.
"""

import os
import sys
import base64
import hashlib
import itertools

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

candidatos = []

def add_cand(desc: str, s: str):
    if not s:
        return
    for v_name, v in [("exact", s), ("lower", s.lower()), ("upper", s.upper())]:
        b = v.encode("utf-8")
        candidatos.append((f"{desc}_{v_name} [raw]", b))
        candidatos.append((f"{desc}_{v_name} [sha256_hex]", hashlib.sha256(b).hexdigest().encode("ascii")))
        candidatos.append((f"{desc}_{v_name} [sha256_digest]", hashlib.sha256(b).digest()))

# --- BLOQUE 1: Proyecciones del FEN de Fase 3 a ancho 14 ---
fen_rows = ["B5KR", "1r5B", "2R5", "2b1p1p1", "2P1k1P1", "1p2P2p", "1P2P2P", "3N1N2"]
# Expandir cada fila de 8 a 14 (6 vacíos a la derecha, izquierda, o 3+3 centrado)
fen_right = "/".join(r + "6" for r in fen_rows)
fen_left = "/".join("6" + r for r in fen_rows)
fen_center = "/".join("3" + r + "3" for r in fen_rows)

for name, board_part in [("right6", fen_right), ("left6", fen_left), ("center3", fen_center)]:
    for suffix in ["", " b - - 0 1", " w - - 0 1"]:
        add_cand(f"fen3_to_14_{name}_{suffix.strip()}", board_part + suffix)

# Conceptos de ajedrez vinculados a "without extra chances of winning" / "sad board"
chess_terms = [
    "stalemate", "draw", "insufficientmaterial", "insufficient material",
    "deadposition", "dead position", "zugzwang", "checkmate", "perpetualcheck",
    "kingandqueen", "king and queen", "kqvsk", "fubcdkoracleq"
]
for t in chess_terms:
    add_cand(f"chess_term_{t}", t)

# --- BLOQUE 2: Llave Compuesta Interna de Fase 3.2 ---
# Piezas descubiertas dentro de Fase 3.2:
p_beaufort = ["THEMATRIXHASYOU", "thematrixhasyou"]
p_ebcdic = ["1141", "ebcdic1141", "cp1141", "oneforonefourforone"]
p_ciao = ["ciaobellao", "CIAOBELLAO", "ciaobella", "theone"]
p_vic_key = ["FUBCDORA.LETHINGKYMVPS.JQZXW", "FUBCDORALETHINGKYMVPSJQZXW", "14", "1and4"]
p_vic_out = [
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "HALFANDBETTERHALF",
    "halfandbetterhalf"
]

# Combinaciones de 2 y 3 elementos clave de Fase 3.2
for b_k, e_k, c_k in itertools.product(p_beaufort[:1], p_ebcdic, p_ciao[:2]):
    add_cand(f"comp32_bec_{e_k}_{c_k}", f"{b_k}{e_k}{c_k}")
    add_cand(f"comp32_ceb_{c_k}_{e_k}", f"{c_k}{e_k}{b_k}")

for b_k, v_k, v_o in itertools.product(p_beaufort[:1], p_vic_key, p_vic_out):
    add_cand(f"comp32_bvv_{v_k[:5]}_{v_o[:8]}", f"{b_k}{v_k}{v_o}")
    add_cand(f"comp32_vvb_{v_k[:5]}_{v_o[:8]}", f"{v_o}{v_k}{b_k}")

for e_k, v_k, v_o, c_k in itertools.product(p_ebcdic[:2], p_vic_key[:2], p_vic_out[1:2], p_ciao[:1]):
    add_cand(f"comp32_4parts_{e_k}_{v_k[:5]}", f"{e_k}{v_k}{v_o}{c_k}")
    add_cand(f"comp32_4parts_b_{e_k}_{v_k[:5]}", f"THEMATRIXHASYOU{e_k}{v_k}{v_o}{c_k}")

# --- BLOQUE 3: Clave Maestra Acumulada de toda la Ruta 1 ---
k_f1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
k_f2 = "causality"
k_f3 = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
k_f32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
k_url = "gsmg.io/theseedisplanted"
k_url_path = "theseedisplanted"

add_cand("chain_f1_f2_f3_f32", f"{k_f1}{k_f2}{k_f3}{k_f32}")
add_cand("chain_url_f1_f2_f3_f32", f"{k_url_path}{k_f1}{k_f2}{k_f3}{k_f32}")
add_cand("chain_f1_f2_f3_f32_vic", f"{k_f1}{k_f2}{k_f3}{k_f32}{p_vic_out[0]}")
add_cand("chain_f1_f2_f3_f32_half", f"{k_f1}{k_f2}{k_f3}{k_f32}HALFANDBETTERHALF")
add_cand("chain_all_hashes", f"{hashlib.sha256(k_f1.encode()).hexdigest()}{hashlib.sha256(k_f2.encode()).hexdigest()}{k_f3}{k_f32}")

# Deduplicar por bytes exactos
unique_cands = {}
for desc, b in candidatos:
    if b not in unique_cands:
        unique_cands[b] = desc

print(f"Total candidatos únicos generados: {len(unique_cands)}")

hits = []
total_evals = 0
for key_b, desc in unique_cands.items():
    for md in ["sha256", "md5"]:
        total_evals += 1
        res = gsmg_oracle.evaluar_candidato_aes(ct_p32, key_b, md=md)
        if res:
            hits.append((desc, md, res))

print(f"\n=== RESULTADOS EXP 451 (RUTA 1) ===")
print(f"Total evaluaciones AES: {total_evals}")
print(f"Total HITS reales: {len(hits)}")
for h in hits:
    print("[!] HIT:", h)

