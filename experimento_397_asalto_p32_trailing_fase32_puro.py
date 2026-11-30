# experimento_397_asalto_p32_trailing_fase32_puro.py
import sys
import os
import hashlib
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    raw = f.read().strip()

blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]
print(f"ct_p32_trailing: Salt={salt.hex()}, CT={len(ct)} bytes")

# Generador de candidatos directamente de la Fase 3.2:
candidatos = set()

# 1. Frases del monologo y de Fase 3.2
textos_base = [
    "I've been waiting for you. You have many questions, and although the process has altered your consciousness, you remain irrevocably human.",
    "am I here? Wake up, you... I've designed you a beautiful strategic position. One for one, four for one.",
    "One for one, four for one",
    "One for one, four for one.",
    "One for one",
    "four for one",
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the universe",
    "Raising the stakes without extra chances of winning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the universe",
    "fubcd-king & oracle-queen, thingky mvps",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "fubcdoralethingkymvpsjqzxw",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "IN CASE YOU MANAGE TO CRACK THIS THE FIRST PART OF THE CIPHER IS SO V AS YOU THINK IT IS AND IT IS NOT SO JUST KEEP ON",
    "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUYHINKITISANDITISNOTSOJUSTKEEPON",
    "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOSAYOUTHINKITISANDITISNOTSOJUSTKEEPON",
    "ciaobellao",
    "ciaobella",
    "ciao bella",
    "ciao bella!",
    "worth hundred fourty of the investment",
    "hundred fourty",
    "hundred forty",
    "144, b = 12",
    "144, b=12",
    "144",
    "b=12",
    "b = 12",
    "twentythreecipherssixteenencryptionssevenintertwinedpasswordsbruteforcingmightberequired",
    "twenty three ciphers sixteen encryptions seven intertwined passwords bruteforcing might be required",
    "yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthispuzzle",
    "the system is worth hundred fourty of the investment",
    "you have no control",
    "the problem is choice",
    "moment of truth",
    "tothemomentoftruth",
    "whereinyouwillunderstandthatthesystemisworthhundredfourtyoftheinvestment",
]

# Variaciones de formato para cada texto:
for t in textos_base:
    candidatos.add(t)
    candidatos.add(t.lower())
    candidatos.add(t.upper())
    candidatos.add(t.replace(" ", ""))
    candidatos.add(t.replace(" ", "").lower())
    candidatos.add(t.replace(".", "").replace(",", "").replace("'", ""))
    candidatos.add(t.replace(".", "").replace(",", "").replace("'", "").lower())
    candidatos.add(t.replace(".", "").replace(",", "").replace("'", "").replace(" ", "").lower())
    # Hash sha256 hex del texto
    h = hashlib.sha256(t.encode()).hexdigest()
    candidatos.add(h)
    h_clean = hashlib.sha256(t.replace(" ", "").lower().encode()).hexdigest()
    candidatos.add(h_clean)

# Combinaciones de pares relevantes:
candidatos.add("THEMATRIXHASYOUciaobellao")
candidatos.add("thematrixhasyouciaobellao")
candidatos.add("FUBCDORALETHINGKYMVPSJQZXWciaobellao")
candidatos.add("144ciaobellao")
candidatos.add("b=12ciaobellao")
candidatos.add("Oneforonefourforoneciaobellao")

print(f"Total de candidatos a probar contra ct_p32_trailing: {len(candidatos)}")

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
        # Check PKCS#7
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt_un = pt[:-pad]
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[PAD HIT!] KDF={kdf} Ratio={ratio:.2f} Len={len(pt_un)} Cand={cand[:40]}")
            if ratio > 0.60:
                print(f"*** POSIBLE CRACK EXITOSO *** Plaintext: {pt_un}")
                hits.append((cand, kdf, pt_un))

print(f"\nEvaluacion completada. Hits validos legibles: {len(hits)}")

