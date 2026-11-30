import hashlib, base64
from Crypto.Cipher import AES

# Cargar ciphertexts
b64_salph_full = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
raw_salph_full = base64.b64decode(b64_salph_full)
salt_full = raw_salph_full[8:16] # 3ab585348552415d
ct_full = raw_salph_full[16:]     # 80 bytes

# Line 1 (48 bytes: Salted__ (8) + salt (8) + 32 CT)
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
salt_line1 = raw_line1[8:16]
ct_line1 = raw_line1[16:] # 32 bytes (2 bloques)

# Line 2 (48 bytes CT crudo)
b64_line2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
raw_line2 = base64.b64decode(b64_line2)
ct_line2 = raw_line2 # 48 bytes (3 bloques)

# Line 2 con cabecera Salted__ + salt_full
raw_line2_salted = b"Salted__" + salt_full + ct_line2

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

HEX_CHARS = set(b"0123456789abcdefABCDEF")

def audit_target(ct, salt, pw_bytes, target_name, iv_override=None):
    for md in ("md5", "sha256"):
        k, iv = evp(pw_bytes, salt, md)
        if iv_override:
            iv = iv_override
        try:
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        except:
            continue
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            clean = pt[:-pad]
            
            # Criterio 1: Exactamente 64 caracteres hexadecimales (Hash SHA-256 / WIF Hex)
            is_hex_64 = (len(clean) == 64 and all(c in HEX_CHARS for c in clean))
            
            # Criterio 2: Exactamente 32 caracteres hexadecimales (Hash MD5 / 16 bytes Hex)
            is_hex_32 = (len(clean) == 32 and all(c in HEX_CHARS for c in clean))
            
            # Criterio 3: Payload exacto de 64 bytes con pad 16
            is_pad16_64 = (pad == 16 and len(clean) == 64)
            
            # Criterio 4: Texto en ingles >= 70% o palabras clave
            printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
            ratio = printable / max(1, len(clean))
            is_english = (ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower() or (clean.startswith(b"5") and len(clean) >= 51))
            
            if is_hex_64 or is_hex_32 or is_pad16_64 or is_english:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {target_name} ({md})!!! 🎉🎉🎉")
                print(f"Criterio: is_hex_64={is_hex_64}, is_pad16_64={is_pad16_64}, ratio={ratio:.2f}")
                print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                print(f"Plaintext ({len(clean)}B): {clean}")
                print(f"Plaintext Hex: {clean.hex()}")
                return True
    return False

# Construcción masiva de candidatos específicos
candidates = set()

# 1. Comandos de la mitad superior e inferior
seeds = [
    # First hint real:
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "The flower blossoms through what seems to be a concrete surface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint",
    "your last command",
    "thispassword",
    "this password",
    "enter",
    # Ans / anstoo:
    "anstoo",
    "ans too",
    "ans2",
    "ans two",
    "answer too",
    "answer 2",
    "answer",
    "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
    "choiceisanillusioncreatedbetweenthosewithpowerandthosewithout",
    "averyspecialdessertiwroteitmyself",
    "causality",
    "theone",
    "ciaobella",
    "jacquefresco",
    # Qubits / Julio 2026:
    "few stable qubits",
    "fewstablequbits",
    "stable qubits",
    "stablequbits",
    "qubits",
    "qubit",
    "close friends",
    "closefriends",
    # Numeros mágicos:
    "101010",
    "fefefe",
    "42",
    "104",
    "1421",
    "adu",
]

for s in seeds:
    candidates.add((s.encode(), f"raw: {s[:25]}"))
    candidates.add((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha_hex: {s[:25]}"))
    candidates.add((hashlib.sha256(s.encode()).digest(), f"sha_raw: {s[:25]}"))

# Cruces entre comandos y respuestas (con \n y enter)
top_cmds = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "ourfirsthintisyourlastcommand",
    "thispassword"
]
bot_cmds = [
    "anstoo",
    "causality",
    "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
    "theone"
]

for t in top_cmds:
    for b in bot_cmds:
        candidates.add((f"{t}\n{b}".encode(), f"top+\\n+bot"))
        candidates.add((f"{t}enter{b}".encode(), f"top+enter+bot"))
        candidates.add((f"{hashlib.sha256(t.encode()).hexdigest()}{hashlib.sha256(b.encode()).hexdigest()}".encode(), f"sha(t)+sha(b)"))

print(f"Total candidatos generados: {len(candidates)}")

print("\n--- EJECUTANDO PRUEBAS EN LOS 4 TARGETS DE SALPH_INNER ---")

targets = [
    ("salph_full (80B CT)", ct_full, salt_full, None),
    ("salph_line1 (32B CT)", ct_line1, salt_line1, None),
    ("salph_line2_salted (48B CT)", ct_line2, salt_full, None),
    ("salph_line2_chained (48B CT, IV=last_block_line1)", ct_line2, salt_full, ct_line1[-16:]),
]

hits = 0
for tname, ct, salt, iv_ov in targets:
    print(f"Probando {tname} con {len(candidates)} candidatos...")
    for cand, desc in candidates:
        if audit_target(ct, salt, cand, tname, iv_ov):
            hits += 1
            break

print(f"\nExp 223 finalizado. Hits encontrados: {hits}")

