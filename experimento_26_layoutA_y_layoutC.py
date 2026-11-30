"""
Experimento 26: Layout A (Corte DEL gebebbg / 84 chars) + Layout C (Hill-Climbing n-gramas sobre 54 tokens)
"""
import string
import random
import math
import base64
import hashlib
from collections import Counter
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print(f"DBBI len: {len(DBBI)}")

# 1. Analizar los 13 bloques de 7 caracteres de DBBI
blocks_7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
for idx, b in enumerate(blocks_7):
    print(f"Block {idx:2d}: {b}")

# Bloque 4: gebebbg (indices 28..35) -> todo primos {g,e,b,e,b,b,g} = {7,5,2,5,2,2,7} = 1111111 = 127 = DEL!
# Si aplicamos DEL (borrar el bloque 4):
dbbi_no_b4 = DBBI[:28] + DBBI[35:]
print(f"DBBI sin bloque 4 (DEL/127): len={len(dbbi_no_b4)}, str={dbbi_no_b4}")

# Tokenizar dbbi_no_b4 con primos {2, 3, 5, 7}
digits_84 = [ord(c) - ord('a') + 1 for c in dbbi_no_b4]
S = {2, 3, 5, 7}
tokens_84 = []
i = 0
while i < len(digits_84):
    d = digits_84[i]
    if d in S and i + 1 < len(digits_84):
        tokens_84.append(d * 10 + digits_84[i + 1])
        i += 2
    else:
        tokens_84.append(d)
        i += 1

print(f"Tokens de dbbi sin bloque 4: count={len(tokens_84)}, unicos={len(set(tokens_84))}")
print(f"Tokens: {tokens_84}")
print(f"Unicos: {sorted(set(tokens_84))}")

# 2. Oraculos para probar claves
def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
COS_SALT, COS_CT     = load_blob("ct_cosmic.txt")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def check_dec(key: bytes, iv: bytes, ct: bytes) -> bytes | None:
    dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    last = dec.update(ct[-32:]) + dec.finalize()
    pad = last[-1]
    if not (1 <= pad <= 16) or last[-pad:] != bytes([pad]) * pad:
        return None
    full = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    pt = (full.update(ct) + full.finalize())[:-pad]
    if not pt:
        return None
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.80 or b"Salted__" in pt:
        return pt
    return None

def test_key(cand: str | bytes, desc: str):
    if isinstance(cand, str):
        pw = cand.encode()
    else:
        pw = cand
    h1 = hashlib.sha256(pw).hexdigest().encode()
    h2 = hashlib.sha256(h1).hexdigest().encode()
    for p in (pw, h1, h2):
        for name, salt, ct in [("SALPH", SALPH_SALT, SALPH_CT), ("COSMIC", COS_SALT, COS_CT)]:
            k, iv = evp_sha256(p, salt)
            res = check_dec(k, iv, ct)
            if res:
                print(f"[¡¡¡HIT EN {name}!!!] ({desc}): {res}")
                return True
    return False

# 3. Hill-Climbing / Monosubstitution Solver sobre los 54 tokens
# Ciphertext pattern:
tokens_orig = []
digits_all = [ord(c) - ord('a') + 1 for c in DBBI]
i = 0
while i < len(digits_all):
    d = digits_all[i]
    if d in S and i + 1 < len(digits_all):
        tokens_orig.append(d * 10 + digits_all[i + 1])
        i += 2
    else:
        tokens_orig.append(d)
        i += 1

uniq_tokens = list(dict.fromkeys(tokens_orig)) # 26 simbolos
token_to_sym = {t: chr(ord('A') + idx) for idx, t in enumerate(uniq_tokens)}
cipher_54 = "".join(token_to_sym[t] for t in tokens_orig)
print(f"Cipher 54: {cipher_54}")

# Cargar o crear un modelo simple de n-gramas en inglés para score
# Frecuencias de digramas y trigramas comunes en inglés:
COMMON_WORDS = ["THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "GO", "ME", "SALVATION", "SOUL", "LORD", "LIFE", "FREE", "WILL", "PRIME", "DOOR", "KEY", "YIN", "YANG", "ROSE", "WHITE", "RED", "BLUE", "YELLOW"]
BIGRAMS = Counter({
    "TH": 38, "HE": 35, "IN": 28, "ER": 23, "AN": 21, "RE": 20, "ND": 19, "ON": 18, "EN": 17,
    "AT": 16, "OU": 16, "ED": 15, "HA": 14, "TO": 14, "OR": 14, "IT": 13, "IS": 13, "HI": 13,
    "ES": 13, "NG": 12, "AL": 11, "TE": 11, "SE": 10, "AR": 10, "ST": 10, "ME": 9, "SA": 9,
    "TI": 9, "WA": 9, "NE": 8, "CO": 8, "VE": 8, "RO": 8, "LL": 8, "EE": 8, "SS": 7, "TT": 7
})
TRIGRAMS = Counter({
    "THE": 100, "AND": 80, "ING": 70, "HER": 60, "HAT": 55, "HIS": 50, "THA": 45, "ERE": 45,
    "FOR": 40, "ENT": 40, "ION": 38, "TER": 35, "WAS": 35, "YOU": 35, "ITH": 32, "VER": 32,
    "ALL": 30, "WIT": 30, "THI": 30, "TIO": 30
})

def score_text(txt: str) -> float:
    sc = 0.0
    for i in range(len(txt) - 1):
        bg = txt[i:i+2]
        sc += BIGRAMS.get(bg, -2.0)
    for i in range(len(txt) - 2):
        tg = txt[i:i+3]
        sc += TRIGRAMS.get(tg, -5.0)
    for w in COMMON_WORDS:
        if w in txt:
            sc += len(w) * 30.0
    return sc

def decode_with_map(ct: str, key_map: dict) -> str:
    return "".join(key_map[c] for c in ct)

print("\n--- Ejecutando Hill-Climbing sobre los 54 tokens (50 reinicios) ---")
best_overall_score = -999999
best_overall_text = ""
letters = list(string.ascii_uppercase)

for restart in range(50):
    shuffled = letters.copy()
    random.shuffle(shuffled)
    current_key = {chr(ord('A') + i): shuffled[i] for i in range(26)}
    current_text = decode_with_map(cipher_54, current_key)
    current_score = score_text(current_text)
    
    improved = True
    iterations = 0
    while improved and iterations < 1000:
        improved = False
        iterations += 1
        a, b = random.sample(letters, 2)
        # Swap
        current_key[a], current_key[b] = current_key[b], current_key[a]
        cand_text = decode_with_map(cipher_54, current_key)
        cand_score = score_text(cand_text)
        if cand_score > current_score:
            current_score = cand_score
            current_text = cand_text
            improved = True
        else:
            # Revert swap
            current_key[a], current_key[b] = current_key[b], current_key[a]
            
    if current_score > best_overall_score:
        best_overall_score = current_score
        best_overall_text = current_text
        print(f"R{restart:02d}: Score={best_overall_score:.1f} -> {best_overall_text}")
        test_key(best_overall_text.lower(), f"hillclimb_R{restart}")

print(f"\nMejor texto encontrado: {best_overall_text} (Score: {best_overall_score})")

# 4. Probar mapeos deterministas con los 84 caracteres (sin el bloque DEL)
print("\n--- Probando Layout A con 84 caracteres (sin bloque gebebbg) ---")
uniq_84 = sorted(set(tokens_84))
print(f"Tokens unicos en 84: {len(uniq_84)}")
# Mapeos al alfabeto ingles y alfabetos keyed
KEYWORDS = ["salvation", "salphaseion", "fubcdoralethingkymvpsjqzxw", "thematrixhasyou", "whiterabbit", "rosesarewhitebutoftenred", "yellowhasanumberandsodoesblue", "rabbitsnest"]

for kw in KEYWORDS:
    clean_kw = "".join(dict.fromkeys(c for c in kw.lower() if c in string.ascii_lowercase))
    rest = "".join(c for c in string.ascii_lowercase if c not in clean_kw)
    full_alpha = clean_kw + rest
    
    # Si mapeamos por orden numerico los tokens que aparecen:
    mp_84 = {t: full_alpha[idx % 26] for idx, t in enumerate(uniq_84)}
    txt_84 = "".join(mp_84[t] for t in tokens_84)
    test_key(txt_84, f"layoutA_{kw}_num")
    test_key(txt_84[::-1], f"layoutA_{kw}_num_rev")

print("\nFin de Experimento 26.")

