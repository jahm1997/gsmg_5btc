#!/usr/bin/env python3
"""
Experimento 701 — Frente Doble:
1. Verificación determinista de faed con Keywords canónicas del autor en Tablero VIC (436 tokens).
2. Desdoblamiento determinista de dbbi (91 chars) con máscaras ternarias geométricas (r, c, colores Génesis).
3. Evaluación contra oráculos AES (salph_inner, p32_trailing, cosmic) y secp256k1 (Half, BetterHalf).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
line1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
block1_bytes = base64.b64decode(line1_b64)

aes_ops = 0
secp_ops = 0

def test_candidato(cand_str: str, label: str):
    global aes_ops, secp_ops
    if not cand_str:
        return
    c_bytes = cand_str.encode('utf-8')
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    h_raw = hashlib.sha256(c_bytes).digest()
    
    # Evaluar en SECP256K1
    if len(h_raw) == 32:
        secp_ops += 1
        is_m, w_id = check_secp256k1_privkey(h_raw)
        if is_m:
            print(f"\n[!!!] HIT SECP256K1 BILLETERA ENCONTRADA: {w_id} con {label}!")
            
    # Evaluar en AES
    for form in [c_bytes, h_hex]:
        for ct_target, name in [(ct_trail, "p32_trailing"), (ct_salph, "salphaseion"), (block1_bytes, "block1")]:
            for md_mode in ["sha256", "md5"]:
                aes_ops += 1
                res = evaluar_candidato_aes(ct_target, form, md=md_mode)
                if res and (res.get("es_valido_pkcs7") or res.get("racha", 0) >= 16):
                    print(f"\n[!] HIT AES en {name} ({md_mode}) con {label}: racha={res['racha']}, val={res['es_valido_pkcs7']}")

# ==============================================================================
# FRENTE 1: VERIFICACIÓN DETERMINISTA DE FAED CON TABLERO VIC Y KEYWORDS
# ==============================================================================
print("\n" + "="*70)
print("FRENTE 1: TABLERO VIC DE FAED CON KEYWORDS CANÓNICAS")
print("="*70)

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
assert len(faed) == 570

tokens_vic = []
idx = 0
n = len(faed)
while idx < n:
    ch = faed[idx]
    if ch in ('g', 'i'):
        tokens_vic.append(ch + faed[idx + 1])
        idx += 2
    else:
        tokens_vic.append(ch)
        idx += 1

print(f"Total tokens VIC de faed: {len(tokens_vic)}")
assert len(tokens_vic) == 436

# En el tablero VIC canónico con escapes 'g' e 'i':
# Top-row (7 símbolos de 1 letra): 'a', 'b', 'c', 'd', 'e', 'f', 'h'
# Frecuencias Top-Row en tokens_vic:
# 'e': 69, 'a': 54, 'c': 52, 'b': 49, 'd': 49, 'h': 58, 'f': 57 -> Total: 388 o similar
# Asignación de las 7 letras más comunes de inglés (ESTONIA / ETAOINS):
TOP_ROW_SYM = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
TOP_ROW_LETTERS = ['A', 'T', 'O', 'N', 'E', 'S', 'I'] # Anagrama ESTONIA

top_map = dict(zip(TOP_ROW_SYM, TOP_ROW_LETTERS))

ALL_LETTERS = [chr(c) for c in range(ord('A'), ord('Z') + 1)]
REMAINING_18 = [c for c in ALL_LETTERS if c not in TOP_ROW_LETTERS]

# 18 celdas de escape: 'g' + ('a'..'i') y 'i' + ('a'..'i')
ESCAPE_G = [f"g{c}" for c in "abcdefghi"]
ESCAPE_I = [f"i{c}" for c in "abcdefghi"]
ESCAPE_18_KEYS = ESCAPE_G + ESCAPE_I

KEYWORDS_CANONICAL = [
    "YOUWON", "DESK", "FUBCDORA", "LETHI", "LITHE", "MATRIXSUMLIST",
    "THISPASSWORD", "LASTWORDSBEFOREARCHICHOICE", "YELLOWBLUEPRIMES",
    "CLOSEFRIENDS", "SOVIET", "RABBIT", "FRESCO", "CAUSALITY",
    "BELLACIAO", "HALFINNEY", "THEONE", "NEO", "ZION", "GSMG"
]

def make_vic_table(keyword: str):
    kw_clean = []
    for ch in keyword.upper():
        if ch in REMAINING_18 and ch not in kw_clean:
            kw_clean.append(ch)
    rest = [ch for ch in REMAINING_18 if ch not in kw_clean]
    perm18 = kw_clean + rest
    
    table = dict(top_map)
    for k_token, letter in zip(ESCAPE_18_KEYS, perm18):
        table[k_token] = letter
    return table

ENGLISH_COMMON = {"THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "GO", "ME", "MAKE", "CAN", "LIKE", "TIME", "NO", "JUST", "HIM", "KNOW", "TAKE", "PEOPLE", "INTO", "YEAR", "YOUR", "GOOD", "SOME", "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "NOW", "LOOK", "ONLY", "COME", "ITS", "OVER", "THINK", "ALSO", "BACK", "AFTER", "USE", "TWO", "HOW", "OUR", "WORK", "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE", "DAY", "MOST", "US", "KEY", "KEYS", "HALF", "BITCOIN", "BTC", "SEED", "SEEDS", "DESK", "QUIT", "PRIVATE"}

best_faed_score = 0
best_faed_kw = ""
best_faed_text = ""

for kw in KEYWORDS_CANONICAL:
    tbl = make_vic_table(kw)
    decoded_chars = [tbl.get(tok, '?') for tok in tokens_vic]
    decoded_str = "".join(decoded_chars)
    
    found_words = [word for word in ENGLISH_COMMON if len(word) >= 3 and word in decoded_str]
    score = len(found_words)
    if score > best_faed_score:
        best_faed_score = score
        best_faed_kw = kw
        best_faed_text = decoded_str
        
    print(f"Keyword {kw:18} -> {score:2d} palabras: {found_words[:6]}")
    test_candidato(decoded_str, f"faed_vic_{kw}")

print(f"\nResultado faed VIC: Mejor keyword '{best_faed_kw}' con {best_faed_score} palabras.")
print(f"Muestra de texto decodificado:\n{best_faed_text[:120]}...\n")

# ==============================================================================
# FRENTE 2: DESDOBLAMIENTO MODULAR DETERMINISTA DE DBBI (91 CHARS)
# ==============================================================================
print("="*70)
print("FRENTE 2: DESDOBLAMIENTO GEOMÉTRICO MOD 3 DE DBBI CONTRA M91")
print("="*70)

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

coords_tril = []
for r in range(14):
    for c in range(14):
        if r > c:
            coords_tril.append((r, c))

masks_ternary = {
    "c%3": [c % 3 for r, c in coords_tril],
    "r%3": [r % 3 for r, c in coords_tril],
    "(r+c)%3": [(r + c) % 3 for r, c in coords_tril],
    "(r-c)%3": [(r - c) % 3 for r, c in coords_tril],
    "(r*c)%3": [(r * c) % 3 for r, c in coords_tril],
    "(r^c)%3": [(r ^ c) % 3 for r, c in coords_tril],
    "r_div_5": [(r // 5) % 3 for r, c in coords_tril],
    "c_div_5": [(c // 5) % 3 for r, c in coords_tril],
}

genesis_colors = {
    (1, 0): 1, (2, 0): 1, (2, 1): 1, (3, 0): 1, (3, 1): 1,
    (4, 2): 1, (5, 1): 1, (6, 0): 1, (7, 5): 1,
    (8, 1): 2, (9, 3): 2, (10, 4): 2, (11, 7): 2, (12, 8): 2, (13, 9): 2
}
masks_ternary["genesis_colors"] = [genesis_colors.get((r, c), 0) for r, c in coords_tril]

for m_name, m_vals in masks_ternary.items():
    res1 = []
    res2 = []
    for k in range(91):
        r, c = coords_tril[k]
        shift = m_vals[k] * 9
        v_dbbi = (ord(DBBI[k]) - ord('a')) + shift
        v_m91 = ord(M91[k]) - ord('A')
        ch1 = chr(ord('A') + ((v_dbbi - v_m91) % 26))
        ch2 = chr(ord('A') + ((v_m91 - v_dbbi) % 26))
        res1.append(ch1)
        res2.append(ch2)
        
    s1 = "".join(res1)
    s2 = "".join(res2)
    
    w1 = [w for w in ENGLISH_COMMON if len(w) >= 3 and w in s1]
    w2 = [w for w in ENGLISH_COMMON if len(w) >= 3 and w in s2]
    
    print(f"Máscara {m_name:15} | M1 (dbbi-M91): {len(w1):2d} palabras {w1[:4]} | {s1[:30]}...{s1[-15:]}")
    print(f"                 | M2 (M91-dbbi): {len(w2):2d} palabras {w2[:4]} | {s2[:30]}...{s2[-15:]}")
    
    test_candidato(s1, f"dbbi_m1_{m_name}")
    test_candidato(s2, f"dbbi_m2_{m_name}")

print(f"\n[+] Total operaciones AES evaluadas: {aes_ops}")
print(f"[+] Total operaciones SECP256K1 evaluadas: {secp_ops}")
print("[+] Ejecución completada.")
