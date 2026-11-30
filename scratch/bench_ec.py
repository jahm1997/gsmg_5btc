import time, hashlib, os, sys
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

def fast_check(k_bytes: bytes):
    if len(k_bytes) != 32:
        return False, None
    scalar = int.from_bytes(k_bytes, "big")
    if not (1 <= scalar < gsmg_oracle.SECP_N):
        return False, None
    priv = ec.derive_private_key(scalar, ec.SECP256K1())
    pub = priv.public_key()
    u = pub.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    c = pub.public_bytes(Encoding.X962, PublicFormat.CompressedPoint)
    for p in (u, c):
        h = hashlib.new("ripemd160", hashlib.sha256(p).digest()).digest()
        if h == gsmg_oracle.HASH160_HALF:
            return True, "HALF"
        if h == gsmg_oracle.HASH160_LUCY:
            return True, "LUCY"
    return False, None

k1 = hashlib.sha256(b"test1").digest()
assert fast_check(k1) == gsmg_oracle.check_secp256k1_privkey(k1)

t0 = time.time()
for i in range(1, 1001):
    fast_check(i.to_bytes(32, "big"))
print("1000 fast_check:", time.time() - t0)

t0 = time.time()
for i in range(1, 201):
    gsmg_oracle.check_secp256k1_privkey(i.to_bytes(32, "big"))
print("200 ecdsa_check:", time.time() - t0)
