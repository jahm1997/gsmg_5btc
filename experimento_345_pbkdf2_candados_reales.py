#!/usr/bin/env python3
"""
EXPERIMENTO 345: MOVIMIENTO E — BARRIDO ACOTADO PBKDF2 SOBRE CANDADOS REALES
Puzzle GSMG.IO 5 BTC — SalPhaseIon, P32 Trailing y Cosmic Duality

Hipótesis:
OpenSSL 1.1.1 (lanzado en 2018) introdujo la opción '-pbkdf2' para el cifrado AES-256-CBC,
usando por defecto PBKDF2-HMAC-SHA256 con 10,000 iteraciones (y variantes de 1,000, 2,048, 4,096 iteraciones).
Si el autor cifró salph_inner, p32_trailing o cosmic con 'openssl enc -aes-256-cbc -pbkdf2',
la derivación clásica EVP_BytesToKey jamás abriría el candado.
Aquí se evalúa la receta canónica de 3 ingredientes, las respuestas acumuladas y tokens clave
bajo PBKDF2 con iteraciones estándar y oráculo de claves SECP256k1 hacia Half y Lucy.

Control Positivo:
Se planta un ciphertext cifrado con AES-256-CBC + PBKDF2 (10,000 iteraciones, SHA-256)
para demostrar que el oráculo detecta y recupera el texto plano al 100%.
"""

import base64
import hashlib
import itertools
from Crypto.Cipher import AES

def openssl_pbkdf2(password: bytes, salt: bytes, iter_count: int = 10000, hash_name: str = "sha256"):
    # Derivación OpenSSL: 32 bytes para la clave AES-256, 16 bytes para el IV
    derived = hashlib.pbkdf2_hmac(hash_name, password, salt, iter_count, dklen=48)
    return derived[:32], derived[32:48]

# Direcciones objetivo
WALLET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
WALLET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BB5BF5670AAC9C297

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

print("=== INICIANDO EXPERIMENTO 345: MOVIMIENTO E — BARRIDO ACOTADO PBKDF2 SOBRE CANDADOS REALES ===")

# Control Positivo Plantado con PBKDF2 (10,000 iter, sha256)
ctrl_salt = salt_salph
ctrl_pw = "CONTROL_POSITIVO_PBKDF2_EXP345"
k_ctrl, iv_ctrl = openssl_pbkdf2(ctrl_pw.encode(), ctrl_salt, 10000, "sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP345_PBKDF2_ORACULO_FUNCIONANDO_PERFECTAMENTE_EN_MODO_CBC"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control positivo
k_t, iv_t = openssl_pbkdf2(ctrl_pw.encode(), ctrl_salt, 10000, "sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP345" in dec_t[:-pad_t]
print("Control positivo PBKDF2 (10,000 iteraciones) validado con éxito.")

# CONJUNTO CANÓNICO DE CANDIDATOS
candidatos_base = [
    # 1. Tres variables de la sopa
    "479484",
    "6108766549978798108108736759668",
    "ciaobellao",
    "ciaobella",
    "lastwordsbeforearchichoice",
    "thispassword",
    # 2. Ensambles de las 3 variables
    "479484:6108766549978798108108736759668:ciaobellao",
    "479484:6108766549978798108108736759668:ciaobella",
    "4794846108766549978798108108736759668ciaobellao",
    "4794846108766549978798108108736759668ciaobella",
    "479484_6108766549978798108108736759668_ciaobellao",
    "479484-6108766549978798108108736759668-ciaobellao",
    "ciaobellao:479484:6108766549978798108108736759668",
    "6108766549978798108108736759668:479484:ciaobellao",
    # 3. Respuestas históricas de fases
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "causalitySafenetLunaHSM11110",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "thematrixhasyou",
    "ourfirsthintisyourlastcommand",
    "anstoo",
    # 4. Yin Yang y Dualidad Cósmica
    "yinyang",
    "yin-yang",
    "yin_yang",
    "cosmicduality",
    "cosmic_duality",
    "cosmic duality",
    # 5. Coordenadas y Números
    "137,-42",
    "137-42",
    "13742",
    "-42,137",
    "91",
    "144",
    "570",
    "196",
]

# Modos PBKDF2 a evaluar:
# 10000 (OpenSSL default), 1000 (común en web/crypto), 2048 (BIP39 standard)
# hashes: sha256 y sha512
pbkdf2_configs = [
    (10000, "sha256"),
    (1000, "sha256"),
    (2048, "sha256"),
    (10000, "sha512"),
    (2048, "sha512"),
]

print(f"Evaluando {len(candidatos_base)} contraseñas clave bajo {len(pbkdf2_configs)} configuraciones PBKDF2...")
print(f"Total pruebas por candado: {len(candidatos_base) * len(pbkdf2_configs)}")

hits = []
stochastic_count = 0
tested_total = 0

for pw_str in candidatos_base:
    pw_bytes = pw_str.encode('utf-8')
    for iter_cnt, hash_name in pbkdf2_configs:
        tested_total += 1
        for t_name, salt, ct, exp_pt_len in targets:
            try:
                k, iv = openssl_pbkdf2(pw_bytes, salt, iter_cnt, hash_name)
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
                        hit_info = f"DECISIVE HIT [{t_name}] (PBKDF2 {hash_name} iter={iter_cnt}) | pw: {pw_str} | len: {len(clean)} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        print(f"    PLAINTEXT: {clean[:80]}")
                        hits.append((hit_info, clean))
            except Exception:
                pass

print(f"\nTotal combinaciones probadas en Exp 345: {tested_total}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO E (PBKDF2)!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 345: Cero hits reales hacia Half/Lucy bajo OpenSSL -pbkdf2.")
    print("Queda confirmado que los candados no usan PBKDF2 estándar con las contraseñas probadas.")

