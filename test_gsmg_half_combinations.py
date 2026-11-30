import hashlib, ecdsa, base58

TARGET = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

k1_hex = "0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35"
k2_hex = "48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971"
trail_hex = "fc0c1b02"

k1_bytes = bytes.fromhex(k1_hex)
k2_bytes = bytes.fromhex(k2_hex)
trail_bytes = bytes.fromhex(trail_hex)

n = ecdsa.SECP256k1.order
G = ecdsa.SECP256k1.generator

def to_p2pkh(pub_bytes):
    h = hashlib.new('ripemd160', hashlib.sha256(pub_bytes).digest()).digest()
    chk = hashlib.sha256(hashlib.sha256(b'\x00' + h).digest()).digest()[:4]
    return base58.b58encode(b'\x00' + h + chk).decode()

def check_priv(priv_int, label=""):
    if not (1 <= priv_int < n):
        return False
    priv_bytes = priv_int.to_bytes(32, 'big')
    P = priv_int * G
    
    # Compressed
    pub_c = bytes([2 if P.y() % 2 == 0 else 3]) + P.x().to_bytes(32, 'big')
    if to_p2pkh(pub_c) == TARGET:
        print(f"\n" + "★"*60)
        print(f"¡¡¡OBJETIVO GSMG ENCONTRADO (COMPRESSED)!!!")
        print(f"Privkey Hex: {priv_bytes.hex()}")
        print(f"Método: {label}")
        print("★"*60)
        return True
        
    # Uncompressed
    pub_unc = b'\x04' + P.x().to_bytes(32, 'big') + P.y().to_bytes(32, 'big')
    if to_p2pkh(pub_unc) == TARGET:
        print(f"\n" + "★"*60)
        print(f"¡¡¡OBJETIVO GSMG ENCONTRADO (UNCOMPRESSED)!!!")
        print(f"Privkey Hex: {priv_bytes.hex()}")
        print(f"Método: {label}")
        print("★"*60)
        return True
    return False

# 1. Splitting in exact halves (16 bytes each):
# k1 = first half, k2 = better half
print("--- 1. Combinaciones de mitades de 16 bytes (128 bits) ---")
cands_16 = [
    (k1_bytes[:16] + k2_bytes[:16], "k1_first16 + k2_first16"),
    (k1_bytes[:16] + k2_bytes[16:], "k1_first16 + k2_last16"),
    (k1_bytes[16:] + k2_bytes[:16], "k1_last16 + k2_first16"),
    (k1_bytes[16:] + k2_bytes[16:], "k1_last16 + k2_last16"),
    (k2_bytes[:16] + k1_bytes[:16], "k2_first16 + k1_first16"),
    (k2_bytes[:16] + k1_bytes[16:], "k2_first16 + k1_last16"),
    (k2_bytes[16:] + k1_bytes[:16], "k2_last16 + k1_first16"),
    (k2_bytes[16:] + k1_bytes[16:], "k2_last16 + k1_last16"),
]

for b, lbl in cands_16:
    check_priv(int.from_bytes(b, 'big'), lbl)

# 2. XOR combinations:
print("--- 2. Operaciones XOR y Trail ---")
k1_int = int.from_bytes(k1_bytes, 'big')
k2_int = int.from_bytes(k2_bytes, 'big')
trail_int = int.from_bytes(trail_bytes, 'big')

check_priv(k1_int ^ k2_int, "k1 XOR k2")
check_priv(k1_int ^ k2_int ^ trail_int, "k1 XOR k2 XOR trail")
check_priv((k1_int ^ k2_int) ^ (trail_int << 224), "k1 XOR k2 XOR (trail << 224)")

# 3. ECDH multiplicative point:
# P = k1 * (k2 * G) = (k1 * k2 mod n) * G
print("--- 3. Operaciones de Curva Elíptica (ECDH / Producto) ---")
check_priv((k1_int * k2_int) % n, "k1 * k2 mod n")
check_priv((k1_int * pow(k2_int, -1, n)) % n, "k1 / k2 mod n")
check_priv((k2_int * pow(k1_int, -1, n)) % n, "k2 / k1 mod n")

# Point multiplication ECDH X-coord:
P1 = k1_int * G
P2 = k2_int * G
# Shared secret point S = k1 * P2 = k2 * P1
S = k1_int * P2
check_priv(S.x(), "ECDH shared point X-coord")
check_priv(S.y(), "ECDH shared point Y-coord")
check_priv(int.from_bytes(hashlib.sha256(S.x().to_bytes(32, 'big')).digest(), 'big'), "SHA256(ECDH_x)")

# 4. Hashes and HMAC:
print("--- 4. Funciones Hash y HMAC ---")
hashes = [
    (hashlib.sha256(k1_bytes + k2_bytes).digest(), "sha256(k1 + k2)"),
    (hashlib.sha256(k2_bytes + k1_bytes).digest(), "sha256(k2 + k1)"),
    (hashlib.sha256(k1_bytes + k2_bytes + trail_bytes).digest(), "sha256(k1 + k2 + trail)"),
    (hashlib.sha256(k2_bytes + k1_bytes + trail_bytes).digest(), "sha256(k2 + k1 + trail)"),
    (hashlib.sha256(trail_bytes + k1_bytes + k2_bytes).digest(), "sha256(trail + k1 + k2)"),
    (hashlib.new('ripemd160', k1_bytes + k2_bytes).digest().rjust(32, b'\x00'), "ripemd160(k1+k2)"),
]

import hmac
hashes.append((hmac.new(k1_bytes, k2_bytes, hashlib.sha256).digest(), "hmac_sha256(k1, k2)"))
hashes.append((hmac.new(k2_bytes, k1_bytes, hashlib.sha256).digest(), "hmac_sha256(k2, k1)"))
hashes.append((hmac.new(trail_bytes, k1_bytes + k2_bytes, hashlib.sha256).digest(), "hmac_sha256(trail, k1+k2)"))

for h_bytes, lbl in hashes:
    check_priv(int.from_bytes(h_bytes, 'big'), lbl)

print("Finalizadas pruebas canónicas en GSMG.")

