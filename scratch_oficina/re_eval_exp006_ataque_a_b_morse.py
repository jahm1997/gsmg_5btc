# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada de Exp 6A y 6B (experimento_6a_ataque_a.py y experimento_6b_ataque_b_y_morse.py)
Bajo protocolo /strict-compliance:
- Oráculo calibrado: soporte simultáneo sha256 y md5.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas continuas >= 20 sin ratio destructivo.
- Registro completo de resultados en respuestas_re_evaluacion/exp_006_results.json
"""

import sys, os, hashlib, base64, re, json, binascii
from pathlib import Path
from itertools import product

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

# 2. Reconstrucción fiel de candidatos de Exp 6A y 6B
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

candidatos_exp6 = set()

# --- Candidatos Exp 6A ---
prime_letters = ['b', 'c', 'e', 'g']
base_map = {ch: str(i+1) for i, ch in enumerate("abcdefghi")}

def add_int_to_ascii(val: int):
    if val <= 0: return
    hx = hex(val)[2:]
    if len(hx) % 2 == 1: hx = "0" + hx
    try:
        raw = binascii.a2b_hex(hx)
        s_txt = raw.decode("latin1", errors="ignore")
        if s_txt:
            candidatos_exp6.add(s_txt)
            candidatos_exp6.add(s_txt.lower())
    except Exception:
        pass

for blk_name, blk_str in [
    ("dbbi_fwd", DBBI),
    ("dbbi_rev", DBBI[::-1]),
    ("faed_fwd", FAED),
    ("faed_rev", FAED[::-1]),
    ("dbbi_faed", DBBI + FAED),
    ("faed_dbbi", FAED + DBBI),
]:
    for actions in product(["keep", "zero", "del"], repeat=4):
        trans = dict(base_map)
        for p_ch, act in zip(prime_letters, actions):
            if act == "zero": trans[p_ch] = "0"
            elif act == "del": trans[p_ch] = ""
        d_str = "".join(trans[ch] for ch in blk_str)
        if not d_str or set(d_str) == {"0"}: continue
        candidatos_exp6.add(d_str)
        for base in (10, 9, 8, 6, 5):
            if all(int(ch) < base for ch in d_str):
                try:
                    add_int_to_ascii(int(d_str, base))
                except Exception:
                    pass

for sep_ch in ['a', 'd', 'i', 'c', 'h']:
    parts = [p for p in DBBI.split(sep_ch) if p]
    for part in parts:
        for actions in product(["keep", "zero", "del"], repeat=4):
            trans = dict(base_map)
            for p_ch, act in zip(prime_letters, actions):
                if act == "zero": trans[p_ch] = "0"
                elif act == "del": trans[p_ch] = ""
            d_str = "".join(trans[ch] for ch in part)
            if d_str and set(d_str) != {"0"}:
                try:
                    add_int_to_ascii(int(d_str, 10))
                except Exception:
                    pass

# --- Candidatos Exp 6B ---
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

T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"
for yy in ["86", "8686", "85186", "8685", "8586", "95101", "10195", "159", "915", "8615869", "8698615"]:
    candidatos_exp6.add(yy)
    for ybp in ["yellowblueprimes", "71791511671917233147103127", "72331471031277179151167191", "915", "159", "51923711131723"]:
        candidatos_exp6.add(f"{ybp}{T2}{T3}{yy}")
        candidatos_exp6.add(f"{ybp} {T2} {T3} {yy}")

VIC28_1 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC28_2 = "fubcdora/lethingkymvpszjqwx."
for v28 in [VIC28_1, VIC28_2]:
    r0, r1 = v28[:14], v28[14:]
    col_read = "".join(r0[c] + r1[c] for c in range(14))
    snake_read = r0 + r1[::-1]
    for s_cand in [v28, col_read, snake_read, col_read.replace(".", "").replace("/", "")]:
        candidatos_exp6.add(s_cand)
        candidatos_exp6.add(s_cand.lower())

p32_phrases = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "raisingthestakeswithoutextrachancesofwinningafubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "fubcdkingoraclequeenthingkymvps",
    "fubcdoracletingkymvps",
    "fubcdora.lethingkymvps.jqzxw",
    "fubcdora/lethingkymvpszjqwx.",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf",
    "ciaobellao",
    "ciaobella",
    "thematrixhasyou",
    "1141",
    "14",
]
for ph in p32_phrases:
    candidatos_exp6.add(ph)
    candidatos_exp6.add(ph.lower())
    candidatos_exp6.add(ph.upper())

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

def decode_morse_tokens(tokens):
    return "".join(MORSE_TO_CHAR.get(t, "?") for t in tokens if t)

# Lecturas lineales de Genesis
line_rows = "".join(GENESIS_LINES)
line_snake = "".join(r if i % 2 == 0 else r[::-1] for i, r in enumerate(GENESIS_LINES))
line_cols = "".join("".join(GENESIS_LINES[r][c] for r in range(14)) for c in range(14))

def get_spiral_line(lines):
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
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
    return "".join(lines[r][c] for r, c in coords)

line_spiral = get_spiral_line(GENESIS_LINES)

for line_name, line_s in [("rows", line_rows), ("snake", line_snake), ("cols", line_cols), ("spiral", line_spiral)]:
    for dot_ch, dash_ch in [("0", "1"), ("1", "0")]:
        tokens = []
        cur = []
        for ch in line_s:
            if ch == dot_ch: cur.append(".")
            elif ch == dash_ch: cur.append("-")
            elif ch in ("b", "y", "f"):
                if cur:
                    tokens.append("".join(cur))
                    cur = []
        if cur: tokens.append("".join(cur))
        m_dec = decode_morse_tokens(tokens)
        if m_dec and "?" not in m_dec[:6]:
            candidatos_exp6.add(m_dec)
            candidatos_exp6.add(m_dec.lower())

candidatos_exp6 = sorted(list(set(c for c in candidatos_exp6 if c)))
print(f"[+] Total candidatos extraídos de Exp 6A y 6B: {len(candidatos_exp6)}")

# 3. Evaluación exhaustiva contra los 3 candados
respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

resultados = {
    "exp_id": "6A_6B",
    "scripts_originales": ["experimento_6a_ataque_a.py", "experimento_6b_ataque_b_y_morse.py"],
    "total_candidatos": len(candidatos_exp6),
    "total_evaluaciones": 0,
    "hits_secp256k1": [],
    "hits_texto_racha": [],
    "padding_validos": [],
    "anomalias": []
}

total_evals = 0

for cand_str in candidatos_exp6:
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

out_json = respuestas_dir / "exp_006_results.json"
out_json.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"\n[+] Re-evaluación Exp 6A y 6B Finalizada:")
print(f"    - Evaluaciones ejecutadas: {total_evals}")
print(f"    - Hits SECP256K1: {len(resultados['hits_secp256k1'])}")
print(f"    - Hits Texto Racha >= 20: {len(resultados['hits_texto_racha'])}")
print(f"    - Paddings PKCS#7 válidos (estocásticos): {len(resultados['padding_validos'])}")
print(f"    - Guardado en: {out_json}")
