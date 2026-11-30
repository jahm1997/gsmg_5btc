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

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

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

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
hash1 = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
hash2 = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

# XOR de los 20 bytes hash160
b_h1 = bytes.fromhex(hash1)
b_h2 = bytes.fromhex(hash2)
xor_h = bytes(x ^ y for x, y in zip(b_h1, b_h2)).hex()

address_terms = [
    # Direcciones
    addr1, addr2,
    f"{addr1}{addr2}",
    f"{addr2}{addr1}",
    f"{addr1} {addr2}",
    
    # Hashes y XOR
    hash1, hash2, xor_h,
    
    # Checksums
    "b6fcbf65", "86aa25d1",
    "b6fcbf6586aa25d1",
    
    # Lucy y Half
    "lucy", "Lucy", "LUCY",
    "betterhalf", "BetterHalf", "BETTERHALF",
    "better half", "Better Half",
    "half", "HALF",
    "gsmg", "GSMG",
    "lucyandgsmg", "gsmgandlucy",
    "lucyintheskywithdiamonds",
    
    # Titulos del footer
    "GSMG.IO 5 BTC PUZZLE CHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "5 BTC PUZZLE CHALLENGE",
    "5BTCPUZZLECHALLENGE",
    "PUZZLE CHALLENGE",
    "puzzle challenge",
]

print("--- DETALLE 3: LAS DIRECCIONES BITCOIN Y EL FOOTER ---")
print(f"Total candidatos: {len(address_terms)}")

hits = 0

# 1. Probar en salph_inner y p32_trailing
for t in address_terms:
    if test_key("salph_inner", salt_salph, ct_salph, t, f"raw_{t}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, t, f"raw_{t}"): hits += 1
    sha_t = hashlib.sha256(t.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_t, f"sha_{t}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_t, f"sha_{t}"): hits += 1

# 2. Probar en Cosmic
msl = "6108766549978798108108736759668"
for ybp in ["23711131723", "519", "0xF73D92"]:
    for lw in ["theone", "ciaobella"]:
        for t in ["lucy", "betterhalf", addr1, addr2, xor_h]:
            for sep in ["", " "]:
                combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{t}"
                if test_key("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
                sha_combo = hashlib.sha256(combo.encode()).hexdigest()
                if test_key("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nAciertos totales en Detalle 3: {hits}")

