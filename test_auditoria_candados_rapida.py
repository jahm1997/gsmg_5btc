import json
import hashlib
from Crypto.Cipher import AES

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']

print("=== INICIANDO AUDITORIA CRIPTOANALITICA DE 3 PRUEBAS ===")

# Revisar los textos que arroja s0 nativo:
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diff = [(ord(dbbi[i]) - ord('a') - (ord(M91_real[i].lower()) - ord('a'))) % 26 for i in range(91)]
s0 = "".join([chr(ord('a') + x) for x in diff])

# 1. En dbbi: palabras completas en s0 nativo:
# pos 21..27: youwon
# pos 71..75: desk
# Que hay entre 27 y 71?
segmento_medio = s0[27:71]
print(f"Segmento medio nativo (44 chars):\n{segmento_medio}")

# Probar si alguna palabra clave o clave de AES abre salph_inner o p32_trailing:
candados = {}
try:
    with open('ct_salphaseion.txt', 'rb') as f:
        candados['salph_inner'] = f.read()
except:
    pass

try:
    with open('ct_p32_trailing.txt', 'rb') as f:
        candados['p32_trailing'] = f.read()
except:
    pass

print(f"Candados cargados: {list(candados.keys())}")

def try_openssl_aes(ct_raw, passphrase):
    # Formato OpenSSL: Salted__ (8 bytes) + salt (8 bytes) + ciphertext
    if len(ct_raw) < 16 or ct_raw[:8] != b'Salted__':
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    
    # Derivacion EVP_BytesToKey con MD5 (OpenSSL legacy clasico de 2019)
    # y SHA256 (OpenSSL 1.1.0+)
    pwd_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    
    for hash_name in ['md5', 'sha256']:
        # Derivar 32 bytes de key + 16 bytes de IV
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
            # Validar padding PKCS#7
            pad_len = pt[-1]
            if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
                pt_clean = pt[:-pad_len]
                # Ver si es ASCII legible
                if all(32 <= b <= 126 or b in (10, 13) for b in pt_clean):
                    return (hash_name, pt_clean.decode('utf-8', errors='ignore'))
        except Exception:
            pass
    return None

candidatos_pass = [
    "youwon",
    "desk",
    "youwondesk",
    "youwon_desk",
    "you won desk",
    "vic",
    "voz",
    "youwonx",
    "s0",
    s0,
    s0[21:75],
    "enter",
    "thispassword",
    "ourfirsthintisyourlastcommand"
]

print("\nProbando candidatos de dbbi contra candados:")
for name, ct in candados.items():
    for p in candidatos_pass:
        res = try_openssl_aes(ct, p)
        if res:
            print(f"!!! EXITO candado {name} con pass '{p}': {res} !!!")

print("Auditoria de prueba rapida completada.")

