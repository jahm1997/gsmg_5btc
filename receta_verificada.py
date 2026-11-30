#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Receta final con valores VERIFICADOS (matrixsumlist real) contra cosmic.
pass = SHA256(yb + ml + lw + yy) -> EVP_BytesToKey(MD5/SHA256) -> AES-256-CBC.
"""
import base64, hashlib, itertools
from Crypto.Cipher import AES

COSMIC_B64 = ("U2FsdGVkX18tP2/gbclQ5tNZuD4shoV3axuUd8J8aycGCAMoYfhZK0JecHTDpTFedGJh4SJIP66qRtXvo7PTpvsIjwO8prLiC/sNHthxiGMuqIrKoO224rOisFJZgARic7PaJPne4nab8XCFuV3NbfxGX2BUjNkef5hg7nsoadZx08dNyU2b6eiciWiUvu7DSATSFO7IFBiAMz7dDqIETKuGlTAP4EmMQUZrQNtfbJsURATW6V5VSbtZB5RFk0O+IymhstzrQHsU0Bugjv2nndmOEhCxGi/lqK2rLNdOOLutYGnA6RDDbFJUattggELh2SZx+SBpCdbSGjxOap27l9FOyl02r0HU6UxFdcsbfZ1utTqVEyNs91emQxtpgt+6BPZisil74Jv4EmrpRDC3ufnkmWwR8NfqVPIKhUiGDu5QflYjczT6DrA9vLQZu3kok+/ZurtRYnqqsj49UhwEF9GfUfl7uQYm0UunatW43C3Z1tyFRGAzAHQUFS6jRCd+vZGyoTlOsThjXDDCSAwoX2M+yM+oaEQoVvDwVkIqRhfDNuBmEfi+HpXuJLPBS1PbUjrgoG/Uv7o8IeyST4HBv8+5KLx7IKQS8f1kPZ2YUME+8XJx0caFYs+JS2Jdm0ojJm3JJEcYXdKEzOQvRzi4k+6dNlJ05TRZNTJvn0fPG5cM80aQb/ckUHsLsw9a4WzhHsrzBQRTIhog9sTm+k+LkXzIJiFfSzRgf250pbviFGoQaIFl1CTQPT2w29DLP9006bSiliywwnxXOor03Hn+7MJL27YxeaGQn0sFGgP5X0X4jm3vEBkWvtF4PZl0bXWZLvVL/zTn87+2Zi/u7LA6y6b2yt7YVMkpheeOL0japXaiAf3bSPeUPGz/eu8ZX/NnO3259hG1XwoEVcGdDBV0Nh0A4/phPCR0x5BG04U0OeWAT/5Udc/gGM0TT2FrEzs/AJKtmsnj31OSsqWb9wD+CoduYY2JrkzJYihE3ZcgcvqqffZXqxQkaI/83ro6JZ4Pubml0PUnAnkdmnBCpbClbZMzmo3ELZ0EQwsvkJFDMQmiRhda4nBooUW7zXOIb7WxbE9THrt3cdZP5uAgVfgguUNE4fZMN8ATEDhdSsLklJe2GvihKuZVA6uuSkWAsK6uMGo76xpPwYs3eUdLjtANS83a6/F/fhkX1GXs7zbQjh+Inzk8jhEdEogl9jPs/oDjKjbkUpFlsCWwAZGoeKlmX7c4OGuD5c+FEH+2nYHvYl8y1E/K5SDt9Uocio8XuxbDZOzhw7LMSGkD1MZxpDzsCZY1emkSNd88NFj+9U8VssIDDVMYwKMsHKfjc0x5OlzQ1f6ST0xCkwydDHHGRKKxFC4y6H6fV9sgf9OPK/65z94Rx72+mfvTyizShjxYSRplsH9otU4parl8roD0KsVTfXZoYrYXzK6cXBn1BO/OEqWlu++Dd9MiGaUGKd22fXERqNWoRAKlNn2b6EehD2D8WaAoliPURjkB0Lb/FpP9unI93Twg6NxBXAj734nctukRb3kE08RydJV70eJsvEftF5hbED4HacGx9pzisaSz6t9AKiuSoF6uoCtlTIYatyfZkQA4wg50hAJqTynOQ09ArRHEchtB/7uvWZSBGJ7+zlzRGKx99P3oDZD+Y5D8bmUs3PV6FnAp+IRSlnsQ6hChkwBoQUcngcfGSkBRvmGjsGercCetRRwBOfh9fbX2ruw4mzRYrGnz9eBtepkJXDRjD6yvhNfQMCSkm6l9zMWxKvFbv5g2ae2SLrEt/x3MP2/G")
cosmic = base64.b64decode(COSMIC_B64)
salt = cosmic[8:16]; ct = cosmic[16:]

def evp(pw, salt, md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:32], out[32:48]

def try_open(pass_hex, label):
    for md in ('md5','sha256'):
        k,iv=evp(pass_hex.encode(), salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>10 and sum(1 for x in pt if 32<=x<127)/len(pt)>0.85:
            print(f"\n★★★ ¡CANDADO ABIERTO! [{label} kdf={md}]")
            print(pt.decode('utf-8','replace')[:1200]); return True
    return False

yb = ["23571113171923","23571113171923293137414347535961677173798389",
      "51923711131723","519","23711131723","f73d92","F73D92","0xF73D92","0xf73d92",
      "yellowblueprimes","159","915","9","15"]
ml = ["610876654997879","8108108736759668",
      "6108766549978798108108736759668","8108108736759668610876654997879",
      "846788910557675","646467118795886","matrixsumlist"]
lw = ["lastwordsbeforearchichoice","theone","ciaobella","ciaobellao"]
yy = ["yinyang","86","8686","58765643787767","78597535657667",
      "74677689546665","64646797774775",
      "5876564378776778597535657667","7467768954666564646797774775",
      "104","101010","42","868686"]

found=False; total=0
for a,b,c,d in itertools.product(yb,ml,lw,yy):
    for sep in ("", ".", "-"):
        concat=a+sep+b+sep+c+sep+d
        total+=1
        if try_open(hashlib.sha256(concat.encode()).hexdigest(), f"{a} | {b} | {c} | {d} | sep='{sep}'"):
            found=True; break
    if found: break

if not found:
    print(f"Probadas {total} combinaciones -> sin abrir cosmic.")
    # variante: SHA256(bytes) como clave AES directa
    print("Probando SHA256 como clave AES directa (IV=salt) y concat sin hash...")
    for a,b,c,d in itertools.product(yb,ml,lw,yy):
        concat=(a+b+c+d).encode()
        h=hashlib.sha256(concat).digest()
        pt=AES.new(h,AES.MODE_CBC,salt+b"\x00"*8).decrypt(ct)
        if len(pt)>10 and sum(1 for x in pt if 32<=x<127)/len(pt)>0.85:
            print(f"\n★★★ ABIERTO: {a}|{b}|{c}|{d}"); print(pt[:800]); found=True; break
        # concat crudo como passphrase
        if try_open(a+b+c+d, f"raw {a}|{b}|{c}|{d}"): found=True; break
    if not found:
        print("Sin éxito. Falta el valor exacto de yinyang (y quizá la transformación/orden).")
