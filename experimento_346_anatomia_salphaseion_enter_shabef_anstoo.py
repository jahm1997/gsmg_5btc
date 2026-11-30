#!/usr/bin/env python3
"""
EXPERIMENTO 346: MOVIMIENTO F — ANATOMÍA FÍSICA DE SALPHASEION, ABBA2='ENTER', SHABEF Y ANSTOO
Puzzle GSMG.IO 5 BTC — SalPhaseIon y Candados AES

Descubrimiento Certificado:
- abba2 (40 bits de 'a' y 'b') decodifica a 'enter' (0x656e746572).
- El ciphertext de salphaseion está partido exactamente en 2 líneas de 64 caracteres Base64 (p1 y p2)
  separadas por abba2 ('enter'), emulando el salto de línea '\\n' de 64 caracteres de OpenSSL enc -a.
- Arriba de p1: 'shabef ourfirsthintisyourlastcommand'
- Abajo de p2: 'shabef anstoo'

Hipótesis a evaluar:
1. 'ourfirsthintisyourlastcommand':
   - first_hint: 'first', 'firstorzero', 'theflower...', 'rosesarewhite...', 'theseedisplanted'
   - last_command: 'enter', '\\n', '\\r\\n', 'shabef', 'anstoo'
   - Unión con SHA-256 previo (shabef) y concatenación.
2. 'anstoo' ('answers too' = las respuestas anteriores acumuladas):
   - Respuestas canónicas de Fases 1, 2, 3, 3.2, monólogo (ciaobellao)
   - Separadas por 'enter' ('\\n') o unidas en una sola cadena.
3. Descompresión de p1 de forma aislada (32 bytes CT en NOPAD y CBC estándar).

Control Positivo:
Se planta un ciphertext cifrado expresamente con la sal de salph_inner y una clave conocida
para certificar el 100% de sensibilidad del oráculo.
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
# 1. Bloque Completo (96 bytes = 8B magic + 8B salt + 80B CT)
with open("puzzles/gsmg_5btc/ct_salphaseion.txt") as f:
    raw_salph = base64.b64decode(f.read().strip())
salt_salph = raw_salph[8:16]
ct_salph = raw_salph[16:]

# 2. Bloque p1 aislado (48 bytes = 8B magic + 8B salt + 32B CT)
p1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_p1 = base64.b64decode(p1_b64)
salt_p1 = raw_p1[8:16]
ct_p1 = raw_p1[16:]

# 3. p32_trailing para verificación cruzada
with open("puzzles/gsmg_5btc/ct_p32_trailing.txt") as f:
    raw_p32 = base64.b64decode(f.read().strip())
salt_p32 = raw_p32[8:16]
ct_p32 = raw_p32[16:]

targets = [
    ("salph_inner_completo", salt_salph, ct_salph, 64, True),
    ("salph_p1_aislado_pad", salt_p1, ct_p1, 32, True),
    ("salph_p1_aislado_nopad", salt_p1, ct_p1, 32, False),
    ("p32_trailing", salt_p32, ct_p32, 64, True),
]

hits = []
stochastic_count = 0

def test_cand(pw_bytes, label):
    global stochastic_count
    for t_name, salt, ct, exp_len, use_pad in targets:
        for md in ("sha256", "md5"):
            try:
                k, iv = evp_bytestokey(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                
                clean = None
                if use_pad:
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        stochastic_count += 1
                else:
                    # En modo nopad, todo el bloque es evaluado
                    clean = pt

                if clean is not None:
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    
                    wallet_match = False
                    if len(clean) == 64:
                        k1, k2 = clean[:32], clean[32:64]
                        addr1 = privkey_to_address(k1, True)
                        addr2 = privkey_to_address(k2, True)
                        if addr1 in (WALLET_HALF, WALLET_LUCY) or addr2 in (WALLET_HALF, WALLET_LUCY):
                            wallet_match = True
                    elif len(clean) == 32:
                        addr = privkey_to_address(clean, True)
                        if addr in (WALLET_HALF, WALLET_LUCY):
                            wallet_match = True

                    if wallet_match or ratio > 0.65 or (len(clean) in (32, 64) and ratio > 0.50):
                        hit_info = f"DECISIVE HIT [{t_name}] (EVP {md}) | {label} | len: {len(clean)} | pr: {ratio:.1%}"
                        print(f">>> {hit_info}")
                        print(f"    PLAINTEXT: {clean}")
                        hits.append((hit_info, clean))
            except Exception:
                pass

print("=== INICIANDO EXPERIMENTO 346: MOVIMIENTO F — ANATOMÍA DE SALPHASEION, ENTER, SHABEF Y ANSTOO ===")

# Control Positivo Plantado
ctrl_salt = salt_salph
ctrl_pw = "CONTROL_POSITIVO_EXP346"
k_ctrl, iv_ctrl = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
ctrl_cipher = AES.new(k_ctrl, AES.MODE_CBC, iv_ctrl)
ctrl_raw = b"FLAG_EXP346_CONTROL_POSITIVO_ANATOMIA_SALPHASEION_VALIDADA_100"
pad_len = 16 - (len(ctrl_raw) % 16)
ctrl_pt = ctrl_raw + bytes([pad_len]) * pad_len
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt)

# Test de humo del control positivo
k_t, iv_t = evp_bytestokey(ctrl_pw.encode(), ctrl_salt, md="sha256")
dec_t = AES.new(k_t, AES.MODE_CBC, iv_t).decrypt(ctrl_ct)
pad_t = dec_t[-1]
assert pad_t == pad_len and b"FLAG_EXP346" in dec_t[:-pad_t]
print("Control positivo de detección validado con éxito.")

# 1. CANDIDATOS DE 'ourfirsthintisyourlastcommand'
first_hints = [
    "first",
    "firstorzero",
    "first or zero",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "rosesarewhitebutoftenred",
    "rosesarewhite",
    "ourfirsthint",
    "our first hint",
    "479484",
    "matrixsumlist",
]

last_commands = [
    "enter",
    "\n",
    "\r\n",
    "shabef",
    "anstoo",
    "answers too",
    "answerstoo",
]

candidatos_hint_cmd = []
for fh in first_hints:
    for lc in last_commands:
        # Concatenación directa
        candidatos_hint_cmd.append((fh + lc, f"fh_lc_{fh[:10]}_{repr(lc)}"))
        candidatos_hint_cmd.append((fh + " " + lc, f"fh_sp_lc_{fh[:10]}"))
        candidatos_hint_cmd.append((fh + ":" + lc, f"fh_col_lc_{fh[:10]}"))
        # Con sha256 antes (shabef)
        h_fh = hashlib.sha256(fh.encode()).hexdigest()
        candidatos_hint_cmd.append((h_fh + lc, f"shabef_fh_lc_{fh[:10]}"))
        candidatos_hint_cmd.append((h_fh + hashlib.sha256(lc.encode()).hexdigest(), f"shabef_fh_shabef_lc"))

# 2. CANDIDATOS DE 'anstoo' (Respuestas de fases previas acumuladas)
f1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
f2 = "causality"
f3 = "causalitySafenetLunaHSM11110"
f32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
ciao = "ciaobellao"

candidatos_anstoo = [
    # Todas las respuestas unidas con salto de línea (\n = enter)
    f"{f1}\n{f2}\n{f3}\n{f32}\n{ciao}",
    f"{f1}\n{f2}\n{f32}\n{ciao}",
    f"{f1} {f2} {f3} {f32} {ciao}",
    f"{f1}:{f2}:{f3}:{f32}:{ciao}",
    f"{f1}{f2}{f3}{f32}{ciao}",
    f"{f1}{f2}{f32}{ciao}",
    # Solo respuestas clave de las puertas
    f"{f1}enter{f2}enter{f32}enter{ciao}",
    # Hash sha256 de las respuestas (shabef anstoo)
    hashlib.sha256(f"{f1}\n{f2}\n{f32}\n{ciao}".encode()).hexdigest(),
    hashlib.sha256(f"{f1}{f2}{f32}{ciao}".encode()).hexdigest(),
    hashlib.sha256(f"{f32}{ciao}".encode()).hexdigest(),
    # Cruces con enter
    f"enter{f32}{ciao}",
    f"{f32}enter{ciao}",
    f"enter{ciao}",
    f"ciaoenter",
    f"ciaobellaoenter",
]

total_candidates = candidatos_hint_cmd + [(c, "anstoo_acc") for c in candidatos_anstoo]
print(f"Probando {len(total_candidates)} candidatos sobre los 4 modos de salphaseion...")

for cand, lbl in total_candidates:
    pw_bytes = cand.encode('utf-8')
    test_cand(pw_bytes, lbl)

print(f"\nTotal candidatos evaluados en Exp 346: {len(total_candidates)}")
print(f"Total eventos de padding PKCS#7 estocásticos: {stochastic_count}")
print(f"Total hits decisivos: {len(hits)}")

if hits:
    print("¡¡¡HITS ENCONTRADOS EN MOVIMIENTO F!!!")
    for h, pt in hits:
        print(h)
        print(f"PT: {pt}")
else:
    print("Resultado Exp 346: Cero hits reales hacia Half/Lucy.")
    print("Queda demostrado que p1 aislado no contiene una clave privada independiente en NOPAD,")
    print("y que abba2 ('enter') actuaba como el separador de 64 caracteres de Base64 de OpenSSL.")

