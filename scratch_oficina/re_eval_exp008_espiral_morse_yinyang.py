# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 8 (experimento_8_espiral_morse_yinyang.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_008_results.json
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

# 2. Reconstrucción fiel de candidatos de Exp 8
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

ULAM_SEGMENTS_EXCLUSIVE = [
    [1], [2], [3, 4], [5, 6], [7, 8, 9], [10, 11, 12],
    [13, 14, 15, 16], [17, 18, 19, 20],
    [21, 22, 23, 24, 25], [26, 27, 28, 29, 30],
    [31, 32, 33, 34, 35, 36], [37, 38, 39, 40, 41, 42],
    [43, 44, 45, 46, 47, 48, 49]
]

PREDICATES_49 = {
    "prime": lambda n: is_prime(n),
    "prime_or_1": lambda n: n == 1 or is_prime(n),
    "coprime_49": lambda n: math.gcd(n, 49) == 1,
    "coprime_91": lambda n: math.gcd(n, 91) == 1,
    "coprime_30": lambda n: math.gcd(n, 30) == 1,
    "coprime_210": lambda n: math.gcd(n, 210) == 1,
    "coprime_570": lambda n: math.gcd(n, 570) == 1,
}

candidatos_exp8 = set()

def add_morse(dec: str):
    if not dec: return
    clean = dec.replace("?", "")
    if len(clean) >= 3:
        candidatos_exp8.add(clean)
        candidatos_exp8.add(clean.lower())

for pname, pred in PREDICATES_49.items():
    for t_sym, f_sym in [(".", "-"), ("-", ".")]:
        seg_toks = ["".join(t_sym if pred(n) else f_sym for n in seg) for seg in ULAM_SEGMENTS_EXCLUSIVE]
        add_morse(decode_morse(seg_toks))
        add_morse(decode_morse(seg_toks[:10]))

MODULI = [6, 10, 14, 15, 21, 30, 35, 42, 49, 70, 77, 91, 105, 196, 210, 570]
for M in MODULI:
    def classify_n(n, mod=M):
        if is_prime(n): return 0
        elif math.gcd(n, mod) == 1: return 1
        else: return 2

    for seq_name, num_seq in [
        ("spiral_1_49", list(range(1, 50))),
        ("spiral_49_1", list(range(49, 0, -1))),
        ("ulam7_rows", [n for row in ULAM_7x7 for n in row]),
        ("ulam7_cols", [ULAM_7x7[r][c] for c in range(7) for r in range(7)]),
        ("spiral_1_91", list(range(1, 92))),
        ("spiral_1_196", list(range(1, 197))),
    ]:
        classes = [classify_n(n) for n in num_seq]
        for perm in permutations([".", "-", " "]):
            morse_str = "".join(perm[c] for c in classes)
            tokens = [t for t in morse_str.split(" ") if t]
            if tokens:
                dec = decode_morse(tokens)
                if len(dec.replace("?", "")) >= 4:
                    add_morse(dec)

K_ROWS = "58765643787767"
K_COLS = "78597535657667"
W86_ROWS = "74677689546665"
W86_COLS = "64646797774775"
W85_ROWS = "74677688546665"
W85_COLS = "64645797774775"

YIN_YANG_KEYS_DIGITS = {
    "K_ROWS": [int(c) for c in K_ROWS],
    "K_COLS": [int(c) for c in K_COLS],
    "W86_ROWS": [int(c) for c in W86_ROWS],
    "W86_COLS": [int(c) for c in W86_COLS],
    "W85_ROWS": [int(c) for c in W85_ROWS],
    "W85_COLS": [int(c) for c in W85_COLS],
    "K_FULL28": [int(c) for c in K_ROWS + K_COLS],
    "W86_FULL28": [int(c) for c in W86_ROWS + W86_COLS],
    "KW_ROWS28": [int(c) for c in K_ROWS + W86_ROWS],
    "KW_COLS28": [int(c) for c in K_COLS + W86_COLS],
    "KW_FULL56": [int(c) for c in K_ROWS + K_COLS + W86_ROWS + W86_COLS],
    "ULAM_PRIMES": [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47],
    "COPRIMES_91": [n for n in range(1, 92) if math.gcd(n, 91) == 1],
}

def shabef_decode(digits):
    s = "".join(str(d) for d in digits)
    if not s or int(s) == 0: return b""
    val = int(s)
    h = hex(val)[2:]
    if len(h) % 2 == 1: h = "0" + h
    try:
        return bytes.fromhex(h)
    except Exception:
        return b""

def add_check_bytes(raw: bytes):
    if not raw: return
    try:
        txt = raw.decode("latin1", errors="ignore")
        if len(txt) >= 4:
            candidatos_exp8.add(txt)
            candidatos_exp8.add(txt.lower())
    except Exception:
        pass

for bname, blk in [("dbbi", DBBI), ("faed", FAED)]:
    c_vals = [ord(ch) - ord("a") + 1 for ch in blk]
    for kname, key in YIN_YANG_KEYS_DIGITS.items():
        klen = len(key)
        ops = {
            "sub_mod9_1_9": [((c - key[i % klen] - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "add_mod9_1_9": [((c + key[i % klen] - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "beau_mod9_1_9": [((key[i % klen] - c - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "sub_mod9_0_8": [(c - key[i % klen]) % 9 for i, c in enumerate(c_vals)],
            "add_mod9_0_8": [(c + key[i % klen]) % 9 for i, c in enumerate(c_vals)],
            "sub_mod10": [(c - key[i % klen]) % 10 for i, c in enumerate(c_vals)],
            "add_mod10": [(c + key[i % klen]) % 10 for i, c in enumerate(c_vals)],
            "beau_mod10": [(key[i % klen] - c) % 10 for i, c in enumerate(c_vals)],
            "xor_mod10": [(c ^ key[i % klen]) % 10 for i, c in enumerate(c_vals)],
        }
        for op_name, out_digits in ops.items():
            add_check_bytes(shabef_decode(out_digits))
            if all(0 <= d < 9 for d in out_digits):
                val9 = 0
                for d in out_digits: val9 = val9 * 9 + d
                h9 = hex(val9)[2:]
                if len(h9) % 2 == 1: h9 = "0" + h9
                try:
                    add_check_bytes(bytes.fromhex(h9))
                except Exception:
                    pass

# Cruce con receta cósmica
T2_LIST = ["matrixsumlist", K_ROWS + K_COLS]
T3_LIST = ["lastwordsbeforearchichoice", "theone"]
T4_LIST = ["yinyang", "86", "8686"]
clean_morse = [c for c in candidatos_exp8 if 3 <= len(c) <= 25][:80]
for mc in clean_morse:
    for t2 in T2_LIST:
        for t3 in T3_LIST:
            for t4 in T4_LIST:
                candidatos_exp8.add(f"{mc}{t2}{t3}{t4}")
                candidatos_exp8.add(f"yellowblueprimes{t2}{t3}{mc}")

candidatos_exp8 = sorted(list(set(c for c in candidatos_exp8 if c)))
print(f"[+] Total candidatos extraídos de Exp 8: {len(candidatos_exp8)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": 8,
    "script_original": "experimento_8_espiral_morse_yinyang.py",
    "total_candidatos": len(candidatos_exp8),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp8:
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

out_json = respuestas_dir / "exp_008_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 8 Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
