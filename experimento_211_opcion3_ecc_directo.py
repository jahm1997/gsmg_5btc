from ecdsa import SECP256k1
import hashlib, base58

n = SECP256k1.order
G = SECP256k1.generator

# GSMG Prize target public key: 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
PX_GSMG = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY_GSMG = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

# Target Lucy address: 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
# Hash160 of Lucy address:
lucy_addr_bytes = base58.b58decode_check("17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa")
lucy_hash160 = lucy_addr_bytes[1:] # 20 bytes

def hash160(b):
    return hashlib.new('ripemd160', hashlib.sha256(b).digest()).digest()

def check_scalar(k, desc=""):
    if not (0 < k < n): return False
    P = k * G
    # Check GSMG
    if P.x() == PX_GSMG and P.y() == PY_GSMG:
        print(f"\n🎉🎉🎉 ¡¡¡CLAVE PRIVADA DEL PREMIO ENCONTRADA EN secp256k1!!! 🎉🎉🎉")
        print(f"Desc: {desc}")
        print(f"Scalar k (hex): {hex(k)}")
        priv_bytes = k.to_bytes(32, 'big')
        wif_c = base58.b58encode_check(b'\x80' + priv_bytes + b'\x01').decode()
        print(f"WIF Comprimida: {wif_c}")
        return True

    # Check Lucy
    pub_comp = (b'\x02' if P.y() % 2 == 0 else b'\x03') + P.x().to_bytes(32, 'big')
    if hash160(pub_comp) == lucy_hash160:
        print(f"\n🎉🎉🎉 ¡¡¡CLAVE PRIVADA DE LUCY ENCONTRADA EN secp256k1!!! 🎉🎉🎉")
        print(f"Desc: {desc}")
        print(f"Scalar k (hex): {hex(k)}")
        return True
    return False

# Assemble candidate phrases from all stages
phrases = [
    # Genesis & Core
    "gsmg.io/theseedisplanted", "theseedisplanted", "the seed is planted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac40783f98c8c7f078a6d4b584eb2f208c2a9a8be177b9666cf403cfb069d2a",
    # Tokens
    "matrixsumlist", "6108766549978798108108736759668", "610876654997879", "8108108736759668",
    "lastwordsbeforearchichoice", "yourselfselfgoodlucknever", "selfgoodlucknever", "goodlucknever", "never",
    "thispassword", "this password",
    "yellowblueprimes", "51923711131723", "23711131723519", "2476", "100", "42", "#fefefe", "104",
    "yinyang", "yingyang", "yin yang", "lucy", "betterhalf",
    "Cosmic Duality", "cosmicduality", "Cosmic Duality: Mysteries of the Unknown",
    "The lights are off.", "The lights are off", "thelightsareoff",
    "Nine years of chaos ended. One mystery remains.",
    "Follow the white rabbit", "followthewhiterabbit",
    "Globally Supporting My Generation", "globally supporting my generation",
    "WARNING: carrier anomaly", "Trace program: running", "SYSTEM FAILURE",
    "Nice to see you around! Good luck little bunny hunter ;)",
    "little bunny hunter", "bunny hunter",
    "oeedsplanted", "gsmg.i/thsei",
]

# Recipe combos
recipes = []
for yb in ["yellowblueprimes", "2476", "100", "51923711131723"]:
    for ms in ["matrixsumlist", "6108766549978798108108736759668"]:
        for ac in ["lastwordsbeforearchichoice", "goodlucknever"]:
            for yy in ["yinyang", "lucy", "betterhalf", "oeedsplanted"]:
                for sep in ["", " "]:
                    recipes.append(f"{yb}{sep}{ms}{sep}{ac}{sep}{yy}")

all_cands = phrases + recipes
print(f"Total candidate strings: {len(all_cands)}")

tested = 0
found = False

for s in all_cands:
    tested += 1
    # Hash SHA-256
    h_bytes = hashlib.sha256(s.encode()).digest()
    
    # Big-endian scalar
    k_be = int.from_bytes(h_bytes, 'big')
    if check_scalar(k_be, f"SHA256_BE({s[:30]})"):
        found = True; break
    if check_scalar(n - k_be, f"YinYang_Neg_BE({s[:30]})"):
        found = True; break

    # Little-endian scalar
    k_le = int.from_bytes(h_bytes, 'little')
    if check_scalar(k_le, f"SHA256_LE({s[:30]})"):
        found = True; break
    if check_scalar(n - k_le, f"YinYang_Neg_LE({s[:30]})"):
        found = True; break

    # Double SHA-256 (hash256)
    h2_bytes = hashlib.sha256(h_bytes).digest()
    k2_be = int.from_bytes(h2_bytes, 'big')
    if check_scalar(k2_be, f"hash256_BE({s[:30]})"):
        found = True; break
    if check_scalar(n - k2_be, f"YinYang_hash256_Neg_BE({s[:30]})"):
        found = True; break

print(f"ECC testing finished. Tested {tested} base strings x 6 scalars = {tested * 6} checks. Found: {found}")

