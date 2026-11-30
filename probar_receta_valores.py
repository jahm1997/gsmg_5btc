#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prueba de receta final con la deducción visual verificada de la Espiral de Ulam:
- yellowblueprimes = candidatos de la diagonal 8k+7 (primos, máscaras y combinaciones Y/B)
- matrixsumlist = sumas verificadas del tablero 14x14
- lastwordsbeforearchichoice = tokens directos del discurso del Arquitecto
- yinyang = 86/86, FEFEFE (104/101010/42) y tokens Yin-Yang
"""
import base64, hashlib, itertools
from Crypto.Cipher import AES

COSMIC_B64 = ("U2FsdGVkX18tP2/gbclQ5tNZuD4shoV3axuUd8J8aycGCAMoYfhZK0JecHTDpTFedGJh4SJIP66qRtXvo7PTpvsIjwO8prLiC/sNHthxiGMuqIrKoO224rOisFJZgARic7PaJPne4nab8XCFuV3NbfxGX2BUjNkef5hg7nsoadZx08dNyU2b6eiciWiUvu7DSATSFO7IFBiAMz7dDqIETKuGlTAP4EmMQUZrQNtfbJsURATW6V5VSbtZB5RFk0O+IymhstzrQHsU0Bugjv2nndmOEhCxGi/lqK2rLNdOOLutYGnA6RDDbFJUattggELh2SZx+SBpCdbSGjxOap27l9FOyl02r0HU6UxFdcsbfZ1utTqVEyNs91emQxtpgt+6BPZisil74Jv4EmrpRDC3ufnkmWwR8NfqVPIKhUiGDu5QflYjczT6DrA9vLQZu3kok+/ZurtRYnqqsj49UhwEF9GfUfl7uQYm0UunatW43C3Z1tyFRGAzAHQUFS6jRCd+vZGyoTlOsThjXDDCSAwoX2M+yM+oaEQoVvDwVkIqRhfDNuBmEfi+HpXuJLPBS1PbUjrgoG/Uv7o8IeyST4HBv8+5KLx7IKQS8f1kPZ2YUME+8XJx0caFYs+JS2Jdm0ojJm3JJEcYXdKEzOQvRzi4k+6dNlJ05TRZNTJvn0fPG5cM80aQb/ckUHsLsw9a4WzhHsrzBQRTIhog9sTm+k+LkXzIJiFfSzRgf250pbviFGoQaIFl1CTQPT2w29DLP9006bSiliywwnxXOor03Hn+7MJL27YxeaGQn0sFGgP5X0X4jm3vEBkWvtF4PZl0bXWZLvVL/zTn87+2Zi/u7LA6y6b2yt7YVMkpheeOL0japXaiAf3bSPeUPGz/eu8ZX/NnO3259hG1XwoEVcGdDBV0Nh0A4/phPCR0x5BG04U0OeWAT/5Udc/gGM0TT2FrEzs/AJKtmsnj31OSsqWb9wD+CoduYY2JrkzJYihE3ZcgcvqqffZXqxQkaI/83ro6JZ4Pubml0PUnAnkdmnBCpbClbZMzmo3ELZ0EQwsvkJFDMQmiRhda4nBooUW7zXOIb7WxbE9THrt3cdZP5uAgVfgguUNE4fZMN8ATEDhdSsLklJe2GvihKuZVA6uuSkWAsK6uMGo76xpPwYs3eUdLjtANS83a6/F/fhkX1GXs7zbQjh+Inzk8jhEdEogl9jPs/oDjKjbkUpFlsCWwAZGoeKlmX7c4OGuD5c+FEH+2nYHvYl8y1E/K5SDt9Uocio8XuxbDZOzhw7LMSGkD1MZxpDzsCZY1emkSNd88NFj+9U8VssIDDVMYwKMsHKfjc0x5OlzQ1f6ST0xCkwydDHHGRKKxFC4y6H6fV9sgf9OPK/65z94Rx72+mfvTyizShjxYSRplsH9otU4parl8roD0KsVTfXZoYrYXzK6cXBn1BO/OEqWlu++Dd9MiGaUGKd22fXERqNWoRAKlNn2b6EehD2D8WaAoliPURjkB0Lb/FpP9unI93Twg6NxBXAj734nctukRb3kE08RydJV70eJsvEftF5hbED4HacGx9pzisaSz6t9AKiuSoF6uoCtlTIYatyfZkQA4wg50hAJqTynOQ09ArRHEchtB/7uvWZSBGJ7+zlzRGKx99P3oDZD+Y5D8bmUs3PV6FnAp+IRSlnsQ6hChkwBoQUcngcfGSkBRvmGjsGercCetRRwBOfh9fbX2ruw4mzRYrGnz9eBtepkJXDRjD6yvhNfQMCSkm6l9zMWxKvFbv5g2ae2SLrEt/x3MP2/G")

cosmic = base64.b64decode(COSMIC_B64)

def evp(pw: bytes, salt: bytes, md='md5'):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def try_decrypt(blob, passphrase_bytes, label):
    if not blob.startswith(b"Salted__"): return False
    salt = blob[8:16]; ct = blob[16:]
    for md in ('md5', 'sha256'):
        k, iv = evp(passphrase_bytes, salt, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
            pt = pt[:-pad]
            pr = sum(1 for x in pt if 32 <= x < 127 or x in (9, 10, 13)) / len(pt)
            if pr > 0.80 and len(pt) > 20:
                print(f"\n★★★ ¡¡¡CANDADO COSMIC ABIERTO!!! [{label} kdf={md}]")
                print(pt.decode('utf-8', 'replace')[:1200])
                return True
    return False

# Candidatos de YellowBluePrimes derivados de Ulam (8k+7)
yb = [
    "72331477179103127151167191",                  # 11 primos ordenados
    "23314712777179103151167191",                  # 4 amarillos primos + 7 azules primos
    "77179103151167191233147127",                  # 7 azules primos + 4 amarillos primos
    "233147127",                                  # solo amarillos
    "77179103151167191",                          # solo azules
    "100010011101110011111101",                    # 24 bits Ulam (B=1, Y=0)
    "011101100010001100000010",                    # 24 bits Ulam (Y=1, B=0)
    "89dcfd", "89DCFD", "0x89dcfd", "0x89DCFD",    # hex de 24 bits
    "10001110111", "01110001000",                 # 11 bits primos Ulam
    "477", "0x477", "1143",
    "BYYYBBBYBBB", "byyybbbybbb",
    "yellowblueprimes"
]

# MatrixSumList verificadas
ml = [
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "6108766659978798108108737859668",
    "610876654997879", "8108108736759668",
    "matrixsumlist"
]

# LastWordsBeforeArchiChoice
lw = [
    "lastwordsbeforearchichoice",
    "theone",
    "ciaobella",
    "ciaobellao",
    "thispassword"
]

# YinYang
yy = [
    "yinyang", "yingyang", "taijitu",
    "86", "8686", "8586", "8685", "172",
    "104", "101010", "42", "fefefe", "FEFEFE"
]

print(f"Probando receta con candidatos visuales de Ulam: {len(yb)} x {len(ml)} x {len(lw)} x {len(yy)} = {len(yb)*len(ml)*len(lw)*len(yy)} combinaciones...")

found = False
total = 0
for a, b, c, d in itertools.product(yb, ml, lw, yy):
    for sep in ("", " "):
        concat = sep.join([a, b, c, d])
        total += 1
        
        # 1. SHA-256 digest raw
        h_raw = hashlib.sha256(concat.encode("utf-8")).digest()
        if try_decrypt(cosmic, h_raw, f"{a[:10]}|{b[:8]}|{c[:6]}|{d[:6]} (sha_raw)"):
            found = True; break
            
        # 2. SHA-256 hex string
        h_hex = hashlib.sha256(concat.encode("utf-8")).hexdigest().encode("utf-8")
        if try_decrypt(cosmic, h_hex, f"{a[:10]}|{b[:8]}|{c[:6]}|{d[:6]} (sha_hex)"):
            found = True; break
            
        # 3. Concatenación directa (RAW)
        if try_decrypt(cosmic, concat.encode("utf-8"), f"{a[:10]}|{b[:8]}|{c[:6]}|{d[:6]} (raw)"):
            found = True; break
            
    if found: break

print(f"Total pruebas ejecutadas: {total * 2}")
if not found:
    print("Ninguna combinación directa de 4 strings abrió cosmic.txt.")
