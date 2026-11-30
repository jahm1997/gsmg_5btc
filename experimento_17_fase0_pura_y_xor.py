"""
Experimento 17: Fase 0 pura (sin distorsión de conejo) + XOR de Hashes + Formato de 7/8 Ingredientes
=====================================================================================================
1. Sumas de Phase 0 pura (102 unos: 87 K + 15 B; 94 ceros: 85 W + 9 Y):
   - Rows: 610876665997879
   - Cols: 8108108737859668
   - K rows (87): 58765654787767
   - K cols (87): 78597536757667

2. KDFs probados:
   - SHA256(concat)
   - MD5(concat)
   - XOR de SHA256(item_i)
   - Concat con espacios " "
   - Concat con ":" o "-"
   - OpenSSL EVP_BytesToKey con MD5 y SHA256

3. Targets:
   - COSMIC (ct_cosmic.txt)
   - SALPH (ct_salphaseion.txt)
   - P32 (ct_p32_trailing.txt)
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    b64 = "".join((BASE_DIR / name).read_text(encoding="utf-8").split())
    return base64.b64decode(b64)

TARGETS = [
    ("COSMIC", load_ct("ct_cosmic.txt")),
    ("SALPH",  load_ct("ct_salphaseion.txt")),
    ("P32",    load_ct("ct_p32_trailing.txt")),
]

def evp_md5(password: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(password: bytes, salt: bytes):
    d = hashlib.sha256(password + salt).digest()
    d2 = hashlib.sha256(d + password + salt).digest()
    return d, d2[:16]

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 8:
        return False
    pr52 = sum(1 for b in body[:52] if 32 <= b <= 126) / min(len(body), 52)
    pr_all = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr_all >= 0.85 or (len(body) >= 51 and pr52 >= 0.90)

def try_decrypt(label: str, pw_bytes: bytes, pw_hex_str: str | None = None):
    hits = []
    variants = [("raw", pw_bytes)]
    if pw_hex_str is not None:
        variants.append(("hex_ascii", pw_hex_str.encode("utf-8")))
        variants.append(("hex_UPPER", pw_hex_str.upper().encode("utf-8")))

    for tname, ct in TARGETS:
        salt = ct[8:16]
        enc = ct[16:]
        for vname, pwb in variants:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(enc) + dec.finalize()
                if check_pt(pt):
                    pad = pt[-1]
                    body = pt[:-pad]
                    hits.append((tname, vname, kname, label, body[:120]))
    return hits

# --- CANDIDATOS ESTRUCTURALES ---

# 1. YellowBluePrimes
ybp_list = [
    "yellowblueprimes",
    "23571113171923",                                      # Primos en k=1..24 (byte indices)
    "23571113171923293137414347535961677173798389",      # 24 primos <= 91 (pi(91)=24)
    "51923711131723",                                      # Y (5,19) + B (2,3,7,11,13,17,23)
    "23711131723519",                                      # B + Y
    "71791511671917233147103127",                          # 0-based spiral primes (8k-1) Y+B
    "72331471031277179151167191",                          # 0-based spiral primes B+Y
    "72331477179103127151167191",                          # 0-based spiral primes en orden
    "111101110011110110010010",                            # Mascara 24 bits
    "f73d92",
    "F73D92",
    "0xf73d92",
    "16203154",
]

# 2. MatrixSumList (Puras de Phase 0 + variantes de área + 86/87)
msl_list = [
    "matrixsumlist",
    "6108766659978798108108737859668",  # Pura Phase 0 (rows + cols)
    "8108108737859668610876665997879",  # Pura Phase 0 (cols + rows)
    "610876665997879",                  # Pura Phase 0 rows
    "8108108737859668",                 # Pura Phase 0 cols
    "6108766549978798108108736759668",  # Con distorsión conejo
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "5876565478776778597536757667",     # Pura K rows + cols
    "5876564378776778597535657667",     # Conejo K rows + cols
]

# 3. LastWordsBeforeArchiChoice
lwb_list = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "thispassword",
    "ireallyhopeyouretheoneciaobellao",
]

# 4. YinYang
yy_list = [
    "yinyang",
    "yingyang",
    "taijitu",
    "86",
    "8686",
    "8785",
    "8587",
    "172",
    "42",
    "101010",
    "104",
    "163",
    "164",
    "fefefe",
    "FEFEFE",
    "66e5b332ed1b9774d193964c993472e1b306ee99324",  # 172 bits CCW K=1
    "3c7f8046c0e1e3c3c630e7c0f630fc38184e70f9c38",
]

print(f"Probando combinaciones: {len(ybp_list)} x {len(msl_list)} x {len(lwb_list)} x {len(yy_list)} = {len(ybp_list)*len(msl_list)*len(lwb_list)*len(yy_list)}")

all_hits = []
tested = 0

# Test 1: Concat directa y con espacio + Hash SHA256 / RAW
for ybp in ybp_list:
    for msl in msl_list:
        for lwb in lwb_list:
            for yy in yy_list:
                # Concat directa
                s1 = ybp + msl + lwb + yy
                h1 = hashlib.sha256(s1.encode("utf-8"))
                hits = try_decrypt(f"CONCAT:{ybp[:6]}|{msl[:6]}|{lwb[:6]}|{yy[:6]}", h1.digest(), h1.hexdigest())
                if hits: all_hits.extend(hits)

                # Concat con espacio
                s2 = f"{ybp} {msl} {lwb} {yy}"
                h2 = hashlib.sha256(s2.encode("utf-8"))
                hits = try_decrypt(f"SPACE:{ybp[:6]}|{msl[:6]}|{lwb[:6]}|{yy[:6]}", h2.digest(), h2.hexdigest())
                if hits: all_hits.extend(hits)

                # XOR de los 4 SHA256 digests
                d1 = hashlib.sha256(ybp.encode("utf-8")).digest()
                d2 = hashlib.sha256(msl.encode("utf-8")).digest()
                d3 = hashlib.sha256(lwb.encode("utf-8")).digest()
                d4 = hashlib.sha256(yy.encode("utf-8")).digest()
                xor_digest = bytes(a ^ b ^ c ^ d for a, b, c, d in zip(d1, d2, d3, d4))
                hits = try_decrypt(f"XOR:{ybp[:6]}|{msl[:6]}|{lwb[:6]}|{yy[:6]}", xor_digest, xor_digest.hex())
                if hits: all_hits.extend(hits)

                tested += 3

print(f"Total pruebas combinadas 4-partes: {tested}")
print(f"Hits encontrados: {len(all_hits)}")
for h in all_hits:
    print("¡¡¡HIT ENCONTRADO!!!", h)

