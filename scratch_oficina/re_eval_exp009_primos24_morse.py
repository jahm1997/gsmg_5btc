# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 9 (experimento_9_primos24_morse.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_009_results.json
"""

import sys, os, hashlib, base64, re, json, math
from pathlib import Path
from itertools import permutations

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles positivos obligatorios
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

# 2. Extracción fiel de candidatos de Exp 9
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)

def is_prime(n: int) -> bool:
    if n < 2: return False
    for k in range(2, int(n**0.5) + 1):
        if n % k == 0: return False
    return True

MORSE_TO_CHAR = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
}

def decode_morse(tokens):
    return "".join(MORSE_TO_CHAR.get(t, "?") for t in tokens if t)

ULAM_7x7 = [
    [37, 36, 35, 34, 33, 32, 31],
    [38, 17, 16, 15, 14, 13, 30],
    [39, 18,  5,  4,  3, 12, 29],
    [40, 19,  6,  1,  2, 11, 28],
    [41, 20,  7,  8,  9, 10, 27],
    [42, 21, 22, 23, 24, 25, 26],
    [43, 44, 45, 46, 47, 48, 49],
]

GENESIS_LINES = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0",
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]

QUADRANTS_7x7 = {
    "TL": [[GENESIS_LINES[r][c] for c in range(7)] for r in range(7)],
    "TR": [[GENESIS_LINES[r][c+7] for c in range(7)] for r in range(7)],
    "BL": [[GENESIS_LINES[r+7][c] for c in range(7)] for r in range(7)],
    "BR": [[GENESIS_LINES[r+7][c+7] for c in range(7)] for r in range(7)],
}

def get_d4_grids(grid):
    N = len(grid)
    res = []
    cur = [row[:] for row in grid]
    for rot in range(4):
        res.append((f"rot{rot*90}", cur))
        res.append((f"rot{rot*90}_flipH", [row[::-1] for row in cur]))
        cur = [[cur[N - 1 - c][r] for c in range(N)] for r in range(N)]
    return res

candidatos_exp9 = set()

# A. 60 Primos continuos en los 4 cuadrantes
for sym_name, ugrid in get_d4_grids(ULAM_7x7):
    pos_map = {}
    for r in range(7):
        for c in range(7):
            pos_map[ugrid[r][c]] = (r, c)
    for dir_label, p_seq in [("asc", [p for p in range(1, 50) if is_prime(p)]), ("desc", [p for p in range(49, 0, -1) if is_prime(p)])]:
        q_strs = {q: "".join(QUADRANTS_7x7[q][pos_map[p][0]][pos_map[p][1]] for p in p_seq) for q in ["TL", "TR", "BL", "BR"]}
        for q_order in permutations(["TL", "TR", "BL", "BR"]):
            joined_60 = "".join(q_strs[q] for q in q_order)
            chunks = [c for c in re.split(r"[by]+", joined_60) if c]
            for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                toks = [c.replace("0", z_sym).replace("1", o_sym) for c in chunks]
                dec = decode_morse(toks)
                for cand in [dec, dec.replace("?", ""), dec.lower(), dec.replace("?", "").lower()]:
                    if cand:
                        candidatos_exp9.add(cand)

# B. Celdas primas como separadores Morse
for sym_name, ugrid in get_d4_grids(ULAM_7x7):
    pos_map = {ugrid[r][c]: (r, c) for r in range(7) for c in range(7)}
    for qname, qgrid in QUADRANTS_7x7.items():
        for by_mode in ["space", "b1y0", "b0y1"]:
            tokens_0dot, tokens_1dot = [], []
            cur0, cur1 = [], []
            for n in range(1, 50):
                r, c = pos_map[n]
                cell = qgrid[r][c]
                if is_prime(n) or (by_mode == "space" and cell in "by"):
                    if cur0: tokens_0dot.append("".join(cur0)); cur0 = []
                    if cur1: tokens_1dot.append("".join(cur1)); cur1 = []
                else:
                    if cell in "by":
                        bit = "1" if (cell == "b" and by_mode == "b1y0") or (cell == "y" and by_mode == "b0y1") else "0"
                    else:
                        bit = cell
                    cur0.append("." if bit == "0" else "-")
                    cur1.append("-" if bit == "0" else ".")
            if cur0: tokens_0dot.append("".join(cur0))
            if cur1: tokens_1dot.append("".join(cur1))
            for toks in [tokens_0dot, tokens_1dot]:
                dec = decode_morse(toks)
                c_clean = dec.replace("?", "")
                if c_clean:
                    candidatos_exp9.add(c_clean)
                    candidatos_exp9.add(c_clean.lower())

# C. DBBI (91) y 24 primos
primes_up_to_91 = [n for n in range(1, 92) if is_prime(n)]
dbbi_at_24_primes = "".join(DBBI[p - 1] for p in primes_up_to_91)
dbbi_at_67_nonprimes = "".join(DBBI[n - 1] for n in range(1, 92) if not is_prime(n))
dbbi_at_72_coprimes = "".join(DBBI[n - 1] for n in range(1, 92) if math.gcd(n, 91) == 1)
dbbi_at_19_noncoprimes = "".join(DBBI[n - 1] for n in range(1, 92) if math.gcd(n, 91) > 1)

colored_cells_row_order = [ch for ch in "".join(GENESIS_LINES) if ch in "by"]
colored_cells_col_order = [GENESIS_LINES[r][c] for c in range(14) for r in range(14) if GENESIS_LINES[r][c] in "by"]

for cname, col_24 in [("row_order", colored_cells_row_order), ("col_order", colored_cells_col_order)]:
    blue_15_chars = "".join(dbbi_at_24_primes[i] for i in range(24) if col_24[i] == "b")
    yellow_9_chars = "".join(dbbi_at_24_primes[i] for i in range(24) if col_24[i] == "y")
    for sub_s in [
        dbbi_at_24_primes, dbbi_at_67_nonprimes, dbbi_at_72_coprimes, dbbi_at_19_noncoprimes,
        blue_15_chars, yellow_9_chars, yellow_9_chars + blue_15_chars, blue_15_chars + yellow_9_chars
    ]:
        candidatos_exp9.add(sub_s)
        d_str = "".join(str(ord(c) - 96) for c in sub_s)
        candidatos_exp9.add(d_str)
        try:
            h_str = hex(int(d_str))[2:]
            if len(h_str) % 2 == 1: h_str = "0" + h_str
            raw_b = bytes.fromhex(h_str)
            txt = raw_b.decode("latin1")
            candidatos_exp9.add(txt)
            candidatos_exp9.add(txt.lower())
        except Exception:
            pass

# D. Gaps entre primos de DBBI
chunks_dbbi_by_prime_idx = []
cur = []
for idx in range(1, 92):
    if is_prime(idx):
        if cur:
            chunks_dbbi_by_prime_idx.append("".join(cur))
            cur = []
    else:
        cur.append(DBBI[idx - 1])
if cur:
    chunks_dbbi_by_prime_idx.append("".join(cur))

for pred_name, char_pred in [
    ("val_prime_bceg", lambda ch: ch in "bceg"),
    ("val_odd_acegi", lambda ch: ch in "acegi"),
    ("val_le5_abcde", lambda ch: ch in "abcde"),
    ("val_le4_abcd", lambda ch: ch in "abcd"),
]:
    for t_sym, f_sym in [(".", "-"), ("-", ".")]:
        toks = ["".join(t_sym if char_pred(c) else f_sym for c in seg) for seg in chunks_dbbi_by_prime_idx]
        dec = decode_morse(toks)
        c_clean = dec.replace("?", "").lower()
        if c_clean:
            candidatos_exp9.add(c_clean)
            candidatos_exp9.add(dec.replace("?", ""))
            for t4 in ["yinyang", "86", "8686"]:
                candidatos_exp9.add(f"{c_clean}matrixsumlistlastwordsbeforearchichoice{t4}")

candidatos_exp9 = sorted(list(set(c for c in candidatos_exp9 if c)))
print(f"[+] Total candidatos extraídos de Exp 9: {len(candidatos_exp9)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 9,
    "script_original": "experimento_9_primos24_morse.py",
    "total_candidatos": len(candidatos_exp9),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp9:
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
    variants = [
        ("crudo", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest())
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
                            "candado": cname,
                            "candidato": cand_str[:60],
                            "variante": vname,
                            "md": md,
                            "detalle": res
                        }
                        resultados["hits_secp256k1"].append(hit_info)
                        print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                    elif racha >= 20:
                        hit_info = {
                            "candado": cname,
                            "candidato": cand_str[:60],
                            "variante": vname,
                            "md": md,
                            "racha": racha,
                            "texto": res.get("texto_parcial", "")[:80]
                        }
                        resultados["hits_texto_racha"].append(hit_info)
                        print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                    elif pkcs7:
                        pad_len = res.get("pad_len", 0)
                        resultados["padding_validos"].append({
                            "candado": cname,
                            "candidato": cand_str[:40],
                            "variante": vname,
                            "md": md,
                            "pad_len": pad_len
                        })

resultados["total_evaluaciones"] = total_evals

out_json = respuestas_dir / "exp_009_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 9 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
