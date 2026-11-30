"""
test_exp438_salph_inner_exact_variations.py
Experimento 438:
Agotar las variaciones exactas de 'our first hint is your last command' y el contexto de salphaseion:
1. 'our first hint' textual literal:
   - "Follow the white rabbit." (con punto)
   - "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado."
   - "GSMGIO5BTCPUZZLECHALLENGE"
   - Telegram #225: "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
   - El comando de Fase 1: openssl enc -aes-256-cbc -d -a -in ...
2. Formatos OpenSSL KDF:
   - pass: <string>
   - pass: <hex_sha256>
   - pass: <binary_sha256>
   - md: sha256 vs md5 (algunas fases viejas usaban -md md5 por defecto de openssl < 1.1.0)
3. Evaluacion contra salph_inner y p32_trailing.
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "r") as f:
    ct_salph_raw = base64.b64decode(f.read().strip())

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "r") as f:
    ct_p32_raw = base64.b64decode(f.read().strip())

# KDF alternativo con md5 (por si el autor uso openssl enc legacy sin -md sha256)
def openssl_kdf_md5(passphrase: bytes, salt: bytes):
    d1 = hashlib.md5(passphrase + salt).digest()
    d2 = hashlib.md5(d1 + passphrase + salt).digest()
    d3 = hashlib.md5(d2 + passphrase + salt).digest()
    key = d1 + d2
    iv = d3
    return key, iv

candidatos_texto = [
    # Telegram #225 exacto
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    
    # Comandos exactos del historial
    "openssl enc -d -aes-256-cbc -a -in",
    "openssl enc -aes-256-cbc -d -a",
    "HASHTHETEXT",
    "HASHTHETEXT GSMGIO5BTCPUZZLECHALLENGE",
    "HASHTHETEXT 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "HASHTHETEXT GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    
    # Hints literales
    "Follow the white rabbit.",
    "Follow the white rabbit",
    "follow the white rabbit",
    "follow the white rabbit.",
    
    # Poema 2020 con y sin salto de linea
    "Roses are White but often Red.\nYellow has a number and so does Blue.\nGo back to the first puzzle piece without further ado.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado.",
    "Roses are White but often Red",
    "Yellow has a number and so does Blue",
    "Go back to the first puzzle piece without further ado",
    "Go back to the first puzzle piece without further ado.",
    
    # Pistas de Decentraland
    "look closely at the rabbit",
    "the rabbit is the key",
    "white rabbit",
    "whiterabbit"
]

hits = 0
total = 0

for txt in candidatos_texto:
    b_txt = txt.encode('utf-8')
    
    # Pases: texto, sha256(txt), sha256_hex(txt), sha256(sha256(txt)), etc.
    pases = [
        b_txt,
        hashlib.sha256(b_txt).digest(),
        hashlib.sha256(b_txt).hexdigest().encode('ascii'),
        hashlib.sha256(hashlib.sha256(b_txt).digest()).digest(),
        hashlib.sha256(hashlib.sha256(b_txt).hexdigest().encode('ascii')).hexdigest().encode('ascii'),
        hashlib.sha256(hashlib.sha256(b_txt).digest()).hexdigest().encode('ascii')
    ]
    
    for p in pases:
        for ct_name, ct_bytes in [("salph_inner", ct_salph_raw), ("p32_trailing", ct_p32_raw)]:
            salt = ct_bytes[8:16]
            ct_enc = ct_bytes[16:]
            
            # 1. Con SHA256 KDF
            total += 1
            key, iv = gsmg_oracle.openssl_kdf(p, salt)
            pt = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, key, iv)
            res = gsmg_oracle.evaluate_plaintext(pt)
            if res:
                print(f"[!] HIT en {ct_name} con SHA256 KDF! P: {txt[:20]}")
                hits += 1
                
            # 2. Con MD5 KDF
            total += 1
            key_m, iv_m = openssl_kdf_md5(p, salt)
            pt_m = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, key_m, iv_m)
            res_m = gsmg_oracle.evaluate_plaintext(pt_m)
            if res_m:
                print(f"[!] HIT en {ct_name} con MD5 KDF! P: {txt[:20]}")
                hits += 1

print(f"Exp 438 finalizado. Total pruebas: {total}, Hits: {hits}")

