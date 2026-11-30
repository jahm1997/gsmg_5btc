import hashlib
import base64
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        data = f.read().strip()
    if data.startswith(b"Salted__"):
        return data
    try:
        decoded = base64.b64decode(data)
        if decoded.startswith(b"Salted__"):
            return decoded
    except Exception:
        pass
    return data

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_ct = load_oracle("ct_cosmic.txt")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["md5", "sha256"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        print(f"\n🎉🎉🎉 ¡¡¡BINGO EN {name} (KDF {md})!!! 🎉🎉🎉")
                        print(f"Passphrase: {passphrase_bytes}")
                        print(f"Texto plano ({len(valid_pt)} bytes): {valid_pt}")
                        return True
        except Exception:
            pass
    return False

commands_and_hints = [
    # Comandos literales del poema
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiece",
    "go back to the first puzzle piece",
    "hushhush",
    "hush hush",
    "hush",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "beware that the rabbits nest may contain a whole lot more",
    "therabbitsnestmaycontainawholelotmore",
    "rabbitsnest",
    "rabbits nest",
    "rabbit nest",
    "rabbit",
    "rosesarewhitebutoftenred",
    "roses are white but often red",
    "yellowhasanumberandsodoesblue",
    "yellow has a number and so does blue",
    # Comandos de audio y fases previas
    "hashthetext",
    "hash the text",
    "post/phase1verification",
    "phase1verification",
    "firstorzero",
    "first or zero",
    "0or1",
    "zeroorone",
    # Lore RAB = 18 1 2 = 21
    "rab",
    "1812",
    "rab1812",
    "1812bit",
    "r=18a=1b=2",
    "18,1,2",
    # Pistas con shabef / shabefour
    "shabefourfirsthintisyourlastcommand",
    "shabef our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "anstoo",
    "ans too",
    "shabef anstoo",
    "shabefanstoo"
]

print(f"[*] Probando {len(commands_and_hints)} variantes de 'first hint is your last command'...")
hits = 0
for c in commands_and_hints:
    for variant in [c, c.lower(), c.upper()]:
        b = variant.encode('utf-8')
        h_hex = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        h2_hex = hashlib.sha256(h_hex).hexdigest().encode('utf-8')
        for p in [b, h_hex, h_raw, h2_hex]:
            if try_decrypt(salph_ct, p, f"salph_inner [{variant}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{variant}]"):
                hits += 1

print(f"[+] Total pruebas ejecutadas: {len(commands_and_hints) * 3 * 4 * 2 * 2} decrypts. Hits: {hits}")

