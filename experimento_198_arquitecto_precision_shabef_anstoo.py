#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 198: LAS 4 HIPÓTESIS QUIRÚRGICAS DEL COMPAÑERO:
1. Deconstrucción shabef A + enter + shabef B:
   - XOR byte a byte (32 bytes)
   - Yin-Yang 16B + 16B (32 bytes)
   - Concatenaciones hex con \n, enter, espacio
2. Seven intertwined passwords (intercaladas / zip y concatenadas)
3. Valor exacto de lastwordsbeforearchichoice:
   'selfgoodlucknever', 'yourselfselfgoodlucknever', 'goodlucknever'
4. Reinserting the prime basics: entrelazar primos amarillos y azules
"""
import hashlib, base64
from Crypto.Cipher import AES

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

print("Oraculos cargados correctamente.")

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Función para probar tanto con EVP (como passphrase) como con AES Directo (como clave de 32 bytes)
def try_all_ways(key_material: bytes, label: str):
    # 1. AES Directo si mide exactamente 32 bytes (usando los primeros 16 bytes del blob o IV standard)
    if len(key_material) == 32:
        for oname, (ct, salt) in oracles.items():
            # En AES directo con openssl, a veces salt o primeros 16B del CT se usan, pero probemos también IV = salt*2
            for iv in [salt + salt, bytes(16), ct[:16]]:
                try:
                    pt = AES.new(key_material, AES.MODE_CBC, iv).decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        unpad = pt[:-pad]
                        printable = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                        if printable >= 0.70:
                            print(f"\n[★★★ HIT DIRECTO 32B ★★★] {oname} pw={label}")
                            print(unpad.decode('ascii', errors='replace'))
                            return True
                except Exception:
                    pass

    # 2. Vía EVP (como passphrase OpenSSL normal)
    for oname, (ct, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                k, iv = evp_bytes(key_material, salt, md)
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable >= 0.70:
                        print(f"\n[★★★ HIT EVP ★★★] {oname} [{md}] pw={label}")
                        print(unpad.decode('ascii', errors='replace'))
                        return True
            except Exception:
                pass
    return False

# ==========================================
# VECTOR A: Deconstrucción shabef A + shabef B
# ==========================================
# Conjunto A (Comando / First Hint)
set_A = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "thispassword",
    "thematrixhasyou",
    "THEMATRIXHASYOU",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
]

# Conjunto B (Respuesta ans / Discurso / Valores)
set_B = [
    "selfgoodlucknever",
    "self good luck never",
    "yourselfselfgoodlucknever",
    "goodlucknever",
    "good luck never",
    "goodluck",
    "never",
    "bullshit",
    "6108766549978798108108736759668",
    "610876654997879",
    "8108108736759668",
    "yinyang",
    "yingyang"
]

keys_to_test = []

for a in set_A:
    hA = hashlib.sha256(a.encode()).digest()
    hA_hex = hashlib.sha256(a.encode()).hexdigest()
    for b in set_B:
        hB = hashlib.sha256(b.encode()).digest()
        hB_hex = hashlib.sha256(b.encode()).hexdigest()
        
        # 1. XOR de 32 bytes
        xor_32 = bytes(x ^ y for x, y in zip(hA, hB))
        keys_to_test.append((xor_32, f"XOR({a[:15]}^{b[:15]})"))
        keys_to_test.append((xor_32.hex().encode(), f"XOR_HEX({a[:15]}^{b[:15]})"))
        
        # 2. Yin-Yang 16B + 16B
        yy_1 = hA[:16] + hB[16:]
        yy_2 = hB[:16] + hA[16:]
        keys_to_test.append((yy_1, f"YY1({a[:15]}+{b[:15]})"))
        keys_to_test.append((yy_2, f"YY2({b[:15]}+{a[:15]})"))
        
        # 3. Concatenaciones de texto con enter, newline o vacio
        for sep in ["", "\n", "\r\n", "enter", " "]:
            combo_hex = f"{hA_hex}{sep}{hB_hex}".encode()
            combo_hash = hashlib.sha256(combo_hex).hexdigest().encode()
            keys_to_test.append((combo_hex, f"COMBO_HEX({a[:10]}+{sep}+{b[:10]})"))
            keys_to_test.append((combo_hash, f"COMBO_HASH({a[:10]}+{sep}+{b[:10]})"))
            # Sin hashear antes: A + sep + B
            raw_combo = f"{a}{sep}{b}".encode()
            keys_to_test.append((raw_combo, f"RAW({a[:10]}+{sep}+{b[:10]})"))
            keys_to_test.append((hashlib.sha256(raw_combo).hexdigest().encode(), f"RAW_HASH({a[:10]}+{sep}+{b[:10]})"))

# ==========================================
# VECTOR B: Seven Intertwined Passwords
# ==========================================
p1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
p2 = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
p3 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
p4 = "THEMATRIXHASYOU"
p5 = "fubcd" # o short
p6 = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
p7 = "thispassword"

# Hashes de las 7 fases
h1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
h2 = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
h3 = "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"
h4 = hashlib.sha256(b"THEMATRIXHASYOU").hexdigest()
h5 = hashlib.sha256(b"fubcd").hexdigest()
h6 = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
h7 = hashlib.sha256(b"thispassword").hexdigest()

seven_hashes = [h1, h2, h3, h4, h5, h6, h7]
# Interleaving de los 7 hashes (caracter por caracter)
interleaved_hash = "".join("".join(seven_hashes[j][i] for j in range(7)) for i in range(64))
keys_to_test.append((interleaved_hash.encode(), "INTERLEAVED_7_HASHES"))
keys_to_test.append((hashlib.sha256(interleaved_hash.encode()).hexdigest().encode(), "HASH_INTERLEAVED_7"))

# Concatenacion directa e inversa
concat_fwd = "".join(seven_hashes)
concat_rev = "".join(reversed(seven_hashes))
keys_to_test.append((concat_fwd.encode(), "CONCAT_7_FWD"))
keys_to_test.append((concat_rev.encode(), "CONCAT_7_REV"))
keys_to_test.append((hashlib.sha256(concat_fwd.encode()).hexdigest().encode(), "HASH_7_FWD"))
keys_to_test.append((hashlib.sha256(concat_rev.encode()).hexdigest().encode(), "HASH_7_REV"))

# ==========================================
# VECTOR C: Reinserting the Prime Basics
# ==========================================
# Primos amarillos: 9 letras
# Primos azules: 15 letras
# De dbbi (posiciones primas): 15 primas y 9 compuestas
p_blue = "bbbbbgegbcceceb" # 15 digitos primos
p_yellow = "ahhhfffia"      # 9 digitos compuestos

# Intercalar amarillo y azul
interleaved_primes = ""
for i in range(max(len(p_blue), len(p_yellow))):
    if i < len(p_yellow): interleaved_primes += p_yellow[i]
    if i < len(p_blue): interleaved_primes += p_blue[i]

keys_to_test.append((interleaved_primes.encode(), "INTERLEAVED_PRIMES_Y_B"))
keys_to_test.append((hashlib.sha256(interleaved_primes.encode()).hexdigest().encode(), "HASH_INTERLEAVED_PRIMES"))

# Inverso: azul primero
interleaved_primes_rev = ""
for i in range(max(len(p_blue), len(p_yellow))):
    if i < len(p_blue): interleaved_primes_rev += p_blue[i]
    if i < len(p_yellow): interleaved_primes_rev += p_yellow[i]

keys_to_test.append((interleaved_primes_rev.encode(), "INTERLEAVED_PRIMES_B_Y"))
keys_to_test.append((hashlib.sha256(interleaved_primes_rev.encode()).hexdigest().encode(), "HASH_INTERLEAVED_PRIMES_REV"))

print(f"Total combinaciones generadas para el Experimento 198: {len(keys_to_test)}")

hits = 0
for km, label in keys_to_test:
    if try_all_ways(km, label):
        hits += 1

print(f"\nFin del Experimento 198. Hits verificados: {hits}")

