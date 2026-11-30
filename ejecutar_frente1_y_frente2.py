import json
import base64
import hashlib
from Crypto.Cipher import AES

# Cargar bloques
with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

faed = bloques['faed'] # 570 chars
dbbi = bloques['dbbi'] # 91 chars

# Cargar candados decodificados de Base64
candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), ('ct_p32_trailing.txt', 'p32_trailing')]:
    with open(fname, 'rb') as f:
        candados[cname] = base64.b64decode(f.read().strip())

print("="*80)
print("FRENTE 1: DECODIFICACION DE 5 BITS DE FAED (32 ESTADOS COMPLETOS SIN HUECOS)")
print("="*80)

vocales = {'a', 'e', 'i'}
bits_voc0 = "".join(['1' if c in vocales else '0' for c in faed])
bits_voc1 = "".join(['0' if c in vocales else '1' for c in faed])

# Alfabetos de 32 caracteres exactos:
base32_alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
bech32_alpha = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"

def decode_5bit(bitstr, alpha):
    res = []
    for i in range(0, len(bitstr), 5):
        chunk = bitstr[i:i+5]
        if len(chunk) == 5:
            val = int(chunk, 2)
            res.append(alpha[val % len(alpha)])
    return "".join(res)

for name_bits, bstr in [("Vocal=1, Consonante=0", bits_voc0), ("Vocal=0, Consonante=1", bits_voc1)]:
    print(f"\n--- Probando asignacion de bits: {name_bits} ---")
    b32_text = decode_5bit(bstr, base32_alpha)
    bech_text = decode_5bit(bstr, bech32_alpha)
    print(f"Base32 (114 chars):\n  {b32_text}")
    print(f"Bech32 Bitcoin (114 chars):\n  {bech_text}")

# Probar convertir los 570 bits a 71 bytes crudos
print("\n--- Conversion de los 570 bits a 71 bytes crudos ---")
for name_bits, bstr in [("Vocal=1, Consonante=0", bits_voc0), ("Vocal=0, Consonante=1", bits_voc1)]:
    raw_bytes = []
    for i in range(0, 568, 8):
        byte_chunk = bstr[i:i+8]
        raw_bytes.append(int(byte_chunk, 2))
    b_arr = bytes(raw_bytes)
    print(f"{name_bits} -> Hex ({len(b_arr)} bytes): {b_arr.hex()}")
    printable_str = "".join([chr(b) if 32 <= b <= 126 else '.' for b in b_arr])
    print(f"ASCII correspondiente: {printable_str}")


# =========================================================================
# FRENTE 2: ATAQUE DE LLAVE A salph_inner Y p32_trailing (OPENSSL AES-256-CBC)
# =========================================================================
print("\n" + "="*80)
print("FRENTE 2: ATAQUE DE LLAVE A salph_inner Y p32_trailing (OPENSSL AES-256-CBC)")
print("="*80)

def decrypt_openssl(ct_raw, passphrase):
    if len(ct_raw) < 16 or ct_raw[:8] != b'Salted__':
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    pwd_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    
    for hash_name in ['sha256', 'md5', 'sha512', 'sha1']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hash_name)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        key = d[:32]
        iv = d[32:48]
        
        try:
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:
                    return (hash_name, pt_clean.decode('utf-8', errors='ignore'))
        except Exception:
            pass
    return None

candidatos_frente2 = [
    # Directiva exacta de SalPhaseIon
    "ourfirsthintisyourlastcommand",
    "thispassword enter",
    "thispasswordenter",
    "enter thispassword",
    "youwon desk",
    "youwondesk",
    "desk youwon",
    "you won desk",
    "you won",
    "desk",
    "shabefanstoo",
    "withoutfurtherado",
    "the seed is planted",
    "salvation",
    "salphaseion",
    # Cruzadas con ajedrez y comandos de terminal
    "help",
    "cat",
    "ls",
    "echo",
    "login",
    "root",
    "admin",
    "user",
    "exit",
    "quit",
    "clear",
    "ssh",
    "su",
    # Concatenaciones
    "ourfirsthintisyourlastcommand enter",
    "ourfirsthintisyourlastcommandenter",
    "youwon enter",
    "desk enter",
    "youwondesk enter",
    "thispassword youwon desk",
    "thispassword youwondesk",
    "thispassword\nenter",
    "youwon\ndesk",
    # Ajedrez de Fase 3.2
    "e4",
    "e2e4",
    "d4",
    "d2d4",
    "Nf3",
    "checkmate",
    "mate",
    "queen",
    "king",
    "ciaobellao",
    # Variantes con BTC descubiertas en Frente 1
    "BTC",
    "btc",
    "LDKCDBNFSBTC",
    "youwon btc",
    "youwon desk btc"
]

print(f"Probando {len(candidatos_frente2)} contraseñas maestras contra ambos candados...")
hits = []
for cname, ct in candados.items():
    for pwd in candidatos_frente2:
        res = decrypt_openssl(ct, pwd)
        if res:
            hits.append((cname, pwd, res))
            print(f"\n[!!!] CANDADO ABIERTO: {cname} [!!!]")
            print(f"Passphrase: '{pwd}' (Hash: {res[0]})")
            print(f"Texto plano descifrado:\n{res[1]}")

if not hits:
    print("Ninguna de las llaves directas de la lista abrió los candados de 80 bytes.")

print("\n" + "="*80)
print("EJECUCION COMPLETADA")
print("="*80)
