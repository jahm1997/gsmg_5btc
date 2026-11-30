import base64
import hashlib
from Crypto.Cipher import AES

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

candidatos_50_90 = [
    # Cadenas de las palabras encontradas en 50..90
    "quit fead desk seeds",
    "quit fead desk",
    "fead desk seeds",
    "fead desk",
    "fead seeds",
    "youwon quit fead desk seeds",
    "you won quit fead desk seeds",
    "youwon fead desk",
    "youwon fead",
    "you won fead",
    "fead",
    "quitfeaddeskseeds",
    "quitfeaddesk",
    "feaddesk",
    "feaddeskseeds",
    # Conectores nativos s0
    "werd desk",
    "werd",
    "werdnxydesk",
    "youwon quit werd desk",
    "youwon werd desk seeds",
    "you won werd desk",
    "youwon werd desk",
    # Formato con saltos de linea o enter
    "youwon\nquit\nfead\ndesk\nseeds",
    "fead\nenter",
    "fead enter"
]

print(f"Probando {len(candidatos_50_90)} candidatos derivados del segmento 50..90 contra candados...")
hit = False
for cname, ct in candados.items():
    for p in candidatos_50_90:
        res = test_openssl(ct, p)
        if res:
            hit = True
            print(f"[!] CANDADO {cname} ABIERTO: Pass='{p}' (Hash: {res[0]})")
            print(f"    Texto plano:\n{res[1]}")

if not hit:
    print("Ninguna variante directa de 50..90 abrió los candados.")

print("Fin de prueba.")

