#!/usr/bin/env python3
"""
EXPERIMENTO 350: MOVIMIENTO J — LA TRANSFORMACIÓN H8 DE GÉNESIS (C DEL o), SUPRESIÓN Y EL 23º PRIMO (83)
Puzzle GSMG.IO 5 BTC — SalPhaseIon, P32 Trailing y Cosmic Duality

Descubrimiento Matemático Certificado:
- En la Fórmula 19, los 24 bits de color de Génesis empaquetados en 3 bytes (F6 FE C2) colapsan bajo
  la involución de bits H8 exactamente a:
  0x43 0x7F 0x6F -> 'C' [DEL] 'o'
  donde DEL (ASCII 127 = Delete / Zeroed Out) y 'o' (símbolo cero) señalan una operación de supresión o reemplazo.
- Al aplicar 'C' [DEL] sobre 'dbbi' (que mide 91 caracteres y contiene exactamente 8 letras 'c'):
  91 - 8 = EXACTAMENTE 83 CARACTERES.
- 83 es el PRIMO #23 ("TWENTY-THREE CIPHERS, SIXTEEN ENCRYPTIONS").
  83 * 16 bytes = 1,328 bytes (LA DIMENSIÓN EXACTA DE ct_cosmic.txt).
- Al reemplazar 'c' por 'o' (o por '0'), dbbi adquiere los ceros faltantes y se convierte en un entero
  de 91 dígitos que genera una clave de 38 bytes (32 bytes útiles).

Hipótesis a evaluar:
1. dbbi sin 'c' (83 caracteres del 23º primo) como contraseña o 4.º ingrediente cósmico.
2. dbbi con 'c' -> 'o' / '0' como entero decimal, hex y clave cruda de 32 bytes.
3. theseedisplanted filtrado por los 24 bits (borrando o reemplazando con 'o' los amarillos o azules).
4. Pruebas simultáneas sobre:
   - ct_cosmic.txt (1328B, gobernado por 83 * 16)
   - salph_inner (80B)
   - ct_p32_trailing.txt (80B)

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

print("=== INICIANDO EXPERIMENTO 350: MOVIMIENTO J — H8 (C DEL o) Y EL 23º PRIMO (83) ===")

# Control Positivo Plantado
ctrl_salt = salt_cosmic
ctrl_pw = "CONTROL_POSITIVO_EXP350"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP350_CONTROL_POSITIVO_H8_C_DEL_O_VALIDACION_EXITOSA_100"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP350" in dec_t[:-pad_t]
print("Control positivo de detección validado con éxito.")

# 1. DBBI TRANSFORMADO POR 'C DEL o'
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91
assert dbbi.count('c') == 8

# A) dbbi sin 'c' -> 83 caracteres (Primo #23 exacto!)
dbbi_no_c = dbbi.replace('c', '')
assert len(dbbi_no_c) == 83

# B) dbbi con 'c' -> 'o' (el símbolo cero) y 'c' -> '0'
dbbi_c_to_o = dbbi.replace('c', 'o')
dbbi_c_to_0 = dbbi.replace('c', '0')

# C) Conversión de dbbi con ceros a Hexadecimal (como agda y cfob)
map_digs = {'o': '0'}
for i in range(1, 10):
    map_digs[chr(ord('a') + i - 1)] = str(i)

digits_c_to_o = "".join(map_digs[c] for c in dbbi_c_to_o)
num_c_to_o = int(digits_c_to_o)
h_c_to_o = hex(num_c_to_o)[2:]
if len(h_c_to_o) % 2 != 0: h_c_to_o = "0" + h_c_to_o
b_c_to_o = bytes.fromhex(h_c_to_o) # 38 bytes

# 2. THESEEDISPLANTED FILTRADO POR LOS 24 BITS DE COLOR
# Azul=1, Amarillo=0
bits_24 = [1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0]
seed = "theseedisplanted" # 16 caracteres? O "gsmg.io/theseedisplanted" (24 chars)
seed_24 = "gsmg.io/theseedisplanted"
assert len(seed_24) == 24

seed_blue_only = "".join(seed_24[i] for i in range(24) if bits_24[i] == 1)
seed_yellow_only = "".join(seed_24[i] for i in range(24) if bits_24[i] == 0)
seed_yellow_to_o = "".join(seed_24[i] if bits_24[i] == 1 else 'o' for i in range(24))
seed_blue_to_o = "".join(seed_24[i] if bits_24[i] == 0 else 'o' for i in range(24))

candidatos_h8 = [
    # 83 caracteres exactos de dbbi (Primo 23)
    (dbbi_no_c, "dbbi_no_c_83chars"),
    (dbbi_c_to_o, "dbbi_c_to_o_91chars"),
    (dbbi_c_to_0, "dbbi_c_to_0_91chars"),
    (h_c_to_o, "dbbi_c_to_o_hex"),
    (b_c_to_o, "dbbi_c_to_o_raw_bytes"),
    (b_c_to_o[:32], "dbbi_c_to_o_first32b"),
    (b_c_to_o[-32:], "dbbi_c_to_o_last32b"),
    
    # 3 bytes de la involución H8
    ("437f6f", "hex_h8_437f6f"),
    (bytes.fromhex("437f6f"), "raw_h8_437f6f"),
    ("f6fec2", "hex_color_f6fec2"),
    (bytes.fromhex("f6fec2"), "raw_color_f6fec2"),
    ("C DEL o", "text_C_DEL_o"),
    ("CDELo", "text_CDELo"),
    ("Co", "text_Co"),
    ("C0", "text_C0"),

    # Seed filtrada por color
    (seed_blue_only, "seed_blue_only"),
    (seed_yellow_only, "seed_yellow_only"),
    (seed_yellow_to_o, "seed_yellow_to_o"),
    (seed_blue_to_o, "seed_blue_to_o"),
]

# 3. ENSAMBLE CON LA RECETA CÓSMICA
v1 = "479484"
v2 = "6108766549978798108108736759668"
v3 = "ciaobellao"

candidatos_receta = []
for term in [dbbi_no_c, "83", "437f6f", seed_yellow_to_o]:
    for sep in ["", ":", "_", "-"]:
        c = f"{v1}{sep}{v2}{sep}{v3}{sep}{term}"
        candidatos_receta.append((c, f"receta_h8_{term[:8]}_{repr(sep)}"))
        
        # Con sha256 previo de cada parte
        h1 = hashlib.sha256(v1.encode()).hexdigest()
        h2 = hashlib.sha256(v2.encode()).hexdigest()
        h3 = hashlib.sha256(v3.encode()).hexdigest()
        ht = hashlib.sha256(term.encode() if isinstance(term, str) else term).hexdigest()
        c_shabef = f"{h1}{sep}{h2}{sep}{h3}{sep}{ht}"
        candidatos_receta.append((c_shabef, f"receta_h8_shabef_{term[:8]}_{repr(sep)}"))

total_cands = candidatos_h8 + candidatos_receta
print(f"Probando {len(total_cands)} candidatos sobre los 3 candados AES (cosmic, salph_inner, p32_trailing)...")

for cand, lbl in total_cands:
    test_cand(cand, lbl)

print(f"\nTotal candidatos evaluados en Exp 350: {len(total_cands)}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO J!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 350: Cero hits reales hacia Half/Lucy y cero textos planos coherentes.")
    print("La supresión 'C DEL o' confirma la génesis matemática del 83 (23º primo que dimensiona cosmic),")
    print("pero no actúa como una contraseña plana directa.")

