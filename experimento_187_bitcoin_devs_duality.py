#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 187: LA DUALIDAD CRIPTO DE BITCOIN (HASH160 + SHA256),
DESARROLLADORES/COLEGAS GSMG Y LA RELACION DE LAS WALLETS GEMELAS.
"""
import hashlib
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

def ripemd160(data: bytes) -> bytes:
    h = hashlib.new('ripemd160')
    h.update(data)
    return h.digest()

def hash160(data: bytes) -> bytes:
    return ripemd160(hashlib.sha256(data).digest())

def hash256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def try_decrypt(ct_bytes: bytes, salt: bytes, password: str, oracle_name: str):
    pw_bytes = password.encode('utf-8', errors='ignore')
    for md in ('md5', 'sha256'):
        try:
            key, iv = evp_bytes(pw_bytes, salt, md)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct_bytes)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                unpad = pt[:-pad]
                printable = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                if printable > 0.70 or b"1GSMG" in unpad or b"5" in unpad or b"K" in unpad or b"L" in unpad:
                    print(f"\n[!!!] HIT EN {oracle_name} [{md}] con pw='{password[:50]}':")
                    print(unpad[:200])
                    return True
        except Exception:
            pass
    return False

# Cargar oráculos
import base64

oracles = {}
with open('puzzles/gsmg_5btc/ct_salphaseion.txt') as f:
    raw = base64.b64decode(f.read().strip())
    oracles['salph_inner'] = (raw[16:], raw[8:16])

with open('puzzles/gsmg_5btc/ct_p32_trailing.txt') as f:
    raw = base64.b64decode(f.read().strip())
    oracles['p32_trailing'] = (raw[16:], raw[8:16])

with open('puzzles/gsmg_5btc/ct_cosmic.txt') as f:
    raw = base64.b64decode(f.read().strip())
    oracles['cosmic'] = (raw[16:], raw[8:16])

with open('puzzles/gsmg_5btc/ct_urlblob.txt') as f:
    raw = base64.b64decode(f.read().strip())
    oracles['urlblob'] = (raw[16:], raw[8:16])

print(f"Cargados 4 oraculos.")

# Generar candidatos
candidates = set()

# Wallets
w_half = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
w_better = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

# Fórmulas Bitcoin puras sobre las wallets y seeds
for w in [w_half, w_better, w_half + w_better, w_better + w_half, "GSMGIO5BTCPUZZLECHALLENGE"]:
    b = w.encode()
    candidates.add(hash160(b).hex())
    candidates.add(hash256(b).hex())
    candidates.add(hashlib.sha256(b).hexdigest())
    candidates.add(ripemd160(b).hex())

# Términos de colegas/desarrolladores de GSMG
dev_terms = [
    "developer", "developers", "colleague", "colleagues", "friend", "friends",
    "close friends", "closefriends", "my close friends", "myclosefriends",
    "trading bot", "crypto trading bot", "cryptotradingbot", "automated crypto trading bot",
    "automated trading", "algorithmic trading", "market maker", "market making",
    "order book", "limit order", "api key", "secret key", "web socket",
    "rotterdam developers", "dutch developers", "python developer", "ccxt",
    "poloniex", "bittrex", "binance", "kraken", # exchanges que usaba GSMG
    "lucy and jrk", "jrk and lucy", "friends and family", "friends & family",
    "the developers know", "ask the developers", "developer friends",
    "crypto developer", "crypto developers", "blockchain developer"
]

for t in dev_terms:
    candidates.add(t)
    candidates.add(t.lower().replace(" ", ""))
    candidates.add(hashlib.sha256(t.encode()).hexdigest())
    candidates.add(hash160(t.encode()).hex())

# Combinaciones de la dualidad Bitcoin: SHA256 + RIPEMD160
# "la seguridad maxima que da bitcoin es la union de 2 formulas: sha256 + ripemd160"
for base_word in ["ourfirsthintisyourlastcommand", "thispassword", "yinyang", "cosmicduality", "salphaseion"]:
    candidates.add(f"sha256ripemd160")
    candidates.add(f"sha256+ripemd160")
    candidates.add(f"hash160")
    candidates.add(f"hash256")
    candidates.add(f"{base_word}hash160")
    candidates.add(f"hash160{base_word}")
    candidates.add(hash160(base_word.encode()).hex())
    candidates.add(hash256(base_word.encode()).hex())

# Las 9 primes vs 15 composites con hash160 y hash256
seed_planted = "gsmg.io/theseedisplanted"
candidates.add(hash160(seed_planted.encode()).hex())
candidates.add(hash256(seed_planted.encode()).hex())

print(f"Total candidatos generados: {len(candidates)}")

hits = 0
for cand in candidates:
    for oname, (ct, salt) in oracles.items():
        if try_decrypt(ct, salt, cand, oname):
            hits += 1

print(f"Fin del experimento 187. Hits totales: {hits}")

