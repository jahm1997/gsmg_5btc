import hashlib
import binascii
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(f"{BASE_DIR}\\{fn}", 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
        while len(d) < 48:
            h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
            h.update(d_i + b_cand + salt)
            d_i = h.digest()
            d += d_i
        k = d[:32]
        iv = d[32:48]
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct)
            pt_un = unpad(pt, AES.block_size)
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

decentraland_commands = [
    # Comandos literales en la pantalla de Decentraland
    "pressenterandstarttalking",
    "press enter and start talking",
    "press enter and start talking...",
    "pressenterandstarttalking...",
    "starttalking",
    "start talking",
    "start talking...",
    "type/helpforinfoaboutcontrols",
    "type /help for info about controls",
    "/help",
    "help",
    "type/help",
    "type /help",
    "infoaboutcontrols",
    "info about controls",
    
    # Coordenadas y parcela
    "-41,-17",
    "-41 -17",
    "-41,-17gsmg",
    "gsmg.iopuzzlepiece",
    "gsmg.io puzzle piece",
    "puzzlepiece",
    "puzzle piece",
    "puzzlepiece.mp3",
    
    # Audio stego y comandos
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "HASHTHETEXT.",
    "hashthetext.",
    "hash the text.",
    "HASHTHEIMAGE",
    "hashtheimage",
    "hash the image",
]

print(f"--- EXPERIMENTO 136: COMANDOS DE DECENTRALAND Y AUDIO ---")
print(f"Total terminos: {len(decentraland_commands)}")

hits = 0
for cmd in decentraland_commands:
    # raw
    if test_key("salph_inner", salt_salph, ct_salph, cmd, f"raw_{cmd}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, cmd, f"raw_{cmd}"): hits += 1
    
    # sha256 hex
    sha_cmd = hashlib.sha256(cmd.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_cmd, f"sha256_{cmd}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_cmd, f"sha256_{cmd}"): hits += 1

print(f"\nAciertos totales: {hits}")

