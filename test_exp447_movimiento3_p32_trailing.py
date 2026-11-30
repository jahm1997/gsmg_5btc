"""
test_exp447_movimiento3_p32_trailing.py
Movimiento 3: Análisis Exhaustivo de ct_p32_trailing.txt
Bajo el protocolo /strict-compliance.
"""

import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

print(f"ct_p32 cargado: {len(ct_p32)} bytes (salt: {ct_p32[8:16].hex()})")

# 1. Frases del resultado VIC
vic_full = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
vic_clean = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

candidatos = []

def add_cand(desc: str, text: str):
    if not text: return
    # Directo, minúsculas, mayúsculas
    for t in set([text, text.lower(), text.upper()]):
        b = t.encode('utf-8')
        candidatos.append((f"{desc} [raw]", b))
        candidatos.append((f"{desc} [sha256_hex]", hashlib.sha256(b).hexdigest().encode('ascii')))
        candidatos.append((f"{desc} [sha256_digest]", hashlib.sha256(b).digest()))
        candidatos.append((f"{desc} [double_sha256_hex]", hashlib.sha256(hashlib.sha256(b).hexdigest().encode('ascii')).hexdigest().encode('ascii')))

# Familia 1: Salidas del descifrado VIC
add_cand("vic_full", vic_full)
add_cand("vic_clean", vic_clean)
add_cand("vic_half_better_half", "HALF AND BETTER HALF")
add_cand("vic_halfbetterhalf", "HALFANDBETTERHALF")
add_cand("vic_theprivatekeys", "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF")
add_cand("vic_theprivatekeys_clean", "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF")
add_cand("vic_theyalsoneedfundstolive", "THEY ALSO NEED FUNDS TO LIVE")
add_cand("vic_theyalsoneedfundstolive_clean", "THEYALSONEEDFUNDSTOLIVE")

# Familia 2: Conexión con Architect (ciao bella o)
for cb in ["ciao bella o", "ciaobellao", "ciao bella", "ciaobella"]:
    add_cand(f"cb_{cb}", cb)
    add_cand(f"cb_vic_{cb}", f"{cb}{vic_clean.lower()}")
    add_cand(f"vic_cb_{cb}", f"{vic_clean.lower()}{cb}")
    add_cand(f"cb_half_{cb}", f"{cb}halfandbetterhalf")
    add_cand(f"half_cb_{cb}", f"halfandbetterhalf{cb}")

# Familia 3: Pista de ajedrez / sad board
add_cand("sad_board", "sad board")
add_cand("sadboard", "sadboard")
add_cand("sad_board_14", "sad board 14")
add_cand("sadboard14", "sadboard14")
add_cand("raising_the_stakes", "raising the stakes")
add_cand("raisingthestakes", "raisingthestakes")
add_cand("raising_the_stakes_full", "Raising the stakes without extra chances of winning")
add_cand("raisingthestakesfull_clean", "raisingthestakeswithoutextrachancesofwinning")
add_cand("fubcd_king_oracle_queen", "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen")
add_cand("fubcd_king_oracle_queen_clean", "afubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen")
add_cand("fubcd_king", "fubcd king")
add_cand("fubcdking", "fubcdking")
add_cand("oracle_queen", "oracle queen")
add_cand("oraclequeen", "oraclequeen")
add_cand("thingky_mvps", "thingky mvps")
add_cand("thingkymvps", "thingkymvps")

# Familia 4: Las claves acumulativas de fases anteriores (cadena acumulativa de la Ruta 1)
# En Phase 2: causality
# En Phase 3: 1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5
# En Phase 3.2: 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
f2_pw = "causality"
f3_pw = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
f32_pw = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

add_cand("cumul_f2_f3_f32", f"{f2_pw}{f3_pw}{f32_pw}")
add_cand("cumul_f3_f32", f"{f3_pw}{f32_pw}")
add_cand("cumul_f32_vic", f"{f32_pw}{vic_clean}")
add_cand("cumul_f32_vic_cb", f"{f32_pw}{vic_clean}ciaobellao")
add_cand("cumul_f32_cb", f"{f32_pw}ciaobellao")

# Familia 5: FEN de Fase 3 combinada con el tablero 14x14
# La FEN de Fase 3 era: B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
fen_f3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
add_cand("fen_f3", fen_f3)
add_cand("fen_f3_vic", f"{fen_f3}{vic_clean}")

# Familia 6: El alfabeto VIC de 28 caracteres dividido en 14 y 14
# Fila 0: FUBCDORA.LETHI (14 chars)
# Fila 1: NGKYMVPS.JQZXW (14 chars)
add_cand("vic_row1", "FUBCDORA.LETHI")
add_cand("vic_row2", "NGKYMVPS.JQZXW")
add_cand("vic_row1_row2", "FUBCDORA.LETHINGKYMVPS.JQZXW")
add_cand("vic_alphabet_nodots", "FUBCDORALETHINGKYMVPSJQZXW")

print(f"Total candidatos generados: {len(candidatos)}")

hits = []
total_evals = 0

for desc, key_bytes in candidatos:
    for md in ["sha256", "md5"]:
        total_evals += 1
        res = gsmg_oracle.evaluar_candidato_aes(ct_p32, key_bytes, md=md)
        if res:
            hits.append((desc, md, res))

print(f"\n=== EVALUACIÓN MOVIMIENTO 3 EN ct_p32_trailing ===")
print(f"Total evaluaciones: {total_evals}")
print(f"Total HITS: {len(hits)}")

if hits:
    for desc, md, res in hits:
        print(f"\n[!] HIT EN p32_trailing: {desc} (md={md})")
        print(f"    Resultado: {res}")
        if res.get("pt"):
            print(f"    Texto plano preview: {res['pt'][:60]}")
else:
    print("Cero falsos positivos. Ninguna de las hipótesis evaluadas abrió el candado ct_p32_trailing.")

