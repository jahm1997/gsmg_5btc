# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 116 al 125
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools, math, string
from pathlib import Path
from collections import Counter
import numpy as np

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles Positivos Obligatorios
candados = cargar_4_candados(str(BASE_DIR))
candados_activos = {
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)
positive_bitacora_path = BASE_DIR / "positive_bitacora.md"

def registrar_positivo_en_bitacora(hit_info):
    linea = f"\n\n### 🔥 HIT SECP256K1 CONFIRMADO - {hit_info.get('candado')}\n"
    linea += f"- **Candidato:** `{hit_info.get('candidato')}`\n"
    linea += f"- **Variante:** `{hit_info.get('variante')}` | **KDF:** `{hit_info.get('md')}`\n"
    linea += f"- **Detalle:** `{json.dumps(hit_info.get('detalle', {}), ensure_ascii=False)}`\n"
    with open(positive_bitacora_path, "a", encoding="utf-8") as f:
        f.write(linea)
    print(f"🚨🚨🚨 POSITIVO REGISTRADO EN BITÁCORA: {positive_bitacora_path} 🚨🚨🚨")

def ejecutar_evaluacion(exp_id, script_name, raw_cands):
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    if out_file.exists():
        print(f"[=] Exp {exp_id:03d} ya existe. Omitiendo re-evaluación redundante.")
        return json.loads(out_file.read_text(encoding="utf-8"))
    
    cands_set = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_set.add(c)
        elif isinstance(c, str) and c.strip():
            cands_set.add(c.strip())
            
    cands_list = sorted(list(cands_set), key=lambda x: (1, x) if isinstance(x, bytes) else (0, str(x).encode("utf-8", errors="ignore")))
    
    total_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    
    for cand in cands_list:
        if isinstance(cand, bytes):
            b_cand = cand
            cand_repr = cand.hex()[:40]
            variants = [
                ("raw_bytes", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
        else:
            b_cand = cand.encode("utf-8", errors="ignore")
            cand_repr = cand[:40]
            variants = [
                ("crudo", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
            
        for vname, pwb in variants:
            for cname, ct in candados_activos.items():
                for md in ["sha256", "md5"]:
                    total_evals += 1
                    res = evaluar_candidato_aes(ct, pwb, md=md)
                    if res:
                        tipo = res.get("tipo")
                        racha = res.get("racha", 0)
                        pkcs7 = res.get("pkcs7_valido", False)
                        if tipo == "SECP256K1_HIT":
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            registrar_positivo_en_bitacora(hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
                            
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    data = {
        "exp_id": exp_id,
        "script_original": script_name,
        "total_candidatos": len(cands_list),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": hits_secp,
        "hits_texto_racha": hits_racha,
        "padding_validos": paddings,
        "anomalias": []
    }
    out_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Exp {exp_id:03d} ({script_name}): {len(cands_list)} cands -> {total_evals} evals -> {len(hits_secp)} SECP hits. Guardado.")
    return data

# Datos compartidos
with open(BASE_DIR / "bloques_salphaseion.json", encoding="utf-8") as f:
    bloques = json.load(f)
abba1 = bloques["abba1"]
dbbi = bloques["dbbi"]
faed = bloques["faed"]

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
tail_64_upper = tail_64.upper()

# Tablero Génesis 14x14
# Cargar puzzle.png para obtener la matriz exacta de celdas
from PIL import Image
puzzle_img = np.array(Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB"))
N = 14
step = puzzle_img.shape[1] // N
board_colors = []
for r in range(N):
    row_cols = []
    for c in range(N):
        px = puzzle_img[r * step + step // 2, c * step + step // 2]
        # Clasificar color: W=Blanco, K=Negro, Y=Amarillo, B=Azul
        if px[0] > 200 and px[1] > 200 and px[2] < 100: col = 'Y'
        elif px[2] > 180 and px[0] < 100: col = 'B'
        elif px[0] > 200 and px[1] > 200 and px[2] > 200: col = 'W'
        else: col = 'K'
        row_cols.append(col)
    board_colors.append(row_cols)

# Triángulos 91
upper_coords = [(r, c) for r in range(N) for c in range(N) if c > r]
lower_coords = [(r, c) for r in range(N) for c in range(N) if c < r]
diag_coords = [(i, i) for i in range(N)]

up_colors = [board_colors[r][c] for r, c in upper_coords]
lo_colors = [board_colors[r][c] for r, c in lower_coords]
diag_colors = [board_colors[r][c] for r, c in diag_coords]

def tobits(s): return ''.join('1' if c in ('K', 'B') else '0' for c in s)
up_b = tobits(''.join(up_colors))
lo_b = tobits(''.join(lo_colors))
dg_b = tobits(''.join(diag_colors))

def bits2ascii(bits):
    n = len(bits) // 8 * 8
    return ''.join(chr(int(bits[k:k+8], 2)) for k in range(0, n, 8))

# =========================================================================
# EXPERIMENTO 116: Geometría 91 + Sad Board 14 Columnas
# =========================================================================
print("\n--- Procesando Experimento 116 ---")
cands_116 = set()

# 1) Geometría 91
cands_116.add(''.join(up_colors))
cands_116.add(''.join(lo_colors))
cands_116.add(''.join(diag_colors))
cands_116.add(up_b)
cands_116.add(lo_b)
cands_116.add(dg_b)
cands_116.add(''.join(up_colors) + ''.join(lo_colors))
cands_116.add(''.join(lo_colors) + ''.join(up_colors))
cands_116.add(''.join(diag_colors) + ''.join(up_colors) + ''.join(lo_colors))
cands_116.add(bits2ascii(up_b))
cands_116.add(bits2ascii(lo_b))
cands_116.add(bits2ascii(up_b + dg_b))
cands_116.add(bits2ascii(lo_b + dg_b))

M_map = dict(zip('abcdefghi', '123456789'))
dv = ''.join(str(M_map[c]) for c in dbbi)
cands_116.add(''.join('1' if a != b else '0' for a, b in zip(up_b, dv)))
cands_116.add(up_b + dv)

# 2) Sad Board 14 columnas
ALPHA_VIC = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ROW1_VIC, ROW2_VIC = ALPHA_VIC[:14], ALPHA_VIC[14:]
pos_vic = {}
for r_idx, row_str in enumerate((ROW1_VIC, ROW2_VIC)):
    for c_idx, ch_vic in enumerate(row_str):
        if ch_vic != ".":
            pos_vic[ch_vic] = (r_idx, c_idx)

def encode_vic_word(word, br, bc, sep):
    return sep.join(f"{pos_vic[ch][0]+br}{pos_vic[ch][1]+bc}" for ch in word.upper() if ch in pos_vic)

WORDS_116 = ["KING", "QUEEN", "ORACLE", "FUBCD", "THINGKY", "MVPS", "THEMATRIXHASYOU",
             "THESEEDISPLANTED", "WHYAMIHERE", "WAKEUPYOU", "FOLLOWTHEWHITERABBIT",
             "RABBIT", "RAB", "BIT", "ENTER", "THISPASSWORD", "THEONE", "CIAOBELLA",
             "HALFANDBETTERHALF", "BETTERHALF", "CHECKMATE", "GSMG", "YINYANG", "SALVATION"]

cols_vic = "".join(ROW1_VIC[i] + ROW2_VIC[i] for i in range(14))
for s in [ROW1_VIC, ROW2_VIC, ALPHA_VIC, ALPHA_VIC.replace(".", ""), cols_vic, cols_vic.replace(".", "")]:
    cands_116.add(s)
    cands_116.add(s.lower())

for w in WORDS_116:
    for br in (0, 1):
        for bc in (0, 1):
            for sep in ("", " ", ","):
                cands_116.add(encode_vic_word(w, br, bc, sep))

k_pos, q_pos = pos_vic["K"], pos_vic["Q"]
cands_116.add(f"{k_pos[0]}{k_pos[1]}{q_pos[0]}{q_pos[1]}")
cands_116.add(f"{k_pos[0]+1}{k_pos[1]+1}{q_pos[0]+1}{q_pos[1]+1}")
cands_116.add(f"K{k_pos[1]+1}Q{q_pos[1]+1}")
cands_116.add("kingqueen")
cands_116.add("kingandqueen")
cands_116.add("fubcdkingoraclequeen")

ejecutar_evaluacion(116, "experimento_116_geometria_91 + sad_board_14_columnas", cands_116)

# =========================================================================
# EXPERIMENTO 117: Sad Board Cifrador Tail64 + Validar DBBI Triángulos
# =========================================================================
print("\n--- Procesando Experimento 117 ---")
cands_117 = set()

# 1) Sad board sobre tail64
def vig_cipher(text, key, decrypt=True):
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    idx = {c: i for i, c in enumerate(alpha)}
    res = []
    k_ints = [idx[c] for c in key.upper() if c in idx]
    if not k_ints: return text
    for i, c in enumerate(text.upper()):
        if c in idx:
            shift = k_ints[i % len(k_ints)]
            if decrypt: shift = -shift
            res.append(alpha[(idx[c] + shift) % 26])
        else:
            res.append(c)
    return "".join(res)

for w in WORDS_116:
    cands_117.add(vig_cipher(tail_64, w, decrypt=True))
    cands_117.add(vig_cipher(tail_64, w, decrypt=False))

# 2) Validar dbbi triángulos
for bstr in [up_b, lo_b, dg_b, up_b + lo_b, lo_b + up_b]:
    cands_117.add(bits2ascii(bstr))
    cands_117.add(bits2ascii(bstr[::-1]))
    # Inverso
    b_inv = ''.join('1' if c == '0' else '0' for c in bstr)
    cands_117.add(bits2ascii(b_inv))
    cands_117.add(bits2ascii(b_inv[::-1]))

ejecutar_evaluacion(117, "experimento_117_sad_board_cifrador_tail64 + validar_dbbi_triangulos", cands_117)

# =========================================================================
# EXPERIMENTO 118: Chess Moves y FAED Base 9 + Diagonal Máscara
# =========================================================================
print("\n--- Procesando Experimento 118 ---")
cands_118 = set()

# 1) Chess moves
chess_cands = [
    "e4", "e5", "Nf3", "Nc6", "Bb5", "d4", "d5", "c4", "e6", "Nf3", "c5",
    "1.e4 e5", "1.e4 e5 2.Nf3", "1.d4 d5 2.c4", "1.Nf3", "1.c4",
    "fubcdking", "oraclequeen", "kingtoking4", "queentoqueen4",
    "Ke1", "Qd1", "Ke8", "Qd8", "Kf1", "Qe1", "Kd1", "O-O", "O-O-O",
    "checkmate", "stalemate", "enpassant", "promotion"
]
for cc in chess_cands:
    cands_118.add(cc)
    cands_118.add(cc.lower())
    cands_118.add(cc.upper())

# faed base 9
digits_faed_b9 = ''.join(str(ord(c) - ord('a') + 1) for c in faed[:40])
cands_118.add(digits_faed_b9)
try:
    num_b9 = int(digits_faed_b9, 9)
    cands_118.add(hex(num_b9)[2:])
except Exception:
    pass

# 2) Diagonal máscara
diag_str = ''.join(diag_colors)
bits_diag = dg_b
cands_118.add(diag_str)
cands_118.add(bits_diag)
cands_118.add(hex(int(bits_diag, 2))[2:])
cands_118.add(str(int(bits_diag, 2)))

white_rows = [r for r in range(N) if board_colors[r][r] == 'W']
black_rows = [r for r in range(N) if board_colors[r][r] in ('K', 'B')]
cands_118.add(''.join(str(x) for x in white_rows))
cands_118.add(''.join(str(x) for x in black_rows))
cands_118.add(''.join(dbbi[i] for i in range(len(dbbi)) if bits_diag[i % 14] == '1'))
cands_118.add(''.join(dbbi[i] for i in range(len(dbbi)) if bits_diag[i % 14] == '0'))

blr = [2, 12, 18]
cands_118.add(''.join(dbbi[k % len(dbbi)] for k in blr))
cands_118.add("101")
cands_118.add("21812")

ejecutar_evaluacion(118, "experimento_118_chess_moves_y_faed_base9 + diagonal_mascara", cands_118)

# =========================================================================
# EXPERIMENTO 119: Pivote 64 + Transformaciones Visuales Conejo
# =========================================================================
print("\n--- Procesando Experimento 119 ---")
cands_119 = set()

# 1) Pivote 64
cands_119.add(tail_64)
cands_119.add(tail_64_upper)
cands_119.add(tail_64[::-1])
cands_119.add(tail_64_upper[::-1])

pivot_keys = ["thispassword", "enter", "matrixsumlist", "lastwordsbeforearchichoice",
              "theseedisplanted", "causality", "thematrixhasyou", "halfandbetterhalf"]
for pk in pivot_keys:
    cands_119.add(f"{pk}{tail_64}")
    cands_119.add(f"{pk} {tail_64}")
    cands_119.add(f"{tail_64}{pk}")

# 2) Transformaciones visuales conejo
bits_conejo_8x8 = np.array([
    [0, 0, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 1, 0, 1, 0, 1],
    [0, 0, 1, 1, 0, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 0, 1],
    [0, 1, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0]
])

for rot in [0, 1, 2, 3]:
    m_rot = np.rot90(bits_conejo_8x8, rot)
    row_bytes = bytes(int(''.join(map(str, row)), 2) for row in m_rot)
    cands_119.add(row_bytes)
    cands_119.add(row_bytes.hex())
    # Inverso
    m_inv = 1 - m_rot
    inv_bytes = bytes(int(''.join(map(str, row)), 2) for row in m_inv)
    cands_119.add(inv_bytes)
    cands_119.add(inv_bytes.hex())

ejecutar_evaluacion(119, "experimento_119_pivote_64 + transformaciones_visuales_conejo", cands_119)

# =========================================================================
# EXPERIMENTO 120: Camino Fila 7 + FAED 95x6
# =========================================================================
print("\n--- Procesando Experimento 120 ---")
cands_120 = set()

# 1) Camino fila 7
cands_120_base = [
    "DORA.LETH", "dora.leth", "DORALETH", "doraleth",
    "MVPS.JQZX", "mvps.jqzx", "MVPSJQZX", "mvpsjqzx",
    "DMVORPAS.LJEQTZHX", "dmvorpas.ljeqtzhx",
    "D", "0x44", "44", "0x22", "22", "00100010", "01000100",
    "doraleth", "dorothyleth", "dorothy", "followthepath",
    "pathfrompawtohole", "pawtohole", "pawtothenest",
    "frompawtonest", "frompawtohole", "eightsteps",
    "8steps", "eightstepsaway", "8stepseast",
    "righteight", "east8", "8east"
]
for c in cands_120_base:
    cands_120.add(c)

# 2) FAED 95x6
groups_95 = [faed[k*6:(k+1)*6] for k in range(95)]
V_map = {'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9}
sums_95 = [sum(V_map[c] for c in g) for g in groups_95]
cats_95 = [int(''.join(str(V_map[c]) for c in g)) for g in groups_95]

cands_120.add(''.join(chr(s) if 32 <= s < 127 else '.' for s in sums_95))
cands_120.add(''.join(chr(65 + (s % 26)) for s in sums_95))
cands_120.add(''.join(chr(65 + (c % 26)) for c in cats_95))
cands_120.add(''.join('1' if s % 2 else '0' for s in sums_95))
cands_120.add(''.join('1' if c % 2 else '0' for c in cats_95))
cands_120.add(''.join(Counter(g).most_common(1)[0][0] for g in groups_95))

ejecutar_evaluacion(120, "experimento_120_camino_fila7_pata_madriguera + faed_95x6", cands_120)

# =========================================================================
# EXPERIMENTO 121: Auditoría Imágenes + RAB BIT Dualidad Completa
# =========================================================================
print("\n--- Procesando Experimento 121 ---")
cands_121 = set()

rab_terms = ["RAB", "rab", "21", "1812", "0x714", "714"]
bit_terms = ["BIT", "bit", "31", "2920", "26", "21311", "100", "sats"]

for r in rab_terms:
    for b in bit_terms:
        for sep in ["", " ", "_", "-", "+", "."]:
            cands_121.add(f"{r}{sep}{b}")
            cands_121.add(f"{b}{sep}{r}")

cands_121_sums = [
    "52", "47", "4732", "1812bit", "1812_bit", "21bit", "21_bit", "0x714bit",
    "rabbit", "Rabbit", "RABBIT", "white rabbit", "whiterabbit",
    "the rabbit", "therabbit", "rabbitsnest", "rabbits_nest",
    "rabbithole", "rabbit_hole", "down the rabbit hole",
    "haas", "het konijn", "witte konijn", "tibbar", "TIBBAR",
    "rab bit", "rab_bit", "rab.bit"
]
for rs in cands_121_sums:
    cands_121.add(rs)

ejecutar_evaluacion(121, "experimento_121_auditoria_imagenes + rab_bit_dualidad_completa", cands_121)

# =========================================================================
# EXPERIMENTO 122: Las Tres Puertas + Movida 1 Asalto Humano
# =========================================================================
print("\n--- Procesando Experimento 122 ---")
cands_122 = set()

# 1) Las tres puertas
# Coordenadas espirales de puzzle.png
def spiral_coords_122(clockwise=False):
    top, bottom, left, right = 0, 13, 0, 13
    coords = []
    while top <= bottom and left <= right:
        if not clockwise:
            for r in range(top, bottom + 1): coords.append((r, left))
            left += 1
            for c in range(left, right + 1): coords.append((bottom, c))
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, right))
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((top, c))
                top += 1
        else:
            for c in range(left, right + 1): coords.append((top, c))
            top += 1
            for r in range(top, bottom + 1): coords.append((r, right))
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((bottom, c))
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, left))
                left += 1
    return coords

for cw in [False, True]:
    coords_sp = spiral_coords_122(clockwise=cw)
    b_wy = ''.join('1' if board_colors[r][c] in ('W', 'Y') else '0' for r, c in coords_sp)
    b_bk = ''.join('1' if board_colors[r][c] in ('K', 'B') else '0' for r, c in coords_sp)
    cands_122.add(bits2ascii(b_wy))
    cands_122.add(bits2ascii(b_bk))
    cands_122.add(bits2ascii(b_wy[::-1]))
    cands_122.add(bits2ascii(b_bk[::-1]))

# 2) Movida 1 Asalto Humano
ans_cands_122 = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALF AND BETTER HALF", "half and better half", "halfandbetterhalf",
    "BETTER HALF", "better half", "betterhalf",
    "HALF", "half", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "LUCY", "lucy", "THEONE", "theone", "CIAOBELLAO", "ciaobellao",
    "THEMATRIXHASYOU", "thematrixhasyou",
    "THIS PASSWORD", "this password", "THISPASSWORD", "thispassword",
    "enter", "ENTER"
]
for ac in ans_cands_122:
    cands_122.add(ac)

ejecutar_evaluacion(122, "experimento_122_las_tres_puertas + movida1_asalto_humano", cands_122)

# =========================================================================
# EXPERIMENTO 123: Firsthint y Anstoo + Movida 2 Point to Yin
# =========================================================================
print("\n--- Procesando Experimento 123 ---")
cands_123 = set()

# 1) First hint y anstoo
hints_123 = [
    "theseedisplanted", "the seed is planted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White, Violets are Blue.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "beware that the rabbits nest may contain a whole lot more",
    "Hush hush.", "hush hush", "hushhush"
]
commands_123 = ["enter", "ENTER", "sha256", "openssl", "hashthetext"]

for h in hints_123:
    cands_123.add(h)
    cands_123.add(hashlib.sha256(h.encode('utf-8')).hexdigest())
    for cmd in commands_123:
        cands_123.add(f"{h}{cmd}")
        cands_123.add(f"{h} {cmd}")

# 2) Movida 2 Point to Yin
yin_strings = ["yin", "Yin", "YIN", "white", "blanco", "0", "light", "female"]
yang_strings = ["yang", "Yang", "YANG", "black", "negro", "1", "dark", "male"]

for yi in yin_strings:
    for ya in yang_strings:
        cands_123.add(f"{yi}{ya}")
        cands_123.add(f"{yi} {ya}")
        cands_123.add(f"{ya}{yi}")
        cands_123.add(f"{ya} {yi}")

cands_123.add("pointtoyin")
cands_123.add("point to yin")
cands_123.add("point_to_yin")

ejecutar_evaluacion(123, "experimento_123_firsthint_y_anstoo + movida2_point_to_yin", cands_123)

# =========================================================================
# EXPERIMENTO 124: Espacios y Frases Soup + Nota B / TOE
# =========================================================================
print("\n--- Procesando Experimento 124 ---")
cands_124 = set()

# 1) Espacios y frases de la sopa
soup_phrases = [
    "dbbi matrixsumlist faed", "dbbi faed", "matrixsumlist faed",
    "lastwordsbeforearchichoice thispassword",
    "shabef ourfirsthintisyourlastcommand",
    "shabef anstoo", "enter"
]
for sp in soup_phrases:
    cands_124.add(sp)
    cands_124.add(sp.replace(" ", ""))

# 2) Nota B / TOE
b_notes = ["493", "247", "493Hz", "247Hz", "noteB", "note_b", "si", "B", "b=2", "B=2"]
toe_terms = ["TOE", "toe", "theoryofeverything", "theory of everything"]

for bn in b_notes:
    for tt in toe_terms:
        cands_124.add(f"{bn}{tt}")
        cands_124.add(f"{bn} {tt}")
        cands_124.add(f"{tt}{bn}")
        cands_124.add(f"{tt} {bn}")

ejecutar_evaluacion(124, "experimento_124_espacios_y_frases_soup + nota_b_toe_salph", cands_124)

# =========================================================================
# EXPERIMENTO 125: Involución H8 + Patrón SHA256 + Triángulos 91 y DBBI
# =========================================================================
print("\n--- Procesando Experimento 125 ---")
cands_125 = set()

# 1) Involución H8 sobre frases terminales
terminal_phrases = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "HALF AND BETTER HALF", "BETTER HALF", "HALF",
    "THE MATRIX HAS YOU", "FOLLOW THE WHITE RABBIT", "CIAO BELLA",
    "THE ONE", "THIS PASSWORD", "ENTER"
]

def bit_reverse_byte(b):
    return int('{:08b}'.format(b)[::-1], 2)

for tp in terminal_phrases:
    raw_bytes_tp = tp.encode('latin-1', errors='ignore')
    brev_bytes = bytes(bit_reverse_byte(b) for b in raw_bytes_tp)
    cands_125.add(raw_bytes_tp)
    cands_125.add(brev_bytes)
    cands_125.add(brev_bytes.hex())
    cands_125.add(hashlib.sha256(brev_bytes).hexdigest())

# 2) Triángulos 91 y DBBI con inserciones de 0
for tri_name, coords in [("upper", upper_coords), ("lower", lower_coords)]:
    colors = [board_colors[r][c] for r, c in coords]
    filtered_yb = "".join(dbbi[i] for i, col in enumerate(colors) if col in ('Y', 'B'))
    cands_125.add(filtered_yb)
    filtered_w = "".join(dbbi[i] for i, col in enumerate(colors) if col == 'W')
    cands_125.add(filtered_w)
    filtered_k = "".join(dbbi[i] for i, col in enumerate(colors) if col == 'K')
    cands_125.add(filtered_k)
    
    # Inserción de 0 en colores específicos
    digits_z = []
    for i, char in enumerate(dbbi):
        if colors[i] in ('W', 'Y'):
            digits_z.append('0')
        digits_z.append(str(ord(char) - ord('a') + 1))
    d_str = "".join(digits_z)
    try:
        num = int(d_str)
        h = hex(num)[2:]
        if len(h) % 2 != 0: h = '0' + h
        cands_125.add(h)
        cands_125.add(bytes.fromhex(h))
    except Exception:
        pass

ejecutar_evaluacion(125, "experimento_125_involucion_h8 + patron_sha256 + triangulos_91_y_dbbi", cands_125)

print("\n========================================================")
print("[+] BATCH 116-125 COMPLETADO EXITOSAMENTE AL 100%.")
print("========================================================")
