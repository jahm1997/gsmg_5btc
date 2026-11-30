# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 10 (experimento_10_veinticuatro_primos_colores.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_010_results.json
"""

import sys, os, hashlib, base64, re, json, math
from pathlib import Path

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

# 2. Extracción fiel de candidatos de Exp 10
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)

def is_prime(n: int) -> bool:
    if n < 2: return False
    for k in range(2, int(n**0.5) + 1):
        if n % k == 0: return False
    return True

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

def get_14x14_traversals():
    travs = {}
    travs["rows_LR_TB"] = [(r, c) for r in range(14) for c in range(14)]
    travs["rows_RL_TB"] = [(r, c) for r in range(14) for c in range(13, -1, -1)]
    travs["rows_LR_BT"] = [(r, c) for r in range(13, -1, -1) for c in range(14)]
    travs["rows_RL_BT"] = [(r, c) for r in range(13, -1, -1) for c in range(13, -1, -1)]
    travs["cols_TB_LR"] = [(r, c) for c in range(14) for r in range(14)]
    travs["cols_BT_LR"] = [(r, c) for c in range(14) for r in range(13, -1, -1)]
    travs["cols_TB_RL"] = [(r, c) for c in range(13, -1, -1) for r in range(14)]
    travs["cols_BT_RL"] = [(r, c) for c in range(13, -1, -1) for r in range(13, -1, -1)]
    travs["snake_rows"] = [(r, c if r % 2 == 0 else 13 - c) for r in range(14) for c in range(14)]
    travs["snake_cols"] = [(r if c % 2 == 0 else 13 - r, c) for c in range(14) for r in range(14)]
    sp = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): sp.append((r, left))
        left += 1
        for c in range(left, right + 1): sp.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): sp.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): sp.append((top, c))
            top += 1
    travs["spiral_in"] = sp
    travs["spiral_out"] = sp[::-1]
    return travs

PRIMES_24 = [p for p in range(1, 92) if is_prime(p)]
base_digits_dbbi = [str(ord(c) - 96) for c in DBBI]

candidatos_exp10 = set()

def try_add_shabef(d_str: str):
    if not d_str or int(d_str) == 0: return
    candidatos_exp10.add(d_str)
    try:
        h = hex(int(d_str))[2:]
        if len(h) % 2 == 1: h = "0" + h
        raw = bytes.fromhex(h)
        txt = raw.decode("latin1")
        candidatos_exp10.add(txt)
        candidatos_exp10.add(txt.lower())
        for t4 in ["yinyang", "86", "8686"]:
            candidatos_exp10.add(f"{txt.lower()}matrixsumlistlastwordsbeforearchichoice{t4}")
    except Exception:
        pass

for mask_name, zero_set in [
    ("zero_24primes_1based", {p - 1 for p in PRIMES_24}),
    ("zero_24primes_0based", {p for p in PRIMES_24 if p < 91}),
    ("zero_67nonprimes_1based", {i for i in range(91) if (i + 1) not in PRIMES_24}),
    ("zero_19noncoprimes_1based", {i for i in range(91) if math.gcd(i + 1, 91) > 1}),
    ("zero_72coprimes_1based", {i for i in range(91) if math.gcd(i + 1, 91) == 1}),
]:
    mod_d = "".join("0" if i in zero_set else base_digits_dbbi[i] for i in range(91))
    try_add_shabef(mod_d)

for tname, coords in get_14x14_traversals().items():
    col24 = [GENESIS_LINES[r][c] for r, c in coords if GENESIS_LINES[r][c] in "by"]
    for target_col in ("b", "y"):
        zero_idx_1 = {PRIMES_24[k] - 1 for k in range(24) if col24[k] == target_col}
        mod_d1 = "".join("0" if i in zero_idx_1 else base_digits_dbbi[i] for i in range(91))
        try_add_shabef(mod_d1)
        del_d1 = "".join(base_digits_dbbi[i] for i in range(91) if i not in zero_idx_1)
        try_add_shabef(del_d1)
    b15_d = "".join(base_digits_dbbi[PRIMES_24[k] - 1] for k in range(24) if col24[k] == "b")
    y9_d  = "".join(base_digits_dbbi[PRIMES_24[k] - 1] for k in range(24) if col24[k] == "y")
    try_add_shabef(b15_d)
    try_add_shabef(y9_d)
    try_add_shabef(y9_d + b15_d)
    try_add_shabef(b15_d + y9_d)

def build_ulam_even(N, start_r, start_c, dr_init, dc_init, turn_dir):
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    d_idx = dirs.index((dr_init, dc_init))
    r, c = start_r, start_c
    coords = []
    step_len = 1
    while len(coords) < N * N:
        for _ in range(2):
            dr, dc = dirs[d_idx]
            for _ in range(step_len):
                if 0 <= r < N and 0 <= c < N:
                    coords.append((r, c))
                    if len(coords) == N * N:
                        return coords
                r += dr
                c += dc
            d_idx = (d_idx + turn_dir) % 4
        step_len += 1
    return coords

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

for sr, sc in [(6, 6), (6, 7), (7, 6), (7, 7)]:
    for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        for tdir in (-1, 1):
            coords_196 = build_ulam_even(14, sr, sc, dr, dc, tdir)
            y_nums = [i + 1 for i, (r, c) in enumerate(coords_196) if GENESIS_LINES[r][c] == "y"]
            b_nums = [i + 1 for i, (r, c) in enumerate(coords_196) if GENESIS_LINES[r][c] == "b"]
            y_primes = [n for n in y_nums if is_prime(n)]
            b_primes = [n for n in b_nums if is_prime(n)]
            yb_s = "".join(str(n) for n in y_primes + b_primes)
            by_s = "".join(str(n) for n in b_primes + y_primes)
            all_p_sorted = "".join(str(n) for n in sorted(y_primes + b_primes))
            for cand in (yb_s, by_s, all_p_sorted):
                candidatos_exp10.add(cand)
                for t4 in ("yinyang", "86", "8686"):
                    candidatos_exp10.add(f"{cand}matrixsumlistlastwordsbeforearchichoice{t4}")

            seq_196 = "".join(GENESIS_LINES[r][c] for r, c in coords_196)
            chunks = [ck for ck in re.split(r"[by]+", seq_196) if ck]
            for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                toks = [ck.replace("0", z_sym).replace("1", o_sym) for ck in chunks]
                dec = decode_morse(toks)
                c_clean = dec.replace("?", "")
                if c_clean:
                    candidatos_exp10.add(c_clean)
                    candidatos_exp10.add(c_clean.lower())

            seq_45p = "".join(GENESIS_LINES[coords_196[n - 1][0]][coords_196[n - 1][1]] for n in range(1, 197) if is_prime(n))
            chunks_p = [ck for ck in re.split(r"[by]+", seq_45p) if ck]
            if len(chunks_p) >= 3:
                for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                    toks = [ck.replace("0", z_sym).replace("1", o_sym) for ck in chunks_p]
                    dec = decode_morse(toks)
                    c_clean = dec.replace("?", "")
                    if c_clean:
                        candidatos_exp10.add(c_clean)
                        candidatos_exp10.add(c_clean.lower())
                        for t4 in ("yinyang", "86", "8686"):
                            candidatos_exp10.add(f"{c_clean.lower()}matrixsumlistlastwordsbeforearchichoice{t4}")

candidatos_exp10 = sorted(list(set(c for c in candidatos_exp10 if c)))
print(f"[+] Total candidatos extraídos de Exp 10: {len(candidatos_exp10)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 10,
    "script_original": "experimento_10_veinticuatro_primos_colores.py",
    "total_candidatos": len(candidatos_exp10),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp10:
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

out_json = respuestas_dir / "exp_010_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 10 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
