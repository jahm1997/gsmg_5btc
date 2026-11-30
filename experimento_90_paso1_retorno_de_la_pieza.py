import hashlib
import base64
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# --- CARGAR ORÁCULOS REALES ---
BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        data = f.read().strip()
    # Si viene en Base64 o binario OpenSSL:
    if data.startswith(b"Salted__"):
        return data
    try:
        decoded = base64.b64decode(data)
        if decoded.startswith(b"Salted__"):
            return decoded
    except Exception:
        pass
    return data

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_ct = load_oracle("ct_cosmic.txt")

print(f"[*] Oráculos cargados:")
print(f"    - salph_inner: {len(salph_ct)} bytes (Salt: {salph_ct[8:16].hex()})")
print(f"    - p32_trailing: {len(p32_ct)} bytes (Salt: {p32_ct[8:16].hex()})")
print(f"    - cosmic: {len(cosmic_ct)} bytes (Salt: {cosmic_ct[8:16].hex()})")

# --- KDF OPENSSL (EVP_BytesToKey con MD5 y SHA256) ---
def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["md5", "sha256"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            # Validar padding PKCS#7
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    # Validar si es texto legible
                    if any(c in valid_pt for c in b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"):
                        # Contar caracteres ASCII imprimibles
                        printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                        if printable / len(valid_pt) > 0.70:
                            print(f"\n🎉🎉🎉 ¡¡¡BINGO EN {name} (KDF {md})!!! 🎉🎉🎉")
                            print(f"Passphrase: {passphrase_bytes}")
                            print(f"Texto plano ({len(valid_pt)} bytes): {valid_pt}")
                            return True
        except Exception:
            pass
    return False

# --- LAS PIEZAS PREVIAS QUE NOS AYUDARON (El Retorno de la Pieza) ---
piezas_base = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "freewill",
    "thematrixhasyou",
    "jacquefresco",
    "heisenbergsuncertaintyprinciple",
    "giveitjustonesecond",
    "causalitySafenetLunaHSM111100x736B000000000000B5KR",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "half",
    "betterhalf",
    "halfandbetterhalf",
    "puzzlepiece",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c59cf54743e49e3ccb543883a45a31a9807a1639d48b789ef6722bc30a9",
    "vicyouwon",
    "youwon",
    "vic",
    "thispassword",
    "enter",
    "shabef anstoo",
    "anstoo",
    "ourfirsthintisyourlastcommand",
    "ciaobella",
    "theone",
    "peertopeer",
    "p2p",
    "peer",
    "peers"
]

print(f"\n[+] Total de piezas semánticas previas identificadas: {len(piezas_base)}")

# 1. PRUEBA DIRECTA CONTRA SALPH_INNER Y P32_TRAILING
print("\n--- [PASO 1.1] Probando cada pieza directamente contra salph_inner y p32_trailing ---")
hits = 0
tested_salph = 0
for p in piezas_base:
    for variant in [p, p.lower(), p.upper(), p.replace(" ", "")]:
        b = variant.encode('utf-8')
        tested_salph += 1
        if try_decrypt(salph_ct, b, f"salph_inner [directo: {variant}]"):
            hits += 1
        if try_decrypt(p32_ct, b, f"p32_trailing [directo: {variant}]"):
            hits += 1
        # Probar también sha256 de la pieza
        h_hex = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        if try_decrypt(salph_ct, h_hex, f"salph_inner [sha256_hex: {variant}]"):
            hits += 1
        if try_decrypt(salph_ct, h_raw, f"salph_inner [sha256_raw: {variant}]"):
            hits += 1
        if try_decrypt(p32_ct, h_hex, f"p32_trailing [sha256_hex: {variant}]"):
            hits += 1
        if try_decrypt(p32_ct, h_raw, f"p32_trailing [sha256_raw: {variant}]"):
            hits += 1

print(f"    Pruebas directas ejecutadas: {tested_salph * 6 * 2} decrypts. Hits: {hits}")

# 2. PRUEBA COMO EL 4TO INGREDIENTE EN COSMIC DUALITY
# Pistas de los primeros 3 ingredientes:
ybp_candidates = [
    "BBBYBBBYBBY",
    "bbbybbbybby",
    "0x776",
    "776",
    "1910",
    "72331477179103127151167191",
    "11101110110"
]

msl_candidates = [
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668"
]

lw_candidates = [
    "ciaobella",
    "theone",
    "ciaobellao"
]

separators = ["", " ", ".", "-"]

print("\n--- [PASO 1.2] Probando cada pieza como 4to ingrediente (yinyang) en la receta de COSMIC ---")
cosmic_tested = 0
for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for p in piezas_base:
                p_clean = p.replace(" ", "")
                for sep in separators:
                    candidate = f"{ybp}{sep}{msl}{sep}{lw}{sep}{p_clean}"
                    cosmic_tested += 1
                    b = candidate.encode('utf-8')
                    if try_decrypt(cosmic_ct, b, f"cosmic [receta: {candidate[:35]}...]"):
                        hits += 1
                    # También sha256 de la combinación
                    h_hex = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h_hex, f"cosmic [receta sha256: {candidate[:35]}...]"):
                        hits += 1

print(f"    Pruebas de Cosmic ejecutadas: {cosmic_tested * 4} decrypts. Hits: {hits}")
print("\n[+] Fin de la ejecución del PASO 1.")

