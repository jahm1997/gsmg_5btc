#!/usr/bin/env python3
"""
Experimento 382 — Asalto Estricto a ct_p32_trailing bajo la Lógica de la Ruta 1 Original (Abril 2019).

Premisa Científica:
En abril de 2019, SalPhaseIon y Decentraland NO eran la ruta pública.
El jugador estaba frente al texto plano descifrado de ct_phase32.txt y el baúl ct_p32_trailing (80 bytes).
Todos los candados anteriores de 2019 se abrieron concatenando las respuestas acumuladas
en minúsculas, sacando SHA-256 (o pasando la cadena) con openssl enc -aes-256-cbc.

Este script:
1. Compila exhaustivamente todas las respuestas y claves canónicas de Fases 1 a 3.2 de 2019:
   - Fases acumuladas (1, 1+2, 1+2+3, 1+2+3+3.2)
   - Respuestas individuales y sus hashes SHA-256 (hex y raw)
   - Claves de Beaufort (THEMATRIXHASYOU) y del ajedrez (fubcd-king & oracle-queen)
   - Texto de M91 íntegro y por partes
   - Frases finales del Arquitecto (ciaobellao, worthhundredfourty...)
2. Prueba contra ct_p32_trailing (salt b45a5e3d827593ca, 80 bytes CT -> 64 bytes PT)
   con KDFs OpenSSL sha256 y md5.
3. Oráculo dual estricto:
   - Racha imprimible ASCII >= 20
   - Oráculo ECDSA SECP256k1: si el plaintext tiene 64 bytes, prueba k1 y k2 contra
     Half (1GSMG1JC...) y Lucy (17ucy1K9...).
"""

import sys
import base64
import hashlib
from Crypto.Cipher import AES
import ecdsa

sys.stdout.reconfigure(encoding="utf-8")

# Hashes objetivo Bitcoin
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

# Cargar ct_p32_trailing
raw_p32 = open("puzzles/gsmg_5btc/ct_p32_trailing.txt", "rb").read().strip()
blob_p32 = base64.b64decode(raw_p32) if not raw_p32.startswith(b"Salted__") else raw_p32
salt_p32 = blob_p32[8:16]
ct_p32 = blob_p32[16:]
assert salt_p32.hex() == "b45a5e3d827593ca"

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

# Banco canónico de respuestas de Fase 1 a 3.2
fase1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
fase2 = "causality"
fase3 = "causalitySafenetLunaHSM111100x736B6E616E6F74686572736563726574FEN05KR/1r50/-b--01"
fase3_short = "causalitySafenetLunaHSM11110"
fase32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
sha_fase32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

# Frases y claves internas de Fase 3.2
m91 = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUTHINKITISANDITISNOTSOJUSTKEEPON"
beaufort_key = "THEMATRIXHASYOU"
chess_clue = "Afubcd-king&oracle-queen,thingkymvps,onasadboardbutaswideasthefirstoneseen"
architect_end = "ciaobellao"

candidates = set()

# 1. Respuestas de fases solas y acumuladas
fases = [fase1, fase2, fase3, fase3_short, fase32, sha_fase32]
for f in fases:
    candidates.add(f)
    candidates.add(f.lower())

candidates.add(fase1 + fase2)
candidates.add(fase1 + fase2 + fase32)
candidates.add(fase2 + fase32)
candidates.add(fase32 + m91.lower())
candidates.add(fase32 + architect_end)
candidates.add(fase32 + beaufort_key.lower())

# 2. Elementos propios de Fase 3.2
candidates.add(m91)
candidates.add(m91.lower())
candidates.add("incaseyoumanagetocrackthis")
candidates.add("thefirstpartofthecipherissovasyouthinkitisanditisnot")
candidates.add("sojustkeepon")
candidates.add("thefirstpartofthecipher")
candidates.add(beaufort_key)
candidates.add(beaufort_key.lower())
candidates.add(architect_end)
candidates.add("ciao bella o")
candidates.add("theone")
candidates.add("the one")
candidates.add("worthhundredfourtyoftheinvestment")
candidates.add("hundredfourty")
candidates.add("140")

# 3. Ajedrez de Fase 3.2
candidates.add("fubcdking")
candidates.add("oraclequeen")
candidates.add("fubcdkingoraclequeen")
candidates.add("thingkymvps")
candidates.add("sadboard")
candidates.add("sadboardaswideasthefirstoneseen")
candidates.add("144")
candidates.add("12")

# 4. Hashes SHA256 de cada uno
extra = []
for c in candidates:
    extra.append(hashlib.sha256(c.encode('utf-8')).hexdigest())
for e in extra:
    candidates.add(e)

print("=" * 80)
print("EXPERIMENTO 382 — AUDITORÍA RUTA 1 (2019) SOBRE CT_P32_TRAILING")
print("=" * 80)
print(f"Candidatos generados: {len(candidates)}")

total_ops = 0
pkcs_hits = 0
found_hit = False

for cand in candidates:
    cand_bytes = cand.encode('utf-8')
    for md in ('sha256', 'md5'):
        total_ops += 1
        k, iv = evp_kdf(cand_bytes, salt_p32, md)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct_p32)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pkcs_hits += 1
            pt_clean = pt[:-pad]
            
            # Check ASCII
            streak = 0; max_s = 0
            for b in pt_clean:
                if 32 <= b <= 126 or b in (9, 10, 13):
                    streak += 1
                    if streak > max_s: max_s = streak
                else: streak = 0
            if max_s >= 20:
                print(f"\n🔥🔥🔥 ¡¡¡JACKPOT TEXTUAL EN P32_TRAILING!!! 🔥🔥🔥")
                print(f"Cand: {cand!r}")
                print(f"PT: {pt_clean!r}")
                found_hit = True
                break
                
            # Check Bitcoin Wallets si mide 64B
            if len(pt_clean) == 64:
                h1, who1 = check_privkey(pt_clean[:32])
                h2, who2 = check_privkey(pt_clean[32:])
                if h1 or h2:
                    print(f"\n🎉🎉🎉 ¡¡¡JACKPOT BITCOIN EN P32_TRAILING!!! 🎉🎉🎉")
                    print(f"Cand: {cand!r}")
                    print(f"PT Hex: {pt_clean.hex()}")
                    found_hit = True
                    break
    if found_hit: break

print(f"\nOperaciones evaluadas: {total_ops:,}")
print(f"Descompresiones PKCS#7: {pkcs_hits}")
print(f"Hits reales: {found_hit}")
print("=" * 80)

