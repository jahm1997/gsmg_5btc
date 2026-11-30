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

p32_ct = load_oracle("ct_p32_trailing.txt")
salph_ct = load_oracle("ct_salphaseion.txt")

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

# Frases y conceptos de The Matrix / El Arquitecto / Las dos puertas:
candidates = [
    # Las dos puertas
    "twodoors",
    "two doors",
    "thedoortoyourright",
    "thedoortoyourleft",
    "doortotheright",
    "doortotheleft",
    "leftdoor",
    "rightdoor",
    "right",
    "left",
    "thesource",
    "source",
    "zion",
    "trinity",
    "salvationofzion",
    "salvation of zion",
    "thesalvationofzion",
    "the end of your species",
    "theendofyourspecies",
    "wewont",
    "we wont",
    "we won't",
    "if i were you i would hope we never meet again",
    "ifiwereyouiwouldhopewenevermeetagain",
    # Los espacios en blanco: "... am I here? Wake up, you..."
    "whyamihere",
    "why am i here",
    "wakeupyou",
    "wake up you",
    "wakeupneo",
    "wake up neo",
    "whyneo",
    "why neo",
    "whyamiherewakeupyouneo",
    "why am i here? wake up, you neo",
    # Ajedrez / Sad board
    "sadboard",
    "sad board",
    "14x14",
    "14x2",
    "14x3",
    "fubcdking",
    "oraclequeen",
    "fubcdkingoraclequeen",
    "fubcd-king",
    "oracle-queen",
    "thingkymvps",
    "thingky mvps",
    "raisingthestakeswithoutextrachancesofwinning",
    "raising the stakes without extra chances of winning",
    # La frase de M91
    "incaseyoumanagetocrackthis",
    "theprivatekeysbelongtohalfandbetterhalf",
    "andtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    # Conexiones con Half y Better Half
    "half",
    "betterhalf",
    "halfandbetterhalf",
    "half and better half"
]

print(f"[*] Probando {len(candidates)} candidatos contra p32_trailing y salph_inner...")
hits = 0
for c in candidates:
    for variant in [c, c.lower(), c.upper(), c.title()]:
        b = variant.encode('utf-8')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            if try_decrypt(p32_ct, p, f"p32_trailing [{variant}]"):
                hits += 1
            if try_decrypt(salph_ct, p, f"salph_inner [{variant}]"):
                hits += 1

print(f"[+] Total pruebas ejecutadas: {len(candidates) * 4 * 3 * 2 * 2} decrypts. Hits: {hits}")

