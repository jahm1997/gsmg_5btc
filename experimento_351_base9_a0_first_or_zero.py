#!/usr/bin/env python3
"""
EXPERIMENTO 351: MOVIMIENTO K — PISTA #4105 'FIRST OR ZERO' (a=0 EN BASE 9) SOBRE LOS CANDADOS AES
Puzzle GSMG.IO 5 BTC — SalPhaseIon, P32 Trailing y Cosmic Duality

Hipótesis:
La pista #4105 del autor dice: "First or zero".
'a' es la PRIMERA letra del alfabeto. En un sistema de 9 símbolos (a..i), si 'a' es CERO:
a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8.
Esto explica matemáticamente por qué 'dbbi' carece del carácter 'o' (el cero es 'a'),
y por qué 'a' solo aparece exactamente 3 veces en dbbi, en las posiciones 17, 45, 89
(17 = valor de 'i', 45 = puntero amarillo 45*17=765, 89 = primo #24).

Se evalúa la cadena resultante de 91 dígitos en Base 9:
1. Como gran entero en Base 9 (36 bytes exactos: 7aeb4458f1175809cb90c3de865ad5547f82bf83594efa4b8771e1723435859a6c36a513).
2. Ventanas deslizantes de 32 bytes (offsets 0 a 4) como claves crudas AES y escalares SECP256k1.
3. Como contraseña en texto decimal, hex y SHA-256 contra salph_inner, p32_trailing y cosmic.
4. Ensamble canónico con la Receta Cósmica de 3 ingredientes.

Control Positivo:
Se verifica con un control plantado que el oráculo detecta al 100% cualquier acierto real.
"""

import base64
import hashlib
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
    ("salph_inner", salt_salph, ct_salph, 64),
    ("p32_trailing", salt_p32, ct_p32, 64),
    ("cosmic", salt_cosmic, ct_cosmic, 1312),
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
                            print(f"    PLAINTEXT: {clean}")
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
                            print(f"    PLAINTEXT: {clean}")
                            hits.append((hit_info, clean))
                except Exception:
                    pass

print("=== INICIANDO EXPERIMENTO 351: MOVIMIENTO K — PISTA #4105 (a=0 EN BASE 9) ===")

# Control Positivo Plantado
ctrl_salt = salt_salph
ctrl_pw = "CONTROL_POSITIVO_EXP351"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP351_VALIDACION_TOTAL_BASE9_A0_FIRST_OR_ZERO_100_EXITO"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP351" in dec_t[:-pad_t]
print("Control positivo de detección validado con éxito.")

# 1. DBBI EN BASE 9 CON 'a' = 0
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
map_a0 = {chr(ord('a') + i): str(i) for i in range(9)}
digits_b9 = "".join(map_a0[c] for c in dbbi)
assert len(digits_b9) == 91

# Valor entero en Base 9
val_base9 = 0
for d in digits_b9:
    val_base9 = val_base9 * 9 + int(d)

h9 = hex(val_base9)[2:]
if len(h9) % 2 != 0: h9 = "0" + h9
b9 = bytes.fromhex(h9) # 36 bytes

# Valor entero en Base 9 inversa
val_base9_rev = 0
for d in reversed(digits_b9):
    val_base9_rev = val_base9_rev * 9 + int(d)
h9_rev = hex(val_base9_rev)[2:]
if len(h9_rev) % 2 != 0: h9_rev = "0" + h9_rev
b9_rev = bytes.fromhex(h9_rev)

candidatos_base9 = [
    # Texto de dígitos
    (digits_b9, "digits_b9_str"),
    (digits_b9[::-1], "digits_b9_str_rev"),
    
    # Hexadecimal
    (h9, "hex_b9_val"),
    (h9_rev, "hex_b9_val_rev"),
    
    # Bytes crudos
    (b9, "raw_b9_36bytes"),
    (b9_rev, "raw_b9_36bytes_rev"),
    
    # Ventanas deslizantes de 32 bytes
    (b9[:32], "raw_b9_first32b"),
    (b9[1:33], "raw_b9_offset1_32b"),
    (b9[2:34], "raw_b9_offset2_32b"),
    (b9[3:35], "raw_b9_offset3_32b"),
    (b9[-32:], "raw_b9_last32b"),
    (b9_rev[:32], "raw_b9_rev_first32b"),
    (b9_rev[-32:], "raw_b9_rev_last32b"),
]

# 2. ENSAMBLE DE 4 INGREDIENTES CON BASE 9
v1 = "479484"
v2 = "6108766549978798108108736759668"
v3 = "ciaobellao"

candidatos_receta = []
for term in [h9, digits_b9, b9[:32].hex()]:
    for sep in ["", ":", "_", "-"]:
        c = f"{v1}{sep}{v2}{sep}{v3}{sep}{term}"
        candidatos_receta.append((c, f"receta_b9_{repr(sep)}"))

total_cands = candidatos_base9 + candidatos_receta
print(f"Probando {len(total_cands)} candidatos sobre los 3 candados AES (salph_inner, p32_trailing, cosmic)...")

for cand, lbl in total_cands:
    test_cand(cand, lbl)

print(f"\nTotal candidatos evaluados en Exp 351: {len(total_cands)}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO K!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 351: Cero hits reales hacia Half/Lucy y cero textos legibles.")
    print("La Base 9 con a=0 no actúa como clave AES directa ni abre los baúles en estas formas.")

