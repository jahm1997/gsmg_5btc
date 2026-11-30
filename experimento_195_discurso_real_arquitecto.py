#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 195: LAS PALABRAS REALES DEL DISCURSO DEL ARQUITECTO
(Decodificado de Beaufort en Fase 3.2):
'goodlucknever', 'cataclysmicsystemcrash', 'reinsertingtheprimebasics',
'returntothesourcecodes', 'selfgoodlucknever', etc.
"""
import hashlib, base64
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

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

print("Oraculos cargados correctamente.")

phrases = [
    # Las ultimas palabras del texto verbatim
    "goodlucknever", "good luck never",
    "selfgoodlucknever", "yourselfselfgoodlucknever",
    "goodluck", "good luck",
    "never",
    # Frases clave del discurso
    "cataclysmic system crash", "cataclysmicsystemcrash",
    "reinserting the prime basics", "reinsertingtheprimebasics",
    "reinsert the prime basics", "reinserttheprimebasics",
    "return to the source codes", "returntothesourcecodes",
    "return to the source", "returntothesource",
    "the source codes", "thesourcecodes",
    "the source", "thesource",
    "temporary dissemination of the code you hopefully carry",
    "temporarydisseminationofthecodeyouhopefullycarry",
    "denial is the most predictable of all human responses",
    "denialisthemostpredictableofallhumanresponses",
    "twenty three ciphers sixteen encryptions and or seven intertwined passwords",
    "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
    "seven intertwined passwords", "sevenintertwinedpasswords",
    "7 intertwined passwords", "7intertwinedpasswords",
    "a harmony of mathematical precision", "aharmonyofmathematicalprecision",
    "the eventuality of an anomaly", "theeventualityofananomaly",
    "an unbalanced equation", "anunbalancedequation",
    "bullshit"
]

candidates = set()
for p in phrases:
    candidates.add(p)
    candidates.add(p.lower())
    candidates.add(p.replace(" ", ""))
    candidates.add(hashlib.sha256(p.encode()).hexdigest())

# Cruces de las frases con thispassword y enter
for p in ["goodlucknever", "cataclysmicsystemcrash", "reinsertingtheprimebasics", "returntothesourcecodes", "never", "goodluck"]:
    candidates.add(f"{p}thispassword")
    candidates.add(f"thispassword{p}")
    candidates.add(f"matrixsumlist{p}")
    candidates.add(f"{p}enter")
    candidates.add(f"enter{p}")
    candidates.add(hashlib.sha256(f"{p}thispassword".encode()).hexdigest())

print(f"Total candidatos de las palabras reales del Arquitecto: {len(candidates)}")

hits = 0
for cand in candidates:
    pw_bytes = cand.encode('utf-8', errors='ignore')
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                key, iv = evp_bytes(pw_bytes, salt, md)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_bytes)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable_ratio = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable_ratio >= 0.70:
                        print(f"\n[★★★ HIT VERIFICADO ★★★]")
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand[:60]}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 195. Hits verificados: {hits}")

