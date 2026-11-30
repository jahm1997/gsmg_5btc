import time, hashlib
from cryptography.hazmat.primitives.asymmetric import ec
try:
    import coincurve
    print("coincurve: SI")
except ImportError:
    print("coincurve: NO")

t0 = time.time()
for i in range(1, 501):
    ec.derive_private_key(i, ec.SECP256K1()).public_key()
print(f"500 cryptography derive_private_key: {time.time()-t0:.3f}s")
