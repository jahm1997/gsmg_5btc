import time, hashlib, base64, os, sys
from cryptography.hazmat.primitives.asymmetric import ec

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cos = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_sal = base64.b64decode(b"".join(f.read().split()))

t0 = time.time()
for i in range(100):
    ec.derive_private_key(i + 1, ec.SECP256K1())
print(f"100x cryptography derive_private_key: {time.time() - t0:.4f}s")

t0 = time.time()
for i in range(100):
    gsmg_oracle.check_secp256k1_privkey((i + 1).to_bytes(32, "big"))
print(f"100x ecdsa check_secp256k1_privkey: {time.time() - t0:.4f}s")

t0 = time.time()
for i in range(100):
    gsmg_oracle.evaluar_candidato_aes(ct_sal, b"test", md="sha256")
print(f"100x AES salphaseion: {time.time() - t0:.4f}s")

t0 = time.time()
for i in range(100):
    gsmg_oracle.evaluar_candidato_aes(ct_cos, b"test", md="sha256")
print(f"100x AES cosmic: {time.time() - t0:.4f}s")
