import base64
import hashlib
from Crypto.Cipher import AES

# Candados oficiales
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

candidatos_arsenal = [
    "BTC",
    "btc",
    "NNCASACORDLLNCOL",
    "LDKCDBNFSBTC",
    "keywon",
    "faedegedaiiehgi",
    "vozjtgcbas",
    "ehebefhdabiabegadaegfeiaiceb",
    "eeehcfggfdafaabeeegffahecegfegg",
    "dbitddbjqqtitqibibitidtbqddi",
    "gtaydk",
    "jvypxa",
    "ufu",
    "tnybgudas"
]

print("Probando secuencias descubiertas del arsenal contra candados...")
for cname, ct in candados.items():
    for pwd in candidatos_arsenal:
        res = test_openssl(ct, pwd)
        if res:
            print(f"[!] CANDADO {cname} ABIERTO con pass '{pwd}': {res}")

print("Prueba completada.")

