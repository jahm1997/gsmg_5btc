import hashlib
import ecdsa

# Wallets oficiales del puzzle
WALLET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
WALLET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BB5BF5670AAC9C297

def pubkey_to_address(pubkey_bytes: bytes) -> str:
    sha = hashlib.sha256(pubkey_bytes).digest()
    r160 = hashlib.new('ripemd160', sha).digest()
    ext = b"\x00" + r160
    chk = hashlib.sha256(hashlib.sha256(ext).digest()).digest()[:4]
    b58_alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(ext + chk, 'big')
    res = ""
    while num > 0:
        num, rem = divmod(num, 58)
        res = b58_alphabet[rem] + res
    for b in ext + chk:
        if b == 0:
            res = "1" + res
        else:
            break
    return res

def priv_to_address(k: int, compressed=True) -> str:
    if not (1 <= k < SECP256K1_N):
        return ""
    sk = ecdsa.SigningKey.from_secret_exponent(k, curve=ecdsa.SECP256k1)
    vk = sk.verifying_key
    if compressed:
        pub = (b"\x02" if vk.pubkey.point.y() % 2 == 0 else b"\x03") + vk.pubkey.point.x().to_bytes(32, 'big')
    else:
        pub = b"\x04" + vk.pubkey.point.x().to_bytes(32, 'big') + vk.pubkey.point.y().to_bytes(32, 'big')
    return pubkey_to_address(pub)

print("=== RUTA B: TEST DE ESCALARES SECP256K1 DIRECTOS ===")

# Candidatos exactos derivados de los ingredientes
cands = [
    # 1. yellowblueprimes
    479484, 484479, 963, 5, 231836,
    # 2. matrixsumlist
    6108766549978798108108736759668,
    # 3. Hash SHA256 de los 3 ingredientes
    int(hashlib.sha256(b"4794846108766549978798108108736759668ciaobellao").hexdigest(), 16) % SECP256K1_N,
    int(hashlib.sha256(b"479484 6108766549978798108108736759668 ciaobellao").hexdigest(), 16) % SECP256K1_N,
    # 4. Hash SHA256 con 'thispassword'
    int(hashlib.sha256(b"thispassword").hexdigest(), 16) % SECP256K1_N,
    int(hashlib.sha256(b"ciaobellao").hexdigest(), 16) % SECP256K1_N,
    # 5. Pasaporte de Neo
    int(hashlib.sha256(b"11SEP01").hexdigest(), 16) % SECP256K1_N
]

hits = []
for k in cands:
    for comp in [True, False]:
        addr = priv_to_address(k, comp)
        if addr in (WALLET_HALF, WALLET_LUCY):
            hits.append((k, comp, addr))

print(f"Total escalares evaluados directamente contra las 2 wallets: {len(cands)*2}")
print(f"Hits directos en blockchain: {len(hits)}")

