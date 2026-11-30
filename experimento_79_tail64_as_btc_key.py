# -*- coding: utf-8 -*-
"""
Experimento 79: Evaluacion de tail_64 (64 chars) como semilla o clave privada de Bitcoin
contra las dos direcciones objetivo:
- 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe (~1.256 BTC)
- 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa (~3.75 BTC)
"""
import hashlib
from Crypto.PublicKey import ECC
from ecdsa import SigningKey, SECP256k1

ADDR_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
TARGETS = {ADDR_GSMG, ADDR_LUCY}

TAIL_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
DIFF_FWD = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def b58encode(b: bytes) -> str:
    n = int.from_bytes(b, "big")
    res = []
    while n > 0:
        n, r = divmod(n, 58)
        res.append(B58_ALPHABET[r])
    pad = 0
    for byte in b:
        if byte == 0: pad += 1
        else: break
    return "1" * pad + "".join(reversed(res))

def privkey_to_addrs(priv_bytes: bytes):
    if len(priv_bytes) != 32:
        return []
    val = int.from_bytes(priv_bytes, "big")
    if val == 0 or val >= SECP256k1.order:
        return []
    sk = SigningKey.from_secret_exponent(val, curve=SECP256k1)
    vk = sk.verifying_key
    # Uncompressed: 0x04 + X + Y
    pub_uncomp = b"\x04" + vk.to_string()
    # Compressed: 0x02 / 0x03 + X
    x = vk.to_string()[:32]
    y_last = vk.to_string()[-1]
    pub_comp = (b"\x02" if y_last % 2 == 0 else b"\x03") + x

    addrs = []
    for pub, is_comp in [(pub_uncomp, False), (pub_comp, True)]:
        h1 = hashlib.sha256(pub).digest()
        h2 = hashlib.new("ripemd160", h1).digest()
        vh = b"\x00" + h2
        chk = hashlib.sha256(hashlib.sha256(vh).digest()).digest()[:4]
        addr = b58encode(vh + chk)
        addrs.append((addr, is_comp))
    return addrs

candidates_32b = []

# 1. Hashes directos SHA-256
strings_to_hash = [
    TAIL_64, DIFF_FWD, DBBI, M91,
    "vicyouwon" + TAIL_64,
    "youwon" + TAIL_64,
    TAIL_64.upper(), DIFF_FWD.upper(),
    "vic", "youwon", "vicyouwon",
]
for s in strings_to_hash:
    h1 = hashlib.sha256(s.encode("utf-8")).digest()
    candidates_32b.append((h1, f"sha256({s[:25]})"))
    h2 = hashlib.sha256(h1).digest()
    candidates_32b.append((h2, f"sha256x2({s[:25]})"))

# 2. Base26 decode de TAIL_64 mod N y mod 2^256
val_base26 = 0
for ch in TAIL_64:
    val_base26 = val_base26 * 26 + (ord(ch) - ord('a'))

mod_n = val_base26 % SECP256k1.order
candidates_32b.append((mod_n.to_bytes(32, "big"), "tail64_base26_mod_N"))

mod_256 = val_base26 % (2**256)
candidates_32b.append((mod_256.to_bytes(32, "big"), "tail64_base26_mod_2^256"))

# Inverso
val_base26_rev = 0
for ch in reversed(TAIL_64):
    val_base26_rev = val_base26_rev * 26 + (ord(ch) - ord('a'))
mod_n_rev = val_base26_rev % SECP256k1.order
candidates_32b.append((mod_n_rev.to_bytes(32, "big"), "tail64_base26_rev_mod_N"))

# 3. Emparejamiento de los 64 chars en 32 bytes (2 chars -> 1 byte)
# Formas: ch1*26 + ch2 mod 256; ch1*16 + ch2; etc.
b32_mod256 = bytes(((ord(TAIL_64[i*2]) - ord('a')) * 26 + (ord(TAIL_64[i*2+1]) - ord('a'))) % 256 for i in range(32))
candidates_32b.append((b32_mod256, "tail64_pairs_26_mod256"))

hits_btc = 0
print(f"Probando {len(candidates_32b)} candidatos de claves privadas directas...")
for priv, label in candidates_32b:
    addrs = privkey_to_addrs(priv)
    for addr, is_comp in addrs:
        if addr in TARGETS:
            print(f"[¡¡¡MATCH ON-CHAIN BITCOIN!!!] {label} (compressed={is_comp}) -> {addr}")
            print(f"  CLAVE PRIVADA (HEX): {priv.hex()}")
            hits_btc += 1

print(f"Total pruebas Bitcoin: {len(candidates_32b)*2} | Matches on-chain: {hits_btc}")

