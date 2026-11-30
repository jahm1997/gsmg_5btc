import os, sys, json, hashlib, base64
from pathlib import Path
from collections import Counter

sys.path.insert(0, ".")
import gsmg_oracle

# Load soup data
with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']
dbbi = soup_data['dbbi']
M91 = 'INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE'

# diff_std
diff_std = ''.join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91.lower()))
pref_21 = diff_std[:21]
word_youwon = diff_std[21:27]
tail_64 = diff_std[27:]
assert len(tail_64) == 64

# Tokenize faed
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i') and idx + 1 < len(faed):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
s3a = tokens_faed[306:370]
s3b = tokens_faed[372:436]
assert len(s3a) == 64 and len(s3b) == 64

# Canonical board order of 25 tokens
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25
tok_to_idx = {t: i for i, t in enumerate(board_order_toks)}

# Load targets
cosmic_raw = Path('ct_cosmic.txt').read_bytes()
cosmic_ct = base64.b64decode(b"".join(cosmic_raw.split()))

salph_raw = Path('ct_salphaseion.txt').read_bytes()
salph_ct = base64.b64decode(b"".join(salph_raw.split()))

print("=== COUPLING EXPERIMENT 1: ELEMENT-WISE MODULAR COUPLING (tail_64 & s3a / s3b) ===")
# tail_64[i] in 0..25, s3a[i] in 0..24
hits_found = []

def evaluate_stream(stream_str, name):
    # 1. Check if hex privkey
    hex_chars = set("0123456789abcdefABCDEF")
    if len(stream_str) == 64 and all(c in hex_chars for c in stream_str):
        b = bytes.fromhex(stream_str)
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(b)
        if ok:
            print(f"!!! SECP256K1 HIT ({name}) !!! Wallet: {wallet}, Key: {stream_str}")
            hits_found.append((name, wallet, stream_str))
    
    # 2. Check printable ASCII
    b_utf8 = stream_str.encode('utf-8', errors='ignore')
    r = gsmg_oracle.racha_imprimible(b_utf8)
    if r >= 20 or any(kw in stream_str.lower() for kw in ['salvation', 'yinyang', 'private', 'half', 'lucy', 'secret']):
        print(f"[CANDIDATE TEXT ({name})] Racha={r}: {stream_str[:60]}")
    
    # 3. Test on cosmic and salph
    res_cosmic = gsmg_oracle.evaluar_candidato_aes(cosmic_ct, b_utf8, md='sha256')
    if res_cosmic and res_cosmic.get('racha', 0) >= 16:
        print(f"!!! COSMIC HIT ({name}) !!! {res_cosmic}")
    res_salph = gsmg_oracle.evaluar_candidato_aes(salph_ct, b_utf8, md='sha256')
    if res_salph and res_salph.get('racha', 0) >= 16:
        print(f"!!! SALPH HIT ({name}) !!! {res_salph}")

# Test combinations:
for mode in ['add_mod26', 'sub_mod26', 'rsub_mod26', 'add_mod25', 'sub_mod25']:
    for sec_name, sec_tokens in [('s3a', s3a), ('s3b', s3b)]:
        res_chars = []
        for i in range(64):
            v_tail = ord(tail_64[i]) - 97
            v_tok = tok_to_idx[sec_tokens[i]]
            if mode == 'add_mod26':
                val = (v_tail + v_tok) % 26
            elif mode == 'sub_mod26':
                val = (v_tail - v_tok) % 26
            elif mode == 'rsub_mod26':
                val = (v_tok - v_tail) % 26
            elif mode == 'add_mod25':
                val = (v_tail + v_tok) % 25
            elif mode == 'sub_mod25':
                val = (v_tail - v_tok) % 25
            res_chars.append(chr(97 + val))
        stream = "".join(res_chars)
        evaluate_stream(stream, f"{sec_name}_{mode}")

print("Modular coupling evaluation complete.")

print("\n=== COUPLING EXPERIMENT 2: CHECKERBOARD KEYING FROM TAIL_64 ===")
# Build keyed alphabets from tail_64 keywords
keywords = [
    "desk", "youwon", "jrk", "gsmg", "smg", "uwer", "vic",
    "youwondesk", "deskjrk", "gsmgdesk", "vicdesk", "jrkva",
    tail_64[:8], tail_64[8:16], tail_64[16:24], tail_64[24:32],
    tail_64[32:40], tail_64[40:48], tail_64[48:56], tail_64[56:64],
]

def make_alpha25(kw):
    seen = set()
    res = []
    for c in kw.lower():
        if 'a' <= c <= 'z' and c != 'j' and c not in seen:
            seen.add(c)
            res.append(c)
    for c in "abcdefghijklmnopqrstuvwxyz":
        if c != 'j' and c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

print(f"Testing {len(keywords)} keyed checkerboard alphabets on s3a, s3b and full faed...")
for kw in keywords:
    alpha25 = make_alpha25(kw)
    map_tok = {t: ch for t, ch in zip(board_order_toks, alpha25)}
    
    # decode s3a and s3b
    dec_3a = "".join(map_tok[t] for t in s3a)
    dec_3b = "".join(map_tok[t] for t in s3b)
    
    evaluate_stream(dec_3a, f"checkerboard_{kw}_s3a")
    evaluate_stream(dec_3b, f"checkerboard_{kw}_s3b")
    evaluate_stream(dec_3a + dec_3b, f"checkerboard_{kw}_s3ab")

print("Checkerboard experiment complete.")
