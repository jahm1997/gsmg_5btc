#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar GSMG / mission / satoshi / genesis como clave de salph_inner y 4to ingrediente."""
import base64, hashlib, itertools
from Crypto.Cipher import AES

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

def evp(pw, salt, md='md5'):
    out=b""; d=b""
    while len(out)<48:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:32], out[32:48]

def try_pw(pw, label, blob_salt, blob_ct):
    for md in ('md5','sha256'):
        k,iv=evp(pw.encode(), blob_salt, md)
        pt=AES.new(k,AES.MODE_CBC,iv).decrypt(blob_ct)
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and sum(1 for x in pt if 32<=x<127)/len(pt)>0.8:
            print(f"\n★★ [{label} kdf={md}] {pt.decode('utf-8','replace')}")
            return True
    return False

cands = [
    "globallysupportingmygeneration","GloballySupportingMyGeneration","gsmg","GSMG",
    "helpusbuildit","helpthembuildit","usguysatgsmg","usguysatgsmg",
    "satoshi","satoshi nakamoto","satoshi nakamoto","nakamoto","satoshi",
    "the genesis block","genesisblock","genesis",
    "globally supporting my generation","help us build it",
    # sha256
    hashlib.sha256(b"globallysupportingmygeneration").hexdigest(),
    hashlib.sha256(b"helpusbuildit").hexdigest(),
    hashlib.sha256(b"gsmg").hexdigest(),
    hashlib.sha256(b"satoshi nakamoto").hexdigest(),
]

print("=== contra salph_inner ===")
for c in cands:
    try_pw(c, c[:40], salt, ct)

# 4to ingrediente contra cosmic
COSMIC_B64 = ("U2FsdGVkX18tP2/gbclQ5tNZuD4shoV3axuUd8J8aycGCAMoYfhZK0JecHTDpTFedGJh4SJIP66qRtXvo7PTpvsIjwO8prLiC/sNHthxiGMuqIrKoO224rOisFJZgARic7PaJPne4nab8XCFuV3NbfxGX2BUjNkef5hg7nsoadZx08dNyU2b6eiciWiUvu7DSATSFO7IFBiAMz7dDqIETKuGlTAP4EmMQUZrQNtfbJsURATW6V5VSbtZB5RFk0O+IymhstzrQHsU0Bugjv2nndmOEhCxGi/lqK2rLNdOOLutYGnA6RDDbFJUattggELh2SZx+SBpCdbSGjxOap27l9FOyl02r0HU6UxFdcsbfZ1utTqVEyNs91emQxtpgt+6BPZisil74Jv4EmrpRDC3ufnkmWwR8NfqVPIKhUiGDu5QflYjczT6DrA9vLQZu3kok+/ZurtRYnqqsj49UhwEF9GfUfl7uQYm0UunatW43C3Z1tyFRGAzAHQUFS6jRCd+vZGyoTlOsThjXDDCSAwoX2M+yM+oaEQoVvDwVkIqRhfDNuBmEfi+HpXuJLPBS1PbUjrgoG/Uv7o8IeyST4HBv8+5KLx7IKQS8f1kPZ2YUME+8XJx0caFYs+JS2Jdm0ojJm3JJEcYXdKEzOQvRzi4k+6dNlJ05TRZNTJvn0fPG5cM80aQb/ckUHsLsw9a4WzhHsrzBQRTIhog9sTm+k+LkXzIJiFfSzRgf250pbviFGoQaIFl1CTQPT2w29DLP9006bSiliywwnxXOor03Hn+7MJL27YxeaGQn0sFGgP5X0X4jm3vEBkWvtF4PZl0bXWZLvVL/zTn87+2Zi/u7LA6y6b2yt7YVMkpheeOL0japXaiAf3bSPeUPGz/eu8ZX/NnO3259hG1XwoEVcGdDBV0Nh0A4/phPCR0x5BG04U0OeWAT/5Udc/gGM0TT2FrEzs/AJKtmsnj31OSsqWb9wD+CoduYY2JrkzJYihE3ZcgcvqqffZXqxQkaI/83ro6JZ4Pubml0PUnAnkdmnBCpbClbZMzmo3ELZ0EQwsvkJFDMQmiRhda4nBooUW7zXOIb7WxbE9THrt3cdZP5uAgVfgguUNE4fZMN8ATEDhdSsLklJe2GvihKuZVA6uuSkWAsK6uMGo76xpPwYs3eUdLjtANS83a6/F/fhkX1GXs7zbQjh+Inzk8jhEdEogl9jPs/oDjKjbkUpFlsCWwAZGoeKlmX7c4OGuD5c+FEH+2nYHvYl8y1E/K5SDt9Uocio8XuxbDZOzhw7LMSGkD1MZxpDzsCZY1emkSNd88NFj+9U8VssIDDVMYwKMsHKfjc0x5OlzQ1f6ST0xCkwydDHHGRKKxFC4y6H6fV9sgf9OPK/65z94Rx72+mfvTyizShjxYSRplsH9otU4parl8roD0KsVTfXZoYrYXzK6cXBn1BO/OEqWlu++Dd9MiGaUGKd22fXERqNWoRAKlNn2b6EehD2D8WaAoliPURjkB0Lb/FpP9unI93Twg6NxBXAj734nctukRb3kE08RydJV70eJsvEftF5hbED4HacGx9pzisaSz6t9AKiuSoF6uoCtlTIYatyfZkQA4wg50hAJqTynOQ09ArRHEchtB/7uvWZSBGJ7+zlzRGKx99P3oDZD+Y5D8bmUs3PV6FnAp+IRSlnsQ6hChkwBoQUcngcfGSkBRvmGjsGercCetRRwBOfh9fbX2ruw4mzRYrGnz9eBtepkJXDRjD6yvhNfQMCSkm6l9zMWxKvFbv5g2ae2SLrEt/x3MP2/G")
cosmic = base64.b64decode(COSMIC_B64); csalt=cosmic[8:16]; cct=cosmic[16:]

yb=["72331477179103127151167191","BYYYBBBYBBB","23571113171923"]
ml=["6108766549978798108108736759668","610876654997879"]
lw=["lastwordsbeforearchichoice","theone"]
yy=["globallysupportingmygeneration","gsmg","helpusbuildit","usguysatgsmg","satoshi nakamoto","genesis"]

print("\n=== como 4to ingrediente (yinyang) contra cosmic ===")
found=False
for a,b,c,d in itertools.product(yb,ml,lw,yy):
    concat=a+b+c+d
    if try_pw(hashlib.sha256(concat.encode()).hexdigest(), f"{a}|{b}|{c}|{d}", csalt, cct):
        found=True; break
if not found:
    print("Sin éxito como 4to ingrediente.")
