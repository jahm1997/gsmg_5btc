import sys
import json
from pathlib import Path

BASE_DIR = Path("puzzles/gsmg_5btc")
sys.path.insert(0, str(BASE_DIR))
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import score_qg, load_quadgrams

QG, QG_FLOOR = load_quadgrams()

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    faed = json.load(f)["faed"]

tokens = []
i = 0
while i < len(faed):
    c = faed[i]
    if c in ('g', 'i'):
        tokens.append(c + faed[i+1])
        i += 2
    else:
        tokens.append(c)
        i += 1

row0 = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row_g = ['ga', 'gb', 'gc', 'gd', 'ge', 'gf', 'gg', 'gh', 'gi']
row_i = ['ia', 'ib', 'ic', 'id', 'ie', 'if', 'ig', 'ih', 'ii']
board_cells = row0 + row_g + row_i

# Comprehensive GSMG keyword list
candidates = [
    'SENORITA', 'ATONESIR', 'SNEGOPAD', 'SALVATION', 'SALPHASEION', 'SALPHATION',
    'THEMATRIXHASYOU', 'CAUSALITY', 'JACQUEFRESCO', 'THESEEDISPLANTED', 'THEWHITEBIT',
    'WHITE RABBIT', 'RABBIT', 'BIT', 'YIN', 'YANG', 'YINYANG', 'CIAOBELLAO',
    'FUBCDORA', 'FUBCD', 'ORACLE', 'THINGKY', 'MVPS', 'JQZXW', 'FUBCDORALETHINGKYMVPSJQZXW',
    'RAISINGTHESTAKES', 'SADBOARD', 'HALFANDBETTERHALF', 'LUCY', 'HALF', 'LUNA',
    'ARCHITECT', 'THISPASSWORD', 'ENTER', 'YELLOWBLUEPRIMES', 'MATRIXSUMLIST',
    'KONINGIN', 'SCHAAKMAT', 'VERLOSSING', 'SLEUTEL', 'HETZAADISGEPLANT'
]

print("Testing 100% deterministic keyword layouts (ZERO free variables)...")
best_kw = None
best_score = -999.0
best_text = ""

for kw in candidates:
    clean = []
    for ch in kw.upper().replace('J', 'I'):
        if ch.isalpha() and ch not in clean:
            clean.append(ch)
    for ch in 'ABCDEFGHIKLMNOPQRSTUVWXYZ':
        if ch not in clean:
            clean.append(ch)
    alpha25 = ''.join(clean)
    
    # 1. Row-major fill
    map1 = {board_cells[idx]: alpha25[idx] for idx in range(25)}
    t1 = ''.join(map1[t] for t in tokens)
    s1 = score_qg(t1, QG, QG_FLOOR)
    if s1 > best_score:
        best_score = s1
        best_kw = (kw, 'row-major')
        best_text = t1
        
    # 2. Keyed row 0, alphabetical rest
    if len(clean) >= 7:
        r0 = clean[:7]
        rem = [c for c in alpha25 if c not in r0]
        alpha_layout2 = r0 + rem
        map2 = {board_cells[idx]: alpha_layout2[idx] for idx in range(25)}
        t2 = ''.join(map2[t] for t in tokens)
        s2 = score_qg(t2, QG, QG_FLOOR)
        if s2 > best_score:
            best_score = s2
            best_kw = (kw, 'r0_keyed')
            best_text = t2

print(f"Best deterministic keyword: {best_kw} | Score: {best_score:.3f}")
print("Sample text:", best_text[:70])

# Check what random text QG score is vs English
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import VIC149, decode_vic_digits, VIC_TABLE_32
m91_english = decode_vic_digits(VIC149, VIC_TABLE_32)
print("Score of real English (M91):", score_qg(m91_english, QG, QG_FLOOR))
print("Score of best deterministic faed:", best_score)
