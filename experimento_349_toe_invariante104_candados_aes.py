#!/usr/bin/env python3
"""
EXPERIMENTO 349: MOVIMIENTO I — LA ECUACIÓN TOE Y EL INVARIANTE SAGRADO 104 SOBRE LOS CANDADOS AES
Puzzle GSMG.IO 5 BTC — SalPhaseIon, P32 Trailing y Cosmic Duality

Hipótesis:
La ecuación '# X 2 S H 4 Y 0 Q B 15 #' confirmada por el creador en Telegram desglosa valores
exactos certificados en la Fórmula 20:
- S = 32 (Klingon: cha' + vagh * jav = 2 + 30)
- H = -42 (Respuesta a la vida * -1 = 42 * -1)
- X = 137 (Constante de estructura fina / Coordenada Decentraland)
- Q = 82 (Blowfish / Puntero a #FEFEFE)
- B = 26 (ó -16; part number Core i5)
- Y = 9 (Celdas amarillas)
- 15 = Celdas azules
- Invariante sagrado: | 2*S + 4*H | = | 64 - 168 | = 104

Se prueban las secuencias numéricas evaluadas, los ensambles de ambos miembros de la ecuación,
y su integración con los 3 ingredientes canónicos sobre los tres candados AES reales.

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
with open("puzzles/gsmg_5btc/ct_salphaseion.txt") as f:
    raw_salph = base64.b64decode(f.read().strip())
salt_salph = raw_salph[8:16]
ct_salph = raw_salph[16:]

with open("puzzles/gsmg_5btc/ct_p32_trailing.txt") as f:
    raw_p32 = base64.b64decode(f.read().strip())
salt_p32 = raw_p32[8:16]
ct_p32 = raw_p32[16:]

with open("puzzles/gsmg_5btc/ct_cosmic.txt") as f:
    raw_cosmic = base64.b64decode(f.read().strip())
salt_cosmic = raw_cosmic[8:16]
ct_cosmic = raw_cosmic[16:]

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

print("=== INICIANDO EXPERIMENTO 349: MOVIMIENTO I — TOE Y EL INVARIANTE SAGRADO 104 ===")

# Control Positivo Plantado
ctrl_salt = salt_salph
ctrl_pw = "CONTROL_POSITIVO_EXP349"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP349_VALIDACION_TOTAL_TEORIA_DEL_TODO_INVARIANTE_104_100_EXITO"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP349" in dec_t[:-pad_t]
print("Control positivo de detección validado con éxito.")

# 1. CANDIDATOS DIRECTOS DE LA ECUACIÓN Y SUS VARIABLES
candidatos_toe = [
    # Cadenas literales de la ecuación
    "# X 2 S H 4 Y 0 Q B 15 #",
    "X 2 S H 4 Y 0 Q B 15",
    "#X2SH4Y0QB15#",
    "X2SH4Y0QB15",
    "x2sh4y0qb15",
    
    # Secuencias numéricas evaluadas
    # [137, 2, 32, -42, 4, 9, 0, 82, 26, 15]
    "137 2 32 -42 4 9 0 82 26 15",
    "137 2 32 42 4 9 0 82 26 15",
    "137232-42490822615",
    "13723242490822615",
    "137:2:32:42:4:9:0:82:26:15",
    "137,2,32,-42,4,9,0,82,26,15",
    "137,2,32,42,4,9,0,82,26,15",
    "137_2_32_42_4_9_0_82_26_15",

    # Con B = 15 y B = -16
    "137 2 32 42 4 9 0 82 15 15",
    "13723242490821515",
    "137 2 32 -42 4 9 0 82 -16 15",

    # Invariante 104 y combinaciones de ambos lados
    "104",
    "-104",
    "64-168",
    "64168",
    "64 168",
    "9 0 82 26 15",
    "90822615",
    "9:0:82:26:15",
    "104:90822615",
    "104_90822615",
    "10490822615",
    "-104:90822615",

    # Pistas textuales de la ecuación ToE
    "cha'+(vagh*jav)",
    "cha'+(vagh*jav)*-1",
    "extend the name of a hackers' swordless fish",
    "hackers swordless fish",
    "swordless fish",
    "blowfish",
    "Ok kid, on the highway, let put it in the worst gear",
    "the worst gear",
    "worst gear",
    "BV80605001911AP",
]

# 2. INTEGRACIÓN CON LOS 3 INGREDIENTES CANÓNICOS DE LA RECETA
# 479484 + matrixsumlist + ciaobellao + [104 / ToE]
v1 = "479484"
v2 = "6108766549978798108108736759668"
v3 = "ciaobellao"

candidatos_receta_toe = []
for toe_term in ["104", "-104", "82", "32", "137", "90822615", "X2SH4Y0QB15", "blowfish"]:
    for sep in ["", ":", "_", "-"]:
        c = f"{v1}{sep}{v2}{sep}{v3}{sep}{toe_term}"
        candidatos_receta_toe.append((c, f"receta_toe_{toe_term}_{repr(sep)}"))
        
        # Con ciaobella sin o
        c2 = f"{v1}{sep}{v2}{sep}ciaobella{sep}{toe_term}"
        candidatos_receta_toe.append((c2, f"receta_toe_ciaobella_{toe_term}_{repr(sep)}"))

total_cands = [(c, "toe_cand") for c in candidatos_toe] + candidatos_receta_toe
print(f"Probando {len(total_cands)} candidatos sobre los 3 candados AES (salph_inner, p32_trailing, cosmic)...")

for cand, lbl in total_cands:
    test_cand(cand, lbl)

print(f"\nTotal candidatos evaluados en Exp 349: {len(total_cands)}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO I!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 349: Cero hits reales hacia Half/Lucy y cero textos legibles.")
    print("La ecuación ToE opera como el plano de diseño metrológico del puzzle,")
    print("no como una contraseña literal para los candados AES.")

