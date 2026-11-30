import ecdsa
import hashlib
import base58

TARGET_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
n = ecdsa.SECP256k1.order
G = ecdsa.SECP256k1.generator

k1 = int("0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35", 16)
k2 = int("48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971", 16)
trail = int("fc0c1b02", 16)

def b58c(b):
    h = hashlib.sha256(hashlib.sha256(b).digest()).digest()[:4]
    return base58.b58encode(b + h).decode()

def priv_to_addr(k_val):
    P = k_val * G
    pk = bytes([2 if P.y() % 2 == 0 else 3]) + P.x().to_bytes(32, 'big')
    h160 = hashlib.new('ripemd160', hashlib.sha256(pk).digest()).digest()
    return b58c(b'\x00' + h160)

print("Buscando combinaciones lineales a*k1 + b*k2 + c*trail...")
found = False
for a in range(-20, 21):
    for b in range(-20, 21):
        if a == 0 and b == 0: continue
        for c in [-1, 0, 1, 2, 7, -7]:
            k_cand = (a * k1 + b * k2 + c * trail) % n
            if k_cand != 0:
                addr = priv_to_addr(k_cand)
                if addr == TARGET_ADDR:
                    print(f"¡¡¡ENCONTRADO!!! a={a}, b={b}, c={c}")
                    print(f"Key: {hex(k_cand)}")
                    found = True
                    break
        if found: break
    if found: break

if not found:
    print("No hubo coincidencia en el rango lineal [-20, 20].")

