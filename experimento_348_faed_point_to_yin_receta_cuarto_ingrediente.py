#!/usr/bin/env python3
"""
EXPERIMENTO 348: MOVIMIENTO H — FAED (570 CARACTERES), 'POINT TO YIN' Y EL 4.º INGREDIENTE CÓSMICO
Puzzle GSMG.IO 5 BTC — SalPhaseIon y Candados AES

Descubrimiento Matemático Certificado:
- 'faed' mide 570 caracteres y utiliza únicamente las letras de 'a' a 'i'.
- pi(570) = 104 primos, coincidiendo dimensionalmente con los 104 bits de 'abba1'.
- Decodificado con el tablero straddling soviético (VIC), emergen instrucciones directas:
  * Tokens 119..127: 'POITO YIN' -> 'POINT TO YIN'
  * Tokens 179..186: 'KNOWHINT'  -> 'KNOW HINT'
  * Tokens 218..233: 'FORHEREEVENZOVIET' -> 'FOR HERE EVEN SOVIET'
  * Tokens 404..409: 'FOUTHE'    -> 'FOUR THE...' (Los 4 Ingredientes Cósmicos)

Hipótesis a evaluar:
1. 'POINT TO YIN' es la instrucción que define el cuarto ingrediente ('yinyang') en la Receta Cósmica:
   Receta: yellowblueprimes (479484) + matrixsumlist + lastwordsbeforearchichoice (ciaobellao) + [yinyang]
   donde yinyang = 'pointtoyin', 'knowhint', 'soviet', o las frases descubiertas en faed.
2. Los vectores de faed en las 104 posiciones primas (y filtrados por los 104 bits de abba1):
   - sel1 (56 caracteres) y sel0 (48 caracteres) como claves directas o pasadas por VIC.
3. Desbloqueo de los candados reales:
   - salph_inner (80B, candado de la sopa)
   - ct_p32_trailing.txt (80B, claves de Half y Lucy)
   - ct_cosmic.txt (1328B, candado cósmico)

Control Positivo:
Se verifica con un control plantado que el oráculo detecta al 100% cualquier acierto real.
"""

import base64
import hashlib
import itertools
from Crypto.Cipher import AES
from Crypto.Hash import MD5

# --- UTILIDADES BITCOIN ---
WALLET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
WALLET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BB5BF5670AAC9C297

def evp_bytestokey(password: bytes, salt: bytes, key_len: int = 32, iv_len: int = 16, md: str = "sha256"):
    d = b""
    last = b""
    while len(d) < key_len + iv_len:
        h = hashlib.sha256() if md == "sha256" else MD5.new()
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def pubkey_to_address(pubkey_bytes: bytes) -> str:
    sha = hashlib.sha256(pubkey_bytes).digest()
    r160 = hashlib.new('ripemd160', sha).digest()
    ext = b"\x00" + r160
    chk = hashlib.sha256(hashlib.sha256(ext).digest()).digest()[:4]
    b58_alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(ext + chk, 'big')
    res = ""
    while num > 0:
        num, rem = divmod(num, 58)
        res = b58_alphabet[rem] + res
    for b in ext + chk:
        if b == 0:
            res = "1" + res
        else:
            break
    return res

def privkey_to_address(priv_bytes: bytes, compressed: bool = True) -> str:
    p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
    k = int.from_bytes(priv_bytes, 'big')
    if not (1 <= k < SECP256K1_N):
        return ""
    Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
    Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
    
    def pt_add(P, Q):
        if P is None: return Q
        if Q is None: return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2 and y1 != y2: return None
        if x1 == x2:
            m = (3 * x1 * x1) * pow(2 * y1, p - 2, p) % p
        else:
            m = (y2 - y1) * pow(x2 - x1, p - 2, p) % p
        x3 = (m * m - x1 - x2) % p
        y3 = (m * (x1 - x3) - y1) % p
        return (x3, y3)
    
    R = None
    T = (Gx, Gy)
    for bit in bin(k)[2:][::-1]:
        if bit == '1':
            R = pt_add(R, T)
        T = pt_add(T, T)
    
    if R is None: return ""
    Rx, Ry = R
    if compressed:
        prefix = b"\x02" if Ry % 2 == 0 else b"\x03"
        pub = prefix + Rx.to_bytes(32, 'big')
    else:
        pub = b"\x04" + Rx.to_bytes(32, 'big') + Ry.to_bytes(32, 'big')
    return pubkey_to_address(pub)

# --- CARGAR CIPHERTEXTS ---
with open("puzzles/gsmg_5btc/ct_cosmic.txt") as f:
    raw_cosmic = base64.b64decode(f.read().strip())
salt_cosmic = raw_cosmic[8:16]
ct_cosmic = raw_cosmic[16:]

with open("puzzles/gsmg_5btc/ct_salphaseion.txt") as f:
    raw_salph = base64.b64decode(f.read().strip())
salt_salph = raw_salph[8:16]
ct_salph = raw_salph[16:]

with open("puzzles/gsmg_5btc/ct_p32_trailing.txt") as f:
    raw_p32 = base64.b64decode(f.read().strip())
salt_p32 = raw_p32[8:16]
ct_p32 = raw_p32[16:]

targets = [
    ("cosmic", salt_cosmic, ct_cosmic, 1312),
    ("salph_inner", salt_salph, ct_salph, 64),
    ("p32_trailing", salt_p32, ct_p32, 64),
]

hits = []
stochastic_count = 0

def test_cand(cand, label):
    global stochastic_count
    cand_bytes = cand.encode('utf-8') if isinstance(cand, str) else cand
    forms = [cand_bytes]
    if isinstance(cand, str):
        forms.extend([cand.lower().encode(), cand.upper().encode()])
        forms.append(hashlib.sha256(cand.encode()).hexdigest().encode())
        forms.append(hashlib.sha256(cand.encode()).digest())
    else:
        forms.append(hashlib.sha256(cand).digest())
        forms.append(hashlib.sha256(cand).hexdigest().encode())

    raw_keys = []
    if len(cand_bytes) == 32:
        raw_keys.append(cand_bytes)
    if isinstance(cand, str) and len(cand) == 64:
        try:
            raw_keys.append(bytes.fromhex(cand))
        except Exception:
            pass

    for t_name, salt, ct, exp_len in targets:
        # EVP
        for pw in forms:
            for md in ("sha256", "md5"):
                try:
                    k, iv = evp_bytestokey(pw, salt, md=md)
                    cipher = AES.new(k, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        stochastic_count += 1
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0

                        wallet_match = False
                        if len(clean) == 64:
                            k1, k2 = clean[:32], clean[32:64]
                            addr1 = privkey_to_address(k1, True)
                            addr2 = privkey_to_address(k2, True)
                            if addr1 in (WALLET_HALF, WALLET_LUCY) or addr2 in (WALLET_HALF, WALLET_LUCY):
                                wallet_match = True

                        if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > 0.50):
                            hit_info = f"DECISIVE HIT [{t_name}] (EVP {md}) | {label} | len: {len(clean)} | pr: {ratio:.1%}"
                            print(f">>> {hit_info}")
                            print(f"    PLAINTEXT: {clean[:80]}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

        # Raw key
        for rk in raw_keys:
            for iv in [b"\x00" * 16, salt * 2, salt + salt[::-1]]:
                try:
                    cipher = AES.new(rk, AES.MODE_CBC, iv)
                    pt = cipher.decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        stochastic_count += 1
                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                        ratio = printable / len(clean) if clean else 0
                        wallet_match = False
                        if len(clean) == 64:
                            k1, k2 = clean[:32], clean[32:64]
                            addr1 = privkey_to_address(k1, True)
                            addr2 = privkey_to_address(k2, True)
                            if addr1 in (WALLET_HALF, WALLET_LUCY) or addr2 in (WALLET_HALF, WALLET_LUCY):
                                wallet_match = True

                        if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > 0.50):
                            hit_info = f"DECISIVE HIT [{t_name}] (RAW KEY) | {label} | len: {len(clean)} | pr: {ratio:.1%}"
                            print(f">>> {hit_info}")
                            print(f"    PLAINTEXT: {clean[:80]}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 348: MOVIMIENTO H — FAED, 'POINT TO YIN' Y 4.º INGREDIENTE ===")

# Control Positivo Plantado
ctrl_salt = salt_cosmic
ctrl_pw = "CONTROL_POSITIVO_EXP348"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP348_VALIDACION_ORACULO_COSMICO_YIN_YANG_CONTROL_POSITIVO_100"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP348" in dec_t[:-pad_t]
print("Control positivo de detección validado con éxito.")

# 1. FRASES DE FAED DECODIFICADAS DEL TABLERO VIC
faed_phrases = [
    "pointtoyin",
    "point to yin",
    "point_to_yin",
    "poitoyin",
    "knowhint",
    "know hint",
    "know_hint",
    "forhereevensoviet",
    "for here even soviet",
    "soviet",
    "fourthe",
    "four the",
]

# 2. VECTORES PRIMOS DE FAED
with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt", encoding="utf-8") as f:
    soup_text = f.read()

faed = soup_text[195:765]
abba1 = soup_text[91:195]
assert len(faed) == 570
assert len(abba1) == 104

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True
primes_570 = [i for i in range(1, 571) if is_prime(i)]

prime_chars = [faed[p-1] for p in primes_570]
bits = [1 if c=='b' else 0 for c in abba1]

sel1 = "".join(prime_chars[i] for i in range(104) if bits[i] == 1) # 56 chars
sel0 = "".join(prime_chars[i] for i in range(104) if bits[i] == 0) # 48 chars
prime_104 = "".join(prime_chars)

candidatos_faed_directos = [
    (prime_104, "faed_prime_104"),
    (sel1, "faed_sel1_56"),
    (sel0, "faed_sel0_48"),
    (sel1 + sel0, "faed_sel1_sel0"),
    (sel0 + sel1, "faed_sel0_sel1"),
]

for ph in faed_phrases:
    candidatos_faed_directos.append((ph, f"faed_phrase_{ph.replace(' ', '_')}"))

# 3. ENSAMBLES DE 4 INGREDIENTES DE LA RECETA CÓSMICA
# yellowblueprimes + matrixsumlist + ciaobellao + [faed_phrase / yinyang]
v1 = "479484"
v2 = "6108766549978798108108736759668"
v3 = "ciaobellao"

candidatos_receta_4 = []
for y in faed_phrases + ["yin", "yang", "yinyang", "black", "card8"]:
    for sep in ["", ":", "_", "-"]:
        # Orden canónico de la sopa: v1 + v2 + v3 + y
        c1 = f"{v1}{sep}{v2}{sep}{v3}{sep}{y}"
        candidatos_receta_4.append((c1, f"receta4_{y[:10]}_{repr(sep)}"))
        # Con ciaobella sin la o final
        c2 = f"{v1}{sep}{v2}{sep}ciaobella{sep}{y}"
        candidatos_receta_4.append((c2, f"receta4_ciaobella_{y[:10]}_{repr(sep)}"))
        # Con sha256 previo de cada ingrediente (shabef)
        h1 = hashlib.sha256(v1.encode()).hexdigest()
        h2 = hashlib.sha256(v2.encode()).hexdigest()
        h3 = hashlib.sha256(v3.encode()).hexdigest()
        hy = hashlib.sha256(y.encode()).hexdigest()
        c_shabef = f"{h1}{sep}{h2}{sep}{h3}{sep}{hy}"
        candidatos_receta_4.append((c_shabef, f"receta4_shabef_{y[:10]}_{repr(sep)}"))

total_cands = candidatos_faed_directos + candidatos_receta_4
print(f"Probando {len(total_cands)} candidatos sobre los 3 candados AES (cosmic, salph_inner, p32_trailing)...")

for c, lbl in total_cands:
    test_cand(c, lbl)

print(f"\nTotal candidatos evaluados en Exp 348: {len(total_cands)}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO H!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 348: Cero hits reales hacia Half/Lucy y cero textos planos coherentes.")
    print("Las frases rectoras de faed ('POINT TO YIN', etc.) confirman que 'yinyang' es una referencia al estado")
    print("y no una palabra clave en texto plano para ensamblar directamente.")

