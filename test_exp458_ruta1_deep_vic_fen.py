"""
test_exp458_ruta1_deep_vic_fen.py
Ejecución de Ruta 1 (Fase 3.2 y ct_p32_trailing.txt):
1. VIC Cipher 149 dígitos: decodificación con saltos mod 28 / 26 y claves de Fase 3
2. Combinación acumulativa estricta de Fase 3 (FEN original, F3 hash, ciao, THEMATRIXHASYOU, 1141)
3. Modos EBCDIC 1141 directos
Frente a ct_p32_trailing.txt bajo gsmg_oracle.py.
"""

import sys
import base64
import hashlib
import itertools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
CT_P32 = base64.b64decode(b"".join((BASE_DIR / "ct_p32_trailing.txt").read_bytes().split()))

# Datos conocidos de Fase 3 y 3.2
F3_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"
F3_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
F32_HASH = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
CIAO = "ciaobellao"
MATRIX = "THEMATRIXHASYOU"
VIC_PLAIN = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

candidatos = set()

def add_cand(text):
    if not text:
        return
    t = text.strip()
    candidatos.add(t)
    candidatos.add(t.lower())
    candidatos.add(t.upper())

# 1. Variaciones de la salida VIC y de la frase Half and Better Half
vic_variations = [
    VIC_PLAIN,
    "HALFANDBETTERHALF",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "THEYALSONEEDFUNDSTOLIVE",
    "HALF AND BETTER HALF",
]
for v in vic_variations:
    add_cand(v)
    add_cand(hashlib.sha256(v.encode()).hexdigest())

# 2. Acumulación con Fase 3 / 3.2
for v in vic_variations[:2]:
    add_cand(f"{F3_HASH}{v}")
    add_cand(f"{F32_HASH}{v}")
    add_cand(f"{CIAO}{v}")
    add_cand(f"{MATRIX}{v}")
    add_cand(f"{F3_FEN}{v}")
    add_cand(f"{F3_FEN} {v}")

# 3. Llaves FEN del tablero 8x8 con estados de la partida
fen_turns = [
    f"{F3_FEN} w - - 0 1",
    f"{F3_FEN} b - - 0 1",
    f"{F3_FEN} w - -",
    f"{F3_FEN} b - -",
    f"{F3_FEN}",
]
for f in fen_turns:
    add_cand(f)
    add_cand(hashlib.sha256(f.encode()).hexdigest())

# 4. Códigos EBCDIC 1141 (IBM-1141)
for s in [MATRIX, CIAO, "HALFANDBETTERHALF", VIC_PLAIN[:20]]:
    try:
        ebcdic_bytes = s.encode("cp1141")
        add_cand(ebcdic_bytes.hex())
    except Exception:
        pass

print(f"Total candidatos únicos para ct_p32_trailing: {len(candidatos)}")

evals = 0
hits = []
for pwd in sorted(candidatos):
    pwd_b = pwd.encode("utf-8")
    for md in ("sha256", "md5"):
        evals += 1
        res = gsmg_oracle.evaluar_candidato_aes(CT_P32, pwd_b, md=md)
        if res:
            hits.append((md, pwd, res))
            print(f"[HIT] ({md}) -> pwd='{pwd}' | {res}")

print(f"\n=== RESULTADOS EXP 458 (RUTA 1: ct_p32_trailing) ===")
print(f"Total evaluaciones AES: {evals}")
print(f"Total HITS reales: {len(hits)}")

