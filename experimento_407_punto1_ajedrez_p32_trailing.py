# experimento_407_punto1_ajedrez_p32_trailing.py
import sys
import os
import hashlib
import base64
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    raw = f.read().strip()

blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]
print(f"ct_p32_trailing: Salt={salt.hex()}, CT={len(ct)} bytes")

# Generemos candidatos derivados estrictamente del punto 1:
# 1. Directivas de ajedrez y posiciones
candidatos = set()

# Variaciones de ajedrez y piezas
chess_terms = [
    "One for one, four for one",
    "One for one, four for one.",
    "one for one, four for one",
    "one for one four for one",
    "oneforonefourforone",
    "1 for 1, 4 for 1",
    "1for14for1",
    "One for one",
    "four for one",
    "1 for 1",
    "4 for 1",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the universe",
    "A fubcd-king & oracle-queen, thingky mvps",
    "fubcd-king & oracle-queen, thingky mvps",
    "fubcd king & oracle queen thingky mvps",
    "fubcdkingoraclequeenthingkymvps",
    "fubcd-king",
    "oracle-queen",
    "thingky mvps",
    "thingkymvps",
    "sad board",
    "as wide as the universe",
    "Raising the stakes without extra chances of winning",
    "Raising the stakes without extra chances of winning.",
    "raising the stakes without extra chances of winning",
    "raisingthestakeswithoutextrachancesofwinning",
    "strategic position",
    "beautiful strategic position",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "fubcdoralethingkymvpsjqzxw",
    # M91 completo y partes
    "IN CASE YOU MANAGE TO CRACK THIS THE FIRST PART OF THE CIPHER IS SO V AS YOU THINK IT IS AND IT IS NOT SO JUST KEEP ON",
    "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUTHINKITISANDITISNOTSOJUSTKEEPON",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "theprivatekeysbelongtohalfandbetterhalf",
    "half and better half",
    "halfandbetterhalf",
    "FUNDS TO LIVE",
    "fundstolive",
    # Combinaciones ajedrez + Beaufort
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "THEMATRIXHASYOUciaobellao",
    "thematrixhasyouciaobellao",
    "FUBCDORALETHINGKYMVPSJQZXWciaobellao",
    # Conexiones con 144, b = 12
    "144, b = 12",
    "144, b=12",
    "144",
    "b=12",
    "144ciaobellao",
    "144b=12",
    "144b12",
    "hundred fourty",
    "hundred forty",
    "hundredfourty",
    "worth hundred fourty of the investment",
    "worthhundredfourtyoftheinvestment"
]

for term in chess_terms:
    candidatos.add(term)
    candidatos.add(term.lower())
    candidatos.add(term.upper())
    clean = term.replace(" ", "").replace(",", "").replace(".", "").replace("-", "").replace("&", "")
    candidatos.add(clean)
    candidatos.add(clean.lower())
    candidatos.add(clean.upper())
    # Hash SHA256 hex del termino y de su version limpia
    candidatos.add(hashlib.sha256(term.encode()).hexdigest())
    candidatos.add(hashlib.sha256(clean.encode()).hexdigest())
    candidatos.add(hashlib.sha256(clean.lower().encode()).hexdigest())

# Anadir combinaciones de dos terminos clave
pares_clave = [
    ("One for one, four for one", "ciaobellao"),
    ("One for one, four for one", "THEMATRIXHASYOU"),
    ("FUBCDORA.LETHINGKYMVPS.JQZXW", "THEMATRIXHASYOU"),
    ("FUBCDORA.LETHINGKYMVPS.JQZXW", "144, b = 12"),
    ("THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF", "ciaobellao"),
    ("THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF", "144, b = 12"),
    ("144, b = 12", "ciaobellao"),
    ("Raising the stakes without extra chances of winning", "ciaobellao")
]

for p1, p2 in pares_clave:
    for sep in ["", " ", "\n"]:
        c = f"{p1}{sep}{p2}"
        candidatos.add(c)
        candidatos.add(c.lower())
        c_clean = c.replace(" ", "").replace(",", "").replace(".", "").replace("-", "")
        candidatos.add(c_clean)
        candidatos.add(hashlib.sha256(c_clean.lower().encode()).hexdigest())

print(f"Total candidatos generados para Punto 1: {len(candidatos)}")

def evp_key_iv(password_bytes, salt_bytes, kdf_name):
    dg = hashlib.md5 if kdf_name == "md5" else hashlib.sha256
    d = b""
    d_i = b""
    while len(d) < 48:
        h = dg()
        if d_i:
            h.update(d_i)
        h.update(password_bytes)
        h.update(salt_bytes)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

hits = []
for cand in candidatos:
    b_cand = cand.encode('utf-8', errors='ignore')
    for kdf in ["sha256", "md5"]:
        k, iv = evp_key_iv(b_cand, salt, kdf)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt_un = pt[:-pad]
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[PAD HIT!] KDF={kdf} Ratio={ratio:.2f} Len={len(pt_un)} Cand={cand[:40]}")
            if ratio > 0.60:
                print(f"*** HIT VALIDO EN CT_P32_TRAILING ***: {pt_un}")
                hits.append((cand, kdf, pt_un))

print(f"\nEvaluacion de Punto 1 completada. Hits validos legibles: {len(hits)}")

