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

# Los 9 candidatos derivados de tail_digits y abba1:
rab_candidates = [
    "RABNARVODNHUBYAXVAKDNXUORACNBOA",
    "rabnarvodnhubyaxvakdnxuoracnboa",
    "RCUHGQGCUNMWBFPAFJLOBUAUDHRAEBTJFNVVBV",
    "rcuhgqgcunmwbfpafjlobuauadhraebtjfnvvbv",
    "WDSURCAURBNACROURQGDBUONCHIUFBHAIBFAXVCDYUUXSMTROU",
    "wdsurcaurbnacrourqgdbuonchiufbhaibfaxvcdyuuxsmtrou",
    "Z..RBAFDBNABRCFD.GD.CNBHABURBEAABKAXWBVAFFQUHRLRCF",
    "W.BFRCAFDBNACROFD.GDBFONCHIURBEAIBRAXVCVAFFQUBXTRO",
    "CRCCUYMGPOFWDGCCUROUNUOPCFSAPBFFPAFCACFJUFLCOBUCAU",
    "BRCBUGXGUFCRZDGBCFDCUNFCMBFVAUFBRFPARBOBFJFRLBOBUB"
]

ybp_candidates = [
    "BBBYBBBYBBY",
    "bbbybbbybby",
    "0x776",
    "776",
    "1910",
    "2476",
    "915"
]

msl_candidates = [
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668"
]

lw_candidates = [
    "ciaobella",
    "theone",
    "ciaobellao"
]

separators = ["", " ", ".", "-"]

print(f"[*] Probando los 10 derivados de RAB / VIC como 4to ingrediente (yinyang) en COSMIC...")
hits = 0
total_tested = 0

for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for rab in rab_candidates:
                for sep in separators:
                    cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{rab}"
                    b = cand.encode('utf-8')
                    total_tested += 1
                    if try_decrypt(cosmic_ct, b, f"cosmic [{cand[:30]}...]"):
                        hits += 1
                    h = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 [{cand[:30]}...]"):
                        hits += 1

print(f"\n[+] Total combinaciones probadas: {total_tested * 4} decrypts. Hits: {hits}")

