#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Probar la RECETA FINAL del puzzle (Cosmic Duality):
  passphrase = sha256(yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang)
contra el blob cosmic.txt (salt 2d3f6fe06dc950e6) Y el chain4 del usuario (salt 5bbd88ac32481bca).
Se prueban permutaciones, separadores, sha256 del concat, y variantes de 'matrixsumlist'
(filas/columnas del grid). KDF: EVP_BytesToKey MD5 y SHA-256.
"""
import base64, hashlib, itertools
from Crypto.Cipher import AES

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# cosmic.txt oficial (base64) del walkthrough
COSMIC_B64 = ("U2FsdGVkX18tP2/gbclQ5tNZuD4shoV3axuUd8J8aycGCAMoYfhZK0JecHTDpTFedGJh4SJIP66qRtXvo7PTpvsIjwO8prLiC/sNHthxiGMuqIrKoO224rOisFJZgARic7PaJPne4nab8XCFuV3NbfxGX2BUjNkef5hg7nsoadZx08dNyU2b6eiciWiUvu7DSATSFO7IFBiAMz7dDqIETKuGlTAP4EmMQUZrQNtfbJsURATW6V5VSbtZB5RFk0O+IymhstzrQHsU0Bugjv2nndmOEhCxGi/lqK2rLNdOOLutYGnA6RDDbFJUattggELh2SZx+SBpCdbSGjxOap27l9FOyl02r0HU6UxFdcsbfZ1utTqVEyNs91emQxtpgt+6BPZisil74Jv4EmrpRDC3ufnkmWwR8NfqVPIKhUiGDu5QflYjczT6DrA9vLQZu3kok+/ZurtRYnqqsj49UhwEF9GfUfl7uQYm0UunatW43C3Z1tyFRGAzAHQUFS6jRCd+vZGyoTlOsThjXDDCSAwoX2M+yM+oaEQoVvDwVkIqRhfDNuBmEfi+HpXuJLPBS1PbUjrgoG/Uv7o8IeyST4HBv8+5KLx7IKQS8f1kPZ2YUME+8XJx0caFYs+JS2Jdm0ojJm3JJEcYXdKEzOQvRzi4k+6dNlJ05TRZNTJvn0fPG5cM80aQb/ckUHsLsw9a4WzhHsrzBQRTIhog9sTm+k+LkXzIJiFfSzRgf250pbviFGoQaIFl1CTQPT2w29DLP9006bSiliywwnxXOor03Hn+7MJL27YxeaGQn0sFGgP5X0X4jm3vEBkWvtF4PZl0bXWZLvVL/zTn87+2Zi/u7LA6y6b2yt7YVMkpheeOL0japXaiAf3bSPeUPGz/eu8ZX/NnO3259hG1XwoEVcGdDBV0Nh0A4/phPCR0x5BG04U0OeWAT/5Udc/gGM0TT2FrEzs/AJKtmsnj31OSsqWb9wD+CoduYY2JrkzJYihE3ZcgcvqqffZXqxQkaI/83ro6JZ4Pubml0PUnAnkdmnBCpbClbZMzmo3ELZ0EQwsvkJFDMQmiRhda4nBooUW7zXOIb7WxbE9THrt3cdZP5uAgVfgguUNE4fZMN8ATEDhdSsLklJe2GvihKuZVA6uuSkWAsK6uMGo76xpPwYs3eUdLjtANS83a6/F/fhkX1GXs7zbQjh+Inzk8jhEdEogl9jPs/oDjKjbkUpFlsCWwAZGoeKlmX7c4OGuD5c+FEH+2nYHvYl8y1E/K5SDt9Uocio8XuxbDZOzhw7LMSGkD1MZxpDzsCZY1emkSNd88NFj+9U8VssIDDVMYwKMsHKfjc0x5OlzQ1f6ST0xCkwydDHHGRKKxFC4y6H6fV9sgf9OPK/65z94Rx72+mfvTyizShjxYSRplsH9otU4parl8roD0KsVTfXZoYrYXzK6cXBn1BO/OEqWlu++Dd9MiGaUGKd22fXERqNWoRAKlNn2b6EehD2D8WaAoliPURjkB0Lb/FpP9unI93Twg6NxBXAj734nctukRb3kE08RydJV70eJsvEftF5hbED4HacGx9pzisaSz6t9AKiuSoF6uoCtlTIYatyfZkQA4wg50hAJqTynOQ09ArRHEchtB/7uvWZSBGJ7+zlzRGKx99P3oDZD+Y5D8bmUs3PV6FnAp+IRSlnsQ6hChkwBoQUcngcfGSkBRvmGjsGercCetRRwBOfh9fbX2ruw4mzRYrGnz9eBtepkJXDRjD6yvhNfQMCSkm6l9zMWxKvFbv5g2ae2SLrEt/x3MP2/G")

def evp(pw: bytes, salt: bytes, md='md5', key_len=32, iv_len=16):
    out = b""; d_i = b""
    while len(out) < key_len + iv_len:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:key_len], out[key_len:key_len+iv_len]

def ratio(b):
    return sum(1 for x in b if 32 <= x < 127) / max(1, len(b))

def try_pw(blob, pw_bytes, label):
    if not blob.startswith(b"Salted__"): return False
    salt = blob[8:16]; ct = blob[16:]
    for md in ('md5', 'sha256'):
        k, iv = evp(pw_bytes, salt, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
            pt = pt[:-pad]
        if ratio(pt) > 0.80 and len(pt) > 10:
            print(f"\n  ★★★ ¡DESCIFRADO! pass={label} kdf={md} ({len(pt)}B)")
            print(pt.decode('utf-8','replace')[:1500])
            return True
    return False

cosmic = base64.b64decode(COSMIC_B64)
print(f"cosmic.txt: {len(cosmic)}B salt={cosmic[8:16].hex()}")
chain4 = open(f"{base}\\chain4_unmasked.bin","rb").read()
print(f"chain4:     {len(chain4)}B salt={chain4[8:16].hex()}")

# ingredientes y variantes de 'matrixsumlist'
matrix_variants = ["matrixsumlist", "610876654997879", "8108108736759668"]
ingredients = {
    "yellowblueprimes": ["yellowblueprimes", "yellowblueprime", "yellowblueprimes"],
    "yinyang": ["yinyang", "yin yang", "yin-yang", "yingyang"],
    "lastwordsbeforearchichoice": ["lastwordsbeforearchichoice"],
}
# candidatos base de ingredientes en orden
base_ing = ["yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice", "yinyang"]

# generar passphrases
candidates = set()
seps = ["", ".", "·", "_", "-", " "]
orders = list(itertools.permutations(base_ing))
for order in orders:
    for sep in seps:
        s = sep.join(order)
        candidates.add(s)
        candidates.add(hashlib.sha256(s.encode()).hexdigest())
        candidates.add(hashlib.sha256(s.encode()).digest().hex())

# variantes de matrixsumlist por los números del grid
for mv in matrix_variants:
    for order in [["yellowblueprimes", mv, "lastwordsbeforearchichoice", "yinyang"],
                  [mv, "yellowblueprimes", "lastwordsbeforearchichoice", "yinyang"]]:
        for sep in seps:
            s = sep.join(order)
            candidates.add(s)
            candidates.add(hashlib.sha256(s.encode()).hexdigest())

# frases del master hint (taunts)
for t in ["wewontgiveawaythepassword", "itsinfrontofyoureyesbutyourenotseeingit",
          "verylaststepisatruegiveaway", "promised"]:
    candidates.add(t)
    candidates.add(hashlib.sha256(t.encode()).hexdigest())

candidates = sorted(candidates)
print(f"Probando {len(candidates)} recetas contra cosmic.txt y chain4...")
found = False
for c in candidates:
    if try_pw(cosmic, c.encode(), c[:45]):
        found = True; break
    if try_pw(chain4, c.encode(), c[:45]):
        found = True; break

if not found:
    print(f"\nNinguna de las {len(candidates)} recetas abrió cosmic ni chain4.")
    print("(O las conjeturas 'yellowblueprimes'/'yinyang' son incorrectas, o el separador/orden/")
    print(" transformación es otro. El walkthrough confirma: NADIE lo ha abierto aún.)")
