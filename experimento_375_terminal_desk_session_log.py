#!/usr/bin/env python3
"""
Experimento 375 — Auditoría de la Sesión Interactiva del DESK (Terminal) en Decentraland y Fase 3.2:
  shabefourfirsthintisyourlastcommand + enter + shabefanstoo

Contexto:
El mensaje en dbbi revela: YOU WON GUY TO ... DESK ... SEEDS QUICK.
En Decentraland había un DESK (escritorio/computadora) donde se ingresaban comandos.
La cápsula de salph_inner codifica literalmente un log de sesión de terminal:
  - Comando = 'our first hint is your last command' (la primera pista usada como comando).
  - enter = 'enter' (salto de línea del teclado, abba2).
  - ans = 'anstoo' (la respuesta devuelta por la terminal o la fase previa).
  - shabef = 'SHA Before' (hashear con SHA-256 antes de concatenar).

Este script evalúa sistemáticamente esta gramática con oráculo dual:
1. Oráculo ASCII legible (racha >= 20).
2. Oráculo ECDSA SECP256k1 (claves privadas crudas de 32B para Half y Lucy).
"""

import sys
import hashlib
import binascii
import base64
from Crypto.Cipher import AES
import ecdsa

sys.stdout.reconfigure(encoding="utf-8")

# Billeteras objetivo
HASH160_HALF = bytes.fromhex("a9553269572a317e39f0f518cb87c1a0ee1dbae4")
HASH160_LUCY = bytes.fromhex("4bc468447fe1b048ad030a2f9a125478eabc4ed6")
SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def pubkey_to_hash160(pub_bytes):
    s = hashlib.sha256(pub_bytes).digest()
    r = hashlib.new('ripemd160')
    r.update(s)
    return r.digest()

def check_privkey(k_bytes):
    if len(k_bytes) != 32:
        return False, None
    scalar = int.from_bytes(k_bytes, 'big')
    if not (1 <= scalar < SECP_N):
        return False, None
    sk = ecdsa.SigningKey.from_secret_exponent(scalar, curve=ecdsa.SECP256k1)
    vk = sk.verifying_key
    x = vk.pubkey.point.x(); y = vk.pubkey.point.y()
    pref = b'\x02' if (y % 2 == 0) else b'\x03'
    pub_comp = pref + x.to_bytes(32, 'big')
    if pubkey_to_hash160(pub_comp) in (HASH160_HALF, HASH160_LUCY):
        return True, "HIT WALLET"
    return False, None

# Cargar candados
def load_ct(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", 'rb').read().strip()
    blob = base64.b64decode(raw) if not raw.startswith(b'Salted__') else raw
    return blob[8:16], blob[16:]

salt_salph, ct_salph = load_ct("ct_salphaseion.txt")
salt_p32, ct_p32 = load_ct("ct_p32_trailing.txt")

def evp_kdf(pw: bytes, salt: bytes, md='sha256'):
    dg = hashlib.md5 if md == 'md5' else hashlib.sha256
    d = b''; d_i = b''
    while len(d) < 48:
        h = dg()
        if d_i: h.update(d_i)
        h.update(pw); h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

# 1. Comandos (First Hint como Last Command / comandos del DESK)
cmds = [
    # Semilla y URL génesis
    "theseedisplanted",
    "the seed is planted",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    # Primer hint numérico / tablero
    "yellowhasanumberandsodoesblue",
    "yellow has a number and so does blue",
    "479484",
    "484479",
    "157143",
    # Frase Fase 1
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    # Comando interactivo Decentraland
    "HASHTHETEXT",
    "hashthetext",
    "HASHTHETEXT theseedisplanted",
    "HASHTHETEXT 479484",
    # Literales directos
    "ourfirsthintisyourlastcommand",
    "ourfirsthint",
    "firsthint"
]

enters = ["\n", "\r\n", " ", "", "enter"]

# 2. Respuestas (Answers devueltas / respuestas previas)
anss = [
    # Hash de HASHTHETEXT (URL SalPhaseIon)
    "89727c5982898863f8d9528646b5a3cbff8e096238384210cfefcdcf3a7e584f",
    # Hash de theseedisplanted (Fase 1)
    hashlib.sha256(b"theseedisplanted").hexdigest(),
    # Respuestas de Fase 3.2
    "ciaobellao",
    "ciao bella o",
    "theone",
    "the one",
    "halfandbetterhalf",
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    # Respuestas de dbbi
    "youwon",
    "you won",
    "desk",
    "seedsquick",
    # Literal
    "anstoo",
    ""
]

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def sha256_raw(s: str) -> bytes:
    return hashlib.sha256(s.encode('utf-8')).digest()

total_tested = 0
pkcs_count = 0
found_hit = False

print("=" * 80)
print("EXPERIMENTO 375 — AUDITORÍA DEL LOG DE SESIÓN DEL DESK")
print("=" * 80)

# Generar candidatos
candidates = []
for c in cmds:
    for e in enters:
        for a in anss:
            # G1: SHA Before en ambos (hex)
            if a:
                candidates.append((sha256_hex(c) + e + sha256_hex(a)).encode('utf-8'))
                candidates.append(sha256_raw(c) + e.encode('latin1') + sha256_raw(a))
            # G2: SHA Before solo en comando
            candidates.append((sha256_hex(c) + e + a).encode('utf-8'))
            # G3: Texto plano directo
            candidates.append((c + e + a).encode('utf-8'))
            # G4: Hash de toda la sesión
            candidates.append(hashlib.sha256((c + e + a).encode('utf-8')).hexdigest().encode('ascii'))

print(f"Candidatos generados por candado: {len(candidates):,}")

for target_name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32_trailing", salt_p32, ct_p32)]:
    print(f"Evaluando {target_name}...")
    for cand_bytes in candidates:
        for md in ('sha256', 'md5'):
            total_tested += 1
            k, iv = evp_kdf(cand_bytes, salt, md)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pkcs_count += 1
                pt_clean = pt[:-pad]
                
                # Check 1: Racha imprimible
                streak = 0; max_s = 0
                for b in pt_clean:
                    if 32 <= b <= 126 or b in (9, 10, 13):
                        streak += 1
                        if streak > max_s: max_s = streak
                    else: streak = 0
                if max_s >= 20:
                    print(f"\n🔥🔥🔥 ¡¡¡JACKPOT TEXTUAL EN {target_name}!!! 🔥🔥🔥")
                    print(f"Key Cand: {cand_bytes!r}")
                    print(f"PT: {pt_clean!r}")
                    found_hit = True
                    break
                
                # Check 2: Claves privadas SECP256k1 si mide 64B
                if len(pt_clean) == 64:
                    h1, who1 = check_privkey(pt_clean[:32])
                    h2, who2 = check_privkey(pt_clean[32:])
                    if h1 or h2:
                        print(f"\n🎉🎉🎉 ¡¡¡JACKPOT BITCOIN EN {target_name}!!! 🎉🎉🎉")
                        print(f"Key Cand: {cand_bytes!r}")
                        print(f"PT: {pt_clean.hex()}")
                        found_hit = True
                        break
        if found_hit: break
    if found_hit: break

print(f"\nOperaciones evaluadas: {total_tested:,}")
print(f"Eventos estocásticos PKCS#7: {pkcs_count}")
print(f"Hits: {found_hit}")
print("=" * 80)

