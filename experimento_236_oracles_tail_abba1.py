import base64
import hashlib
from Crypto.Cipher import AES

# Cargar oráculos
def load_oracle(fname):
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_key(cand_bytes_or_str, label=""):
    if isinstance(cand_bytes_or_str, str):
        candidates = [cand_bytes_or_str.encode("utf-8"), cand_bytes_or_str.encode("ascii")]
    else:
        candidates = [cand_bytes_or_str]
    
    hits = []
    for cand in candidates:
        for oname, (salt, ct) in oracles.items():
            # 1. EVP md5
            k, iv = evp_kdf(cand, salt, 'md5')
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                # check PKCS7
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    print(f"🔥 [HIT EVP-MD5] Oracle: {oname} | Cand: {label} | PT: {plain[:60]}")
                    hits.append((oname, "evp-md5", plain))
            except: pass
            
            # 2. EVP sha256
            k, iv = evp_kdf(cand, salt, 'sha256')
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    print(f"🔥 [HIT EVP-SHA256] Oracle: {oname} | Cand: {label} | PT: {plain[:60]}")
                    hits.append((oname, "evp-sha256", plain))
            except: pass
            
            # 3. Direct AES (if 16, 24, 32 bytes)
            if len(cand) in (16, 24, 32):
                for iv_opt in [bytes(16), salt + salt[:8], salt * 2]:
                    try:
                        pt = AES.new(cand, AES.MODE_CBC, iv_opt[:16]).decrypt(ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                            plain = pt[:-pad]
                            print(f"🔥 [HIT Direct-AES] Oracle: {oname} | Cand: {label} | PT: {plain[:60]}")
                            hits.append((oname, "direct-aes", plain))
                    except: pass
    return hits

# Generate candidates from tail_digits and abba1
from test_vic_decode_digits import (
    decode_vic_digits, add_mod10, sub_mod10, filtered_1, filtered_0
)
from experimento_235_tail_abba1_bridge import xor_bits, bytes_xor

print("Testing candidates against oracles...")
candidates_to_test = [
    (decode_vic_digits(add_mod10), "add_mod10_vic"),
    (decode_vic_digits(sub_mod10), "sub_mod10_vic"),
    (decode_vic_digits(filtered_1), "filtered_1_vic"),
    (decode_vic_digits(filtered_0), "filtered_0_vic"),
    (bytes(bytes_xor), "xor_13_bytes"),
    (bytes_xor, "xor_13_bytes_hex"),
    ("jbdtiqbrgveomznb", "middle_16"),
    ("vozijbdtiqbrgveomznbc", "head_21"),
    ("youwon", "youwon"),
    ("xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga", "tail_64")
]

total_tested = 0
for cand, lbl in candidates_to_test:
    if isinstance(cand, list):
        cand = bytes(cand)
    test_key(cand, lbl)
    total_tested += 1

print(f"Tested {total_tested} structured candidates across 4 oracles (EVP-MD5, EVP-SHA256, Direct-AES).")

