import json
import base64
import hashlib
from Crypto.Cipher import AES

# Cargar candados de 80 bytes (96 bytes decodificados de Base64)
candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), ('ct_p32_trailing.txt', 'p32_trailing'), ('ct_cosmic.txt', 'ct_cosmic')]:
    with open(fname, 'rb') as f:
        candados[cname] = base64.b64decode(f.read().strip())

def test_openssl(ct_raw, pwd):
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    pwd_bytes = pwd.encode('utf-8')
    for hname in ['sha256', 'md5']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:
                    return (hname, pt_clean.decode('utf-8', errors='ignore'))
        except:
            pass
    return None

# Ensamblajes de prueba cruzando las 4 islas de dbbi y pistas
candidatos_reales = [
    # Las 4 islas de dbbi
    "youwon quit desk seeds",
    "youwon quit desk",
    "you won quit desk",
    "you won quit desk seeds",
    "quit desk",
    "quit desk seeds",
    "youwon",
    "desk",
    "quit",
    "seeds",
    # Cruzadas con BTC del hallazgo Bacon
    "youwon btc",
    "you won btc",
    "desk btc",
    "seeds btc",
    "quit btc",
    "youwon quit desk seeds btc",
    # Directiva con enter
    "youwon\nquit\ndesk\nseeds",
    "youwon enter",
    "quit enter",
    "desk enter",
    "seeds enter",
    # Frases de autor
    "the seed is planted",
    "the seeds are planted",
    "these盤isplanted"
]

print(f"Probando {len(candidatos_reales)} candidatos exactos sobre los 3 candados...")
hit = False
for cname, ct in candados.items():
    for p in candidatos_reales:
        res = test_openssl(ct, p)
        if res:
            hit = True
            print(f"[!] CANDADO {cname} ABIERTO: Pass='{p}' (Hash: {res[0]})")
            print(f"    Texto plano:\n{res[1]}")

if not hit:
    print("Ninguna variante directa abrió los candados.")

print("Auditoria finalizada.")

