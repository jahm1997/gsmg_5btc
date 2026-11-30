import hashlib, base64, json
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
}

# Line 1 alone
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
ORACLES["salph_line1"] = (raw_line1[8:16], raw_line1[16:])

# Line 2 alone (if applicable)
b64_line2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
raw_line2 = base64.b64decode(b64_line2)
ORACLES["salph_line2"] = (raw_line2[:8], raw_line2[8:]) # raw test

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_pw(pw_bytes, desc=""):
    for oname, (salt, ct) in ORACLES.items():
        if len(ct) % 16 != 0: continue
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            except: continue
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower() or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    return True
    return False

candidates = set()

# ==========================================
# PRUEBA A: Flujo Real Fase 1 (theflowerblossoms... -> enter -> ans)
# ==========================================
first_hints = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "The flower blossoms through what seems to be a concrete surface.",
    "The flower blossoms through what seems to be a concrete surface",
    "theflowerblossoms",
    # El hash oficial confirmado por Jrk en Telegram:
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
]

ans_list = [
    # Respuestas exactas de la Fase 1 / Fase 2:
    "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
    "choice is an illusion created between those with power and those without a very special dessert i wrote it myself",
    "http://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
    "https://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
    "choiceisanillusioncreatedbetweenthosewithpowerandthosewithout",
    "averyspecialdessertiwroteitmyself",
    "causality",
    "Causality",
    "theone",
    "The One",
    "the matrix has you",
    "thematrixhasyou",
    "jacquefresco",
    "ciao bella",
    "ciaobella",
    "thispassword",
    "selfgoodlucknever",
    "yourselfselfgoodlucknever",
    "2476",
    "51923711131723",
]

for fh in first_hints:
    h_fh = hashlib.sha256(fh.encode()).hexdigest()
    raw_h_fh = hashlib.sha256(fh.encode()).digest()
    
    # 1. First hint alone
    candidates.add((fh.encode(), f"fh_raw: {fh[:20]}"))
    candidates.add((h_fh.encode(), f"h(fh): {fh[:20]}"))
    candidates.add((raw_h_fh, f"raw_h(fh): {fh[:20]}"))
    
    for ans in ans_list:
        h_ans = hashlib.sha256(ans.encode()).hexdigest()
        raw_h_ans = hashlib.sha256(ans.encode()).digest()
        
        # Combinaciones directas con enter / \n / espacios
        candidates.add((f"{fh}\n{ans}".encode(), f"fh+\\n+ans"))
        candidates.add((f"{fh} {ans}".encode(), f"fh+space+ans"))
        candidates.add((f"{fh}{ans}".encode(), f"fh+ans"))
        candidates.add((f"{fh}enter{ans}".encode(), f"fh+enter+ans"))
        
        # shabef(fh) + shabef(ans)
        candidates.add((f"{h_fh}{h_ans}".encode(), f"h(fh)+h(ans)"))
        candidates.add((f"{h_fh}\n{h_ans}".encode(), f"h(fh)+\\n+h(ans)"))
        candidates.add((f"{h_fh} {h_ans}".encode(), f"h(fh)+space+h(ans)"))
        candidates.add((f"{h_fh}enter{h_ans}".encode(), f"h(fh)+enter+h(ans)"))
        
        # Hash del conjunto
        candidates.add((hashlib.sha256(f"{fh}\n{ans}".encode()).hexdigest().encode(), f"sha(fh+\\n+ans)"))
        candidates.add((hashlib.sha256(f"{fh}{ans}".encode()).hexdigest().encode(), f"sha(fh+ans)"))
        candidates.add((hashlib.sha256(f"{h_fh}{h_ans}".encode()).hexdigest().encode(), f"sha(h(fh)+h(ans))"))
        
        # XOR de los 32 bytes de ambos hashes
        xor_hash = bytes(a ^ b for a, b in zip(raw_h_fh, raw_h_ans))
        candidates.add((xor_hash, f"xor(h(fh), h(ans))"))
        candidates.add((xor_hash.hex().encode(), f"hex_xor(h(fh), h(ans))"))

# ==========================================
# PRUEBA B: Cifrado Trífido / Delastelle y Des-transposición de Trits
# ==========================================
dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))["faed"]

for name, s in [("dbbi", dbbi_str), ("faed", faed_str)]:
    # Extraer los 2 trits por cada carácter a..i
    trits = []
    for c in s:
        v = ord(c) - ord('a') # 0..8
        trits.extend([v // 3, v % 3])
    
    # Probar diferentes tamaños de bloque de periodo P en Trifid (P = 5, 7, 9, 10, 13, 14, 26, 27, len)
    alpha = "abcdefghijklmnopqrstuvwxyz "
    for P in [3, 5, 7, 9, 13, 14, 27, len(s)]:
        # Transposición de trits en bloques de periodo P
        # En Trifid, para un bloque de letras de longitud L, hay 3 filas de longitud L (total 3*L trits).
        # Aquí cada letra de la sopa dio 2 trits (total 2*L trits).
        # Si la fuente original eran N letras de texto claro: 3*N trits descompuestos.
        # Deshacer transposición horizontal -> vertical:
        L_trits = len(trits)
        # Dividir en 3 tercios
        if L_trits % 3 == 0:
            third = L_trits // 3
            t1, t2, t3 = trits[:third], trits[third:2*third], trits[2*third:]
            # Reconstruir letras de 3 trits
            plain_chars = []
            for i in range(third):
                val = t1[i]*9 + t2[i]*3 + t3[i]
                plain_chars.append(alpha[val % 27])
            pt_str = "".join(plain_chars)
            candidates.add((pt_str.encode(), f"trifid_full_{name}"))
            candidates.add((hashlib.sha256(pt_str.encode()).hexdigest().encode(), f"sha(trifid_full_{name})"))

print(f"Total candidates in Exp 217: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"Exp 217 finished. Total tested: {len(candidates)}, Hits: {hits}")

